# Düzce Üniversitesi Soru-Cevap Sistemi (Temel RAG)

Üniversiteye yeni başlayan öğrencilerin sorularını, üniversitenin kendi web sitesinden
bulduğu bilgilerle cevaplayan küçük bir sistem. Her şey bilgisayarında çalışır, ücretsizdir.

## RAG nedir?

Dil modeli senin üniversiteni ezbere bilmez. RAG'de modele bilgiyi öğretmek yerine,
**soru anında ilgili metni bulup önüne koyarız.** Açık kitap sınavı gibi.

```
HAZIRLIK (bir kez yapılır)
  Web sitesi ──1_crawl──> sayfalar ──2_chunk──> parçalar ──3_index──> vektörler

HER SORUDA (4_ask)
  Soru ──> vektör ──> en benzer parçalar ──> dil modeli ──> cevap + kaynak
```

## Dosyalar

| Dosya | Ne yapar | Çıktısı |
|---|---|---|
| `config.py` | Tüm ayarlar | – |
| `1_crawl.py` | Siteyi gezer, sayfa ve PDF metinlerini toplar | `data/sayfalar.jsonl` |
| `2_chunk.py` | Metinleri küçük parçalara böler | `data/parcalar.jsonl` |
| `3_index.py` | Her parçayı vektöre (sayı dizisine) çevirir | `data/vektorler.npy` |
| `4_ask.py` | Soruyu alır, parçaları bulur, cevabı yazdırır | ekrana |
| `ortak.py` | Ortak yardımcı fonksiyonlar | – |

Dosyaları numara sırasıyla oku; her birinin başında o adımın neden gerekli olduğu yazıyor.

## Kurulum

Gerekenler: Python ve [Ollama](https://ollama.com).

```powershell
pip install -r requirements.txt
```

```powershell
ollama pull bge-m3
```

```powershell
ollama pull gemma3:4b
```

## Çalıştırma

```powershell
python 1_crawl.py
```

```powershell
python 2_chunk.py
```

```powershell
python 3_index.py
```

```powershell
python 4_ask.py --detay
```

`--detay`, modele hangi metinlerin verildiğini gösterir. Cevap yanlışsa ilk buraya bak:

- **Doğru metin listede yoksa** sorun aramadadır (veri eksik, parçalama kötü ya da arama zayıf).
- **Doğru metin listede ama cevap yanlışsa** sorun dil modelinde ya da talimattadır.

Site güncellenince 1, 2 ve 3. adımları yeniden çalıştırman yeterli.

## Oynayabileceğin ayarlar (`config.py`)

| Ayar | Küçültürsen | Büyütürsen |
|---|---|---|
| `PARCA_BOYUTU` | Arama keskinleşir, bağlam kopabilir | Bağlam artar, arama bulanıklaşır |
| `ORTUSME` | Daha az tekrar | Sınırda bilgi kaybı azalır |
| `TOP_K` | Model daha az şey görür | Daha çok bilgi, ama daha çok gürültü |
| `MAKS_SAYFA` / `MAKS_PDF` | Hızlı deneme | Daha kapsamlı bilgi |

`PARCA_BOYUTU` ya da `ORTUSME` değişince 2 ve 3. adımları tekrar çalıştır.

## Sınırlar

- Resim olarak taranmış PDF'lerden metin çıkmaz (OCR gerekir).
- Arama yalnızca anlam benzerliğine bakıyor; özel kısaltmaları kaçırabilir.
- Model yanlış cevap verebilir. Tarih ve ücret gibi bilgileri kaynaktan doğrula.

## Sonraki adımlar (öğrenme sırasıyla)

1. **Test seti:** 20-30 gerçek öğrenci sorusu ve doğru kaynak sayfaları. Her değişikliği bununla ölç.
2. **Hibrit arama:** Vektör aramasının yanına BM25 (kelime eşleşmesi) ekle.
3. **Reranker:** İlk 20 sonucu ikinci bir modelle yeniden sırala.
4. **Web arayüzü:** Gradio ya da Streamlit.
5. **Vektör veritabanı:** Veri büyürse Chroma ya da Qdrant.
