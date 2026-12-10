"""
ADIM 5 — TEST (Evaluation)

Bir ayarı değiştirince sistem iyileşti mi, kötüleşti mi? Tek tek soru sorup göz kararı bakmak
yanıltır. Aynı soruları her seferinde sorup puanlıyoruz.

İki şeyi AYRI ölçüyoruz, çünkü hatanın nerede olduğunu bu gösterir:
  ARAMA : Doğru cevabın yazdığı parça, modele verilen parçalar arasında mı?
  CEVAP : Modelin cevabında olması gerekenler var mı, olmaması gerekenler yok mu?

  ARAMA yanlışsa -> sorun parçalama / arama / veri tarafında.
  ARAMA doğru, CEVAP yanlışsa -> sorun dil modeli / talimat tarafında.

Sorular test_sorulari.json içinde:
  kanit     : doğru parçada geçmesi gereken ifade (regex). Cevabı olmayan sorularda null.
  olmali    : cevapta HEPSİ bulunmalı (her biri regex; "a|b" = ikisinden biri yeter)
  olmamali  : cevapta bulunmamalı

Çalıştırma:
  python 5_test.py                 -> arama + cevap (birkaç dakika)
  python 5_test.py --sadece-arama  -> dil modeli çalışmaz, saniyeler sürer
"""

import importlib
import json
import re
import sys

import numpy as np

import config
from ortak import jsonl_oku

soru_sorma = importlib.import_module("4_ask")  # adı rakamla başladığı için "import 4_ask" yazılamıyor

sys.stdout.reconfigure(encoding="utf-8")


def sade(metin):
    """Karşılaştırma için: küçük harf (Türkçe İ/I dahil) ve tek boşluk."""
    metin = metin.replace("İ", "i").replace("I", "ı").lower()
    return " ".join(metin.split())


def eslesir(desen, metin):
    return re.search(sade_desen(desen), metin) is not None


def sade_desen(desen):
    # Desendeki harfleri de aynı şekilde küçült (\b, \s gibi kaçışlar zaten küçük harf).
    return desen.replace("İ", "i").replace("I", "ı").lower()


def main():
    sadece_arama = "--sadece-arama" in sys.argv
    with open("test_sorulari.json", encoding="utf-8") as f:
        testler = json.load(f)
    parcalar = jsonl_oku(config.PARCALAR_DOSYASI)
    vektorler = np.load(config.VEKTORLER_DOSYASI)

    sonuclar = []
    for no, t in enumerate(testler, 1):
        bulunanlar = soru_sorma.ara(t["soru"], parcalar, vektorler)

        arama = None  # None = bu soruda aramada beklenen bir şey yok
        if t["kanit"]:
            arama = any(eslesir(t["kanit"], sade(p["metin"])) for _, p in bulunanlar)

        cevap, dogru = "", None
        if not sadece_arama:
            cevap = soru_sorma.cevapla(t["soru"], bulunanlar, yazdir=False)
            c = sade(cevap)
            dogru = (all(eslesir(d, c) for d in t["olmali"])
                     and not any(eslesir(d, c) for d in t["olmamali"]))

        sonuclar.append({"no": no, "soru": t["soru"], "arama": arama, "dogru": dogru, "cevap": cevap})
        isaret = {True: "✔", False: "✘", None: "-"}
        print(f"{no:2}. arama {isaret[arama]}  cevap {isaret[dogru]}  {t['soru']}")

    aranan = [s for s in sonuclar if s["arama"] is not None]
    print(f"\nARAMA: {sum(s['arama'] for s in aranan)}/{len(aranan)}")
    if not sadece_arama:
        print(f"CEVAP: {sum(s['dogru'] for s in sonuclar)}/{len(sonuclar)}")
        with open("data/test_sonuclari.json", "w", encoding="utf-8") as f:
            json.dump(sonuclar, f, ensure_ascii=False, indent=2)
        print("Cevapların tamamı: data/test_sonuclari.json")


if __name__ == "__main__":
    main()
