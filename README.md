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
| `5_test.py` | 20 soruyla sistemi puanlar | `data/test_sonuclari.json` |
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

## Test etme (`5_test.py`)

```powershell
python 5_test.py
```

`test_sorulari.json` içindeki 20 soruyu sorar ve iki şeyi ayrı puanlar: **ARAMA** (doğru metin modele
verildi mi) ve **CEVAP** (model doğru söyledi mi). Bir ayarı değiştirdiğinde önce ve sonra çalıştır.
Sadece aramayı ölçmek saniyeler sürer:

```powershell
python 5_test.py --sadece-arama
```

Doğru cevaplar 10 Aralık 2026'da sitedeki belgelerden alındı. Site güncellenince soruları da güncelle.

### Sonuçlar

| Aşama | Arama | Cevap |
|---|---|---|
| Başlangıç | 18/18 | 15/20 |
| Tablo başlığı parçalara eklendi + uluslararası tablolar filtrelendi | 18/18 | 17/20 |

Kalan 3 hata ve nedenleri:

- **II. öğretim harcı:** 2023 tarihli eski bir duyurudaki ücreti veriyor (eski veri sorunu).
- **Onur öğrencisi ortalaması:** doğru metin önünde olduğu halde "üstün onur" aralığını söylüyor (küçük model).
- **"Türkiye'nin başkenti neresi?":** talimata rağmen cevaplıyor (küçük model).

Not: 20 soru küçük bir settir ve düzeltmeler bu sorulardaki hatalara bakılarak yapıldı. Yeni sorular
ekledikçe skor düşebilir; asıl ölçü, düzeltme yaparken hiç bakmadığın sorulardır.

## Sınırlar

- Resim olarak taranmış PDF'lerden metin çıkmaz (OCR gerekir).
- Arama yalnızca anlam benzerliğine bakıyor; özel kısaltmaları kaçırabilir.
- Model yanlış cevap verebilir. Tarih ve ücret gibi bilgileri kaynaktan doğrula.

## Sonraki adımlar (öğrenme sırasıyla)

1. **Test setini büyüt:** gerçek öğrencilerden soru topla.
2. **Hibrit arama:** Vektör aramasının yanına BM25 (kelime eşleşmesi) ekle.
3. **Reranker:** İlk 20 sonucu ikinci bir modelle yeniden sırala.
4. **Web arayüzü:** Gradio ya da Streamlit.
5. **Vektör veritabanı:** Veri büyürse Chroma ya da Qdrant.
