"""
ADIM 4 — SORU SORMA (Retrieval + Generation)

RAG'in adı bu iki işten gelir:
  R (Retrieval)  : Soruya en benzer parçaları BUL.
  G (Generation) : Bulunan parçaları dil modeline verip cevabı YAZDIR.

Çalıştırma:
  python 4_ask.py                    -> sürekli soru sorabileceğin mod
  python 4_ask.py "Yurtlar nerede?"  -> tek soru
  python 4_ask.py --detay            -> bulunan parçaların metnini de gösterir (öğrenmek için ideal)
"""

import itertools
import json
import sys

import numpy as np
import requests

import config
from ortak import embed, jsonl_oku

sys.stdout.reconfigure(encoding="utf-8")
sys.stdin.reconfigure(encoding="utf-8")

SISTEM_TALIMATI = """Sen Düzce Üniversitesi'ne yeni başlayan öğrencilere yardım eden bir asistansın.
Kurallar:
- SADECE aşağıdaki BAĞLAM'da yazan bilgileri kullan. Kendi bilgini ekleme, tahmin yürütme.
- Cevabın dayandığı kaynağı [1], [2] şeklinde belirt.
- Bağlamda farklı gruplar (uluslararası öğrenci, I./II. öğretim, belirli bir fakülte) için farklı bilgiler
  varsa her bilginin kime ait olduğunu belirt. Soru grup belirtmiyorsa Türk öğrencilere ait olanı esas al.
- Soru üniversiteyle ilgili değilse, cevabı bilsen bile verme.
- Cevap bağlamda yoksa "Bu konuda elimde bilgi yok, Öğrenci İşleri Daire Başkanlığı'na danışabilirsin." de.
- Türkçe, kısa ve anlaşılır yaz."""


def ara(soru, parcalar, vektorler):
    """Sorunun vektörünü tüm parça vektörleriyle karşılaştırıp en benzer TOP_K parçayı döndürür."""
    soru_vektoru = embed([soru])[0]
    skorlar = vektorler @ soru_vektoru           # her parça için kosinüs benzerliği

    # METADATA FİLTRESİ: soru uluslararası öğrencilerle ilgili değilse onlara ait tabloları ele.
    uluslararasi_soru = any(k in soru.lower() for k in ("uluslararası", "yabancı uyruk", "yös", "international"))
    sirali = (i for i in np.argsort(skorlar)[::-1]
              if uluslararasi_soru or parcalar[i].get("kitle") != "uluslararasi")
    en_iyiler = list(itertools.islice(sirali, config.TOP_K))
    return [(float(skorlar[i]), parcalar[i]) for i in en_iyiler]


def prompt_olustur(soru, bulunanlar):
    """Bulunan parçaları numaralandırıp soruyla birlikte modele gidecek metni hazırlar."""
    baglam = "\n\n".join(
        f"[{n}] {p['baslik']}\n{p['metin']}" for n, (_, p) in enumerate(bulunanlar, 1)
    )
    return f"BAĞLAM:\n{baglam}\n\nSORU: {soru}"


def cevapla(soru, bulunanlar, yazdir=True):
    """Cevabı Ollama'dan parça parça alır; ekrana canlı yazar ve tamamını döndürür."""
    yanit = requests.post(
        f"{config.OLLAMA_URL}/api/chat",
        json={
            "model": config.LLM_MODELI,
            "messages": [
                {"role": "system", "content": SISTEM_TALIMATI},
                {"role": "user", "content": prompt_olustur(soru, bulunanlar)},
            ],
            "stream": True,
            # temperature 0 = "yaratıcılık" yok, aynı soruya aynı cevap; num_ctx = modelin görebildiği metin miktarı
            "options": {"temperature": 0, "seed": 42, "num_ctx": 8192},
        },
        stream=True,
        timeout=600,
    )
    yanit.raise_for_status()
    cevap = ""
    for satir in yanit.iter_lines():
        if satir:
            kelime = json.loads(satir).get("message", {}).get("content", "")
            cevap += kelime
            if yazdir:
                print(kelime, end="", flush=True)
    if yazdir:
        print()
    return cevap


def soru_isle(soru, parcalar, vektorler, detay):
    bulunanlar = ara(soru, parcalar, vektorler)

    print("\n--- 1) Arama: soruya en benzer parçalar ---")
    for n, (skor, p) in enumerate(bulunanlar, 1):
        print(f"[{n}] benzerlik={skor:.3f}  {p['baslik'][:70]}")
        if detay:
            print("    " + p["metin"].replace("\n", "\n    ") + "\n")

    print("\n--- 2) Üretim: dil modelinin cevabı ---")
    cevapla(soru, bulunanlar)

    print("\nKaynaklar:")
    for n, (_, p) in enumerate(bulunanlar, 1):
        print(f"  [{n}] {p['url']}")


def main():
    argumanlar = sys.argv[1:]
    detay = "--detay" in argumanlar
    soru = " ".join(a for a in argumanlar if a != "--detay")

    parcalar = jsonl_oku(config.PARCALAR_DOSYASI)
    vektorler = np.load(config.VEKTORLER_DOSYASI)
    if len(parcalar) != len(vektorler):
        sys.exit("Parça sayısı ile vektör sayısı tutmuyor. Önce 'python 3_index.py' çalıştır.")

    if soru:
        soru_isle(soru, parcalar, vektorler, detay)
        return

    print("Sorunu yaz (çıkmak için boş bırakıp Enter).")
    while True:
        soru = input("\nSoru: ").strip()
        if not soru:
            break
        soru_isle(soru, parcalar, vektorler, detay)


if __name__ == "__main__":
    main()
