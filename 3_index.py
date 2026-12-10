"""
ADIM 3 — İNDEKSLEME (Embedding)

Amaç: Her parçayı bir vektöre çevirip diske kaydetmek. Bu işlem bir kez yapılır;
soru sorarken sadece SORUNUN vektörü hesaplanır.

Burada "vektör veritabanı" olarak düz bir numpy dosyası kullanıyoruz. Birkaç bin parça için
bu fazlasıyla yeterli; Chroma, Qdrant gibi araçlar aynı işi büyük ölçekte yapar.

Girdi : data/parcalar.jsonl
Çıktı : data/vektorler.npy  (i. satır = i. parçanın vektörü)
Çalıştırma: python 3_index.py
"""

import sys
import time

import numpy as np

import config
from ortak import embed, jsonl_oku

sys.stdout.reconfigure(encoding="utf-8")


def main():
    parcalar = jsonl_oku(config.PARCALAR_DOSYASI)
    print(f"{len(parcalar)} parça, '{config.EMBED_MODELI}' ile vektörleştiriliyor...")

    baslangic = time.time()
    # Başlığı da ekliyoruz: "1.200 TL" yazan bir tablo parçası, başlık olmadan neyin ücreti belli olmaz.
    metinler = [f"{p['baslik']}\n{p['metin']}" for p in parcalar]
    vektorler = embed(metinler, ilerleme=True)
    np.save(config.VEKTORLER_DOSYASI, vektorler)

    print(f"Bitti ({time.time() - baslangic:.0f} sn). Tablo boyutu: {vektorler.shape} -> {config.VEKTORLER_DOSYASI}")


if __name__ == "__main__":
    main()
