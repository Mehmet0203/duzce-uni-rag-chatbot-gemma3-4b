"""
ADIM 2 — PARÇALAMA (Chunking)

Amaç: Uzun sayfaları küçük parçalara bölmek.

Neden?
  - Arama daha isabetli olur: 20 sayfalık bir yönetmeliğin tek bir vektörü "her şeyden biraz"
    anlatır; tek bir maddeyi içeren küçük parçanın vektörü ise o konuyu net temsil eder.
  - Dil modeline sadece ilgili kısmı veririz, bütün belgeyi değil.

Örtüşme (overlap) neden var?
  Bir cümle iki parçanın sınırında kalırsa anlamı kaybolmasın diye, her parça öncekinin
  son satırlarını tekrar eder.

Girdi : data/sayfalar.jsonl
Çıktı : data/parcalar.jsonl  ({"id", "url", "baslik", "metin"})
Çalıştırma: python 2_chunk.py
"""

import json
import sys

import config
from ortak import jsonl_oku

sys.stdout.reconfigure(encoding="utf-8")


def uzun_satiri_bol(satir):
    """Tek başına parça boyutundan uzun satırları kelime sınırlarından böler."""
    while len(satir) > config.PARCA_BOYUTU:
        kesim = satir.rfind(" ", 0, config.PARCA_BOYUTU)
        if kesim <= 0:
            kesim = config.PARCA_BOYUTU
        yield satir[:kesim]
        satir = satir[kesim:].strip()
    if satir:
        yield satir


def parcala(metin):
    """Satırları, parça boyutuna ulaşana kadar üst üste ekler."""
    parcalar, tampon, uzunluk = [], [], 0
    for ham_satir in metin.split("\n"):
        for satir in uzun_satiri_bol(ham_satir):
            if tampon and uzunluk + len(satir) > config.PARCA_BOYUTU:
                parcalar.append("\n".join(tampon))
                # Örtüşme: sondaki satırlardan ORTUSME karakteri kadarını yeni parçaya taşı.
                kuyruk, kuyruk_uzunlugu = [], 0
                for onceki in reversed(tampon):
                    if kuyruk_uzunlugu + len(onceki) > config.ORTUSME:
                        break
                    kuyruk.insert(0, onceki)
                    kuyruk_uzunlugu += len(onceki) + 1
                tampon, uzunluk = kuyruk, kuyruk_uzunlugu
            tampon.append(satir)
            uzunluk += len(satir) + 1
    if tampon:
        parcalar.append("\n".join(tampon))
    return parcalar


def main():
    sayfalar = jsonl_oku(config.SAYFALAR_DOSYASI)
    gorulen_metinler = set()  # Aynı yazı birden fazla adreste olabiliyor, bir kez alalım.
    sayac = 0

    with open(config.PARCALAR_DOSYASI, "w", encoding="utf-8") as cikti:
        for sayfa in sayfalar:
            for metin in parcala(sayfa["metin"]):
                if len(metin) < 50 or metin in gorulen_metinler:
                    continue
                gorulen_metinler.add(metin)
                kayit = {"id": sayac, "url": sayfa["url"], "baslik": sayfa["baslik"], "metin": metin}
                cikti.write(json.dumps(kayit, ensure_ascii=False) + "\n")
                sayac += 1

    print(f"{len(sayfalar)} sayfa -> {sayac} parça ({config.PARCALAR_DOSYASI})")


if __name__ == "__main__":
    main()
