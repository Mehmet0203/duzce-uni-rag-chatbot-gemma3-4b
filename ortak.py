"""
Birden fazla adımın kullandığı küçük yardımcı fonksiyonlar.
"""

import json

import numpy as np
import requests

import config


def jsonl_oku(yol):
    """Her satırı ayrı bir JSON olan dosyayı listeye çevirir."""
    with open(yol, encoding="utf-8") as f:
        return [json.loads(satir) for satir in f if satir.strip()]


def embed(metinler, grup_boyutu=32, ilerleme=False):
    """
    EMBEDDING: Her metni, anlamını temsil eden bir sayı dizisine (vektöre) çevirir.
    Anlamca yakın metinlerin vektörleri de birbirine yakın olur; arama bunun üzerine kurulu.

    Dönen şey: (metin sayısı x vektör boyutu) büyüklüğünde bir numpy tablosu.
    """
    vektorler = []
    for i in range(0, len(metinler), grup_boyutu):
        yanit = requests.post(
            f"{config.OLLAMA_URL}/api/embed",
            json={"model": config.EMBED_MODELI, "input": metinler[i:i + grup_boyutu]},
            timeout=600,
        )
        yanit.raise_for_status()
        vektorler.extend(yanit.json()["embeddings"])
        if ilerleme:
            print(f"\r  {min(i + grup_boyutu, len(metinler))}/{len(metinler)} parça", end="", flush=True)
    if ilerleme:
        print()

    dizi = np.array(vektorler, dtype=np.float32)
    # Her vektörün uzunluğunu 1 yapıyoruz (normalizasyon).
    # Böylece iki vektörün nokta çarpımı doğrudan kosinüs benzerliği olur.
    return dizi / np.linalg.norm(dizi, axis=1, keepdims=True)
