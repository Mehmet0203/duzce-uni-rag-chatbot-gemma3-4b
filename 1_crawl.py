"""
ADIM 1 — TARAMA (Crawling)

Amaç: Üniversitenin sitesini gezip her sayfanın düz metnini kaydetmek.

Nasıl çalışır? (Genişlik öncelikli arama / BFS)
  1. Başlangıç adreslerini bir kuyruğa koy.
  2. Kuyruktan bir adres al, indir.
  3. Sayfadaki asıl metni çıkar ve kaydet.
  4. Sayfadaki linkleri bul; izinli alan adındaysa ve daha önce görülmediyse kuyruğa ekle.
  5. Kuyruk boşalana ya da sayfa sınırına ulaşana kadar tekrarla.

Çıktı: data/sayfalar.jsonl  (her satır bir sayfa: {"url", "baslik", "metin"})
Çalıştırma: python 1_crawl.py
"""

import io
import json
import os
import re
import sys
import time
from collections import deque
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

import config

sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolunda Türkçe karakterler bozulmasın


def adresi_normallestir(url):
    """Aynı sayfanın farklı yazımlarını tek biçime getirir (http→https, #parça silinir...)."""
    url = url.split("#")[0].strip()
    p = urlparse(url)
    host = p.netloc.lower()
    if host == "duzce.edu.tr":
        host = "www.duzce.edu.tr"
    yol = p.path.rstrip("/") or "/"
    sorgu = f"?{p.query}" if p.query else ""
    return f"https://{host}{yol}{sorgu}"


def pdf_mi(url):
    """Sitedeki dosyalar cdn.duzce.edu.tr/File/GetFile/... adresinde duruyor."""
    return url.lower().endswith(".pdf") or "cdn.duzce.edu.tr/file/getfile" in url.lower()


def gezilmeli_mi(url):
    if any(k in url for k in config.ATLANACAK_KALIPLAR):
        return False
    if re.search(r"\.(jpe?g|png|gif|svg|zip|rar|docx?|xlsx?|pptx?|mp4)$", url, re.I):
        return False
    return urlparse(url).netloc in config.IZINLI_ALAN_ADLARI


def html_metnini_cikar(soup):
    """Menüleri, alt bilgiyi, script'leri atıp sayfanın asıl yazısını döndürür."""
    for etiket in soup(["script", "style", "noscript", "nav", "header", "footer", "form", "iframe"]):
        etiket.decompose()
    # Bu sitede menüler class/id içinde "menu" geçen bloklarda duruyor.
    for etiket in soup.select('[class*="menu"], [id*="menu"], [class*="breadcrumb"], [class*="slider"], '
                              '[class*="footer"]'):
        etiket.decompose()

    # Önce asıl içerik bloğunu ara; bulamazsan bütün gövdeyi al.
    ana = soup.find("main") or soup.select_one(".content-container") or soup.find("article") or soup.body
    if ana is None:
        return ""
    satirlar = [s.strip() for s in ana.get_text("\n").splitlines()]
    return "\n".join(s for s in satirlar if s)


def sayfa_basligi(soup, url):
    """Sayfanın görünen başlığı; yoksa tarayıcı sekmesindeki başlık."""
    gorunen = soup.select_one(".sub-header .title") or soup.find("h1")
    sekme = soup.title.get_text(" ", strip=True) if soup.title else ""
    gorunen = gorunen.get_text(" ", strip=True) if gorunen else ""
    parcalar = [p for p in (gorunen, sekme) if p]
    return " - ".join(dict.fromkeys(parcalar)) or url


def pdf_basligi(a, baslik_sayfa):
    """
    Linkin yazısı çoğu zaman sadece "tıklayınız" oluyor. O yüzden linkin içinde durduğu
    paragrafı ("2026-2027 Akademik Takvimi için tıklayınız") başlık olarak kullanıyoruz.
    """
    blok = a.find_parent(["p", "li", "tr"]) or a
    metin = " ".join(blok.get_text(" ", strip=True).split())
    metin = re.sub(r"(için )?tıklayınız\.?", "", metin, flags=re.I).strip(" .:-")
    if len(metin) < 5 or len(metin) > 150:
        metin = a.get_text(" ", strip=True)
        if "tıklayınız" in metin.lower() or len(metin) < 5:
            metin = ""
    return f"{metin} - {baslik_sayfa}" if metin else baslik_sayfa


def eski_yil_mi(baslik):
    yil = re.search(r"(20\d\d)\s*[-–/]\s*20\d\d", baslik)
    return bool(yil) and int(yil.group(1)) < config.GUNCEL_YIL


def pdf_onceligi(kayit):
    url, baslik, _ = kayit
    metin = baslik.lower()
    return 0 if any(k in metin for k in config.ONCELIKLI_PDF_KELIMELERI) else 1


def pdf_metnini_cikar(veri):
    from pypdf import PdfReader  # Sadece PDF gerektiğinde yüklenir

    okuyucu = PdfReader(io.BytesIO(veri))
    duz = "\n".join((sayfa.extract_text() or "") for sayfa in okuyucu.pages).strip()
    # "layout" modu tabloların satır/sütun düzenini korur: tarih ve ücretler doğru satırda kalır.
    duzenli = "\n".join((sayfa.extract_text(extraction_mode="layout") or "") for sayfa in okuyucu.pages)
    satirlar = (re.sub(r"\s{2,}", "  ", s).strip() for s in duzenli.splitlines())
    duzenli = "\n".join(s for s in satirlar if s)
    # Döndürülmüş yazı içeren PDF'lerde layout modu metin kaybedebiliyor; o zaman düz metni kullan.
    return duzenli if len(duzenli) > 0.6 * len(" ".join(duz.split())) else duz


def main():
    os.makedirs("data", exist_ok=True)
    oturum = requests.Session()
    oturum.headers["User-Agent"] = config.KULLANICI_AJANI

    kuyruk = deque(adresi_normallestir(u) for u in config.BASLANGIC_URLLERI)
    gorulen = set(kuyruk)
    pdf_kuyrugu = []  # (pdf adresi, başlık, bulunduğu sayfa)
    html_sayisi = 0

    with open(config.SAYFALAR_DOSYASI, "w", encoding="utf-8") as cikti:
        # --- HTML sayfaları ---
        while kuyruk and html_sayisi < config.MAKS_SAYFA:
            url = kuyruk.popleft()
            try:
                yanit = oturum.get(url, timeout=20)
            except requests.RequestException as hata:
                print(f"  ! {url}: {hata}")
                continue
            time.sleep(config.BEKLEME_SN)

            if yanit.status_code != 200 or "text/html" not in yanit.headers.get("Content-Type", ""):
                continue

            soup = BeautifulSoup(yanit.text, "html.parser")
            baslik = sayfa_basligi(soup, url)

            # Linkleri, metni çıkarmadan ÖNCE topla (menüler silinince linkleri de giderdi).
            for a in soup.find_all("a", href=True):
                hedef = urljoin(yanit.url, a["href"])
                if pdf_mi(hedef):
                    if hedef not in gorulen:
                        gorulen.add(hedef)
                        pdf_kuyrugu.append((hedef, pdf_basligi(a, baslik), url))
                    continue
                hedef = adresi_normallestir(hedef)
                if hedef not in gorulen and gezilmeli_mi(hedef):
                    gorulen.add(hedef)
                    kuyruk.append(hedef)

            metin = html_metnini_cikar(soup)
            if len(metin) < 60:  # Neredeyse boş sayfaları kaydetme
                continue
            cikti.write(json.dumps({"url": url, "baslik": baslik, "metin": metin}, ensure_ascii=False) + "\n")
            html_sayisi += 1
            print(f"[{html_sayisi:3}] {url}  ({len(metin)} karakter)")

        # --- PDF dosyaları (yönetmelikler, harç tabloları vb. çoğunlukla PDF) ---
        pdf_sayisi = 0
        pdf_kuyrugu = sorted((k for k in pdf_kuyrugu if not eski_yil_mi(k[1])), key=pdf_onceligi)
        for url, baslik, kaynak_sayfa in pdf_kuyrugu:
            if pdf_sayisi >= config.MAKS_PDF:
                break
            try:
                yanit = oturum.get(url, timeout=30)
                time.sleep(config.BEKLEME_SN)
                if "pdf" not in yanit.headers.get("Content-Type", "").lower():
                    continue
                if len(yanit.content) > config.MAKS_PDF_MB * 1024 * 1024:
                    continue
                metin = pdf_metnini_cikar(yanit.content)
            except Exception as hata:  # Bozuk PDF, zaman aşımı vs.
                print(f"  ! PDF atlandı {url}: {hata}")
                continue
            if len(metin) < 150:  # Taranmış (resim) PDF'lerde metin çıkmaz
                continue
            cikti.write(json.dumps(
                {"url": url, "baslik": f"{baslik} (PDF)", "metin": metin, "kaynak_sayfa": kaynak_sayfa},
                ensure_ascii=False) + "\n")
            pdf_sayisi += 1
            print(f"[PDF {pdf_sayisi:2}] {baslik[:60]}  ({len(metin)} karakter)")

    print(f"\nBitti: {html_sayisi} sayfa + {pdf_sayisi} PDF -> {config.SAYFALAR_DOSYASI}")


if __name__ == "__main__":
    main()
