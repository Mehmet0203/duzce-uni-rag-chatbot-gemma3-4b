"""
Tüm ayarlar tek yerde. Bir şeyi değiştirmek istediğinde önce buraya bak.
"""

# ---------------------------------------------------------------
# 1) TARAMA (crawl) ayarları
# ---------------------------------------------------------------
# Taramaya bu sayfalardan başlıyoruz.
BASLANGIC_URLLERI = [
    "https://www.duzce.edu.tr/",
    "https://ogrenciisleri.duzce.edu.tr/",   # kayıt, harç, takvim, yandal/ÇAP...
    "https://sks.duzce.edu.tr/",             # burs, yemek, kulüpler, barınma...
]

# Sadece bu alan adlarındaki sayfaları gezeriz (haber sitesi vb. dışarıda kalır).
IZINLI_ALAN_ADLARI = {
    "www.duzce.edu.tr",
    "ogrenciisleri.duzce.edu.tr",
    "sks.duzce.edu.tr",
}

# Linkleri bunlardan birini içeren adresler atlanır (dil değiştirme, personel listeleri vb.).
ATLANACAK_KALIPLAR = [
    "/dil-degis", "/en/", "/personel", "/eposta", "/arama", "returnUrl=",
    "tutanak", "javascript:", "mailto:", "tel:",
]

MAKS_SAYFA = 300          # En fazla kaç HTML sayfası indirilsin
MAKS_PDF = 150            # En fazla kaç PDF indirilsin (0 yaparsan PDF'ler atlanır)
MAKS_PDF_MB = 5           # Bundan büyük PDF'leri atla
BEKLEME_SN = 0.5          # İki istek arası bekleme: siteyi yormamak için kibar ol
# Adında/adresinde bunlar geçen PDF'ler önce indirilir (sınır dolarsa önemliler dışarıda kalmasın).
ONCELIKLI_PDF_KELIMELERI = [
    "harç", "harc", "takvim", "kayıt", "ders", "sınav", "burs", "yemek", "yurt", "barınma",
    "yandal", "anadal", "hazırlık", "yatay", "staj", "disiplin", "önlisans", "kitapçı",
]
GUNCEL_YIL = 2026         # "2024-2025" gibi daha eski öğretim yılına ait PDF'ler atlanır
KULLANICI_AJANI = "Mozilla/5.0 (egitim amacli RAG projesi)"

# ---------------------------------------------------------------
# 2) PARÇALAMA (chunking) ayarları
# ---------------------------------------------------------------
PARCA_BOYUTU = 1500       # Bir parçanın yaklaşık karakter uzunluğu
ORTUSME = 200             # Ardışık parçalar arasında tekrar eden karakter sayısı

# ---------------------------------------------------------------
# 3) MODELLER (Ollama üzerinden, tamamen yerel)
# ---------------------------------------------------------------
OLLAMA_URL = "http://localhost:11434"
EMBED_MODELI = "bge-m3"   # Metni vektöre çeviren model (çok dilli, Türkçe'de iyi)
LLM_MODELI = "gemma3:4b"  # Cevabı yazan dil modeli

# ---------------------------------------------------------------
# 4) ARAMA ayarları
# ---------------------------------------------------------------
TOP_K = 8                 # Soruya en benzer kaç parça LLM'e verilsin

# ---------------------------------------------------------------
# Dosya yolları
# ---------------------------------------------------------------
SAYFALAR_DOSYASI = "data/sayfalar.jsonl"     # 1_crawl.py çıktısı
PARCALAR_DOSYASI = "data/parcalar.jsonl"     # 2_chunk.py çıktısı
VEKTORLER_DOSYASI = "data/vektorler.npy"     # 3_index.py çıktısı
