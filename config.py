from reportlab.lib.units import mm

# --- Kart: ISO/IEC 7810 ID-1 (kredi kartı) ---
KART_GENISLIK = 85.6 * mm
KART_YUKSEKLIK = 54.0 * mm

# --- A4: 2 sütun x 5 satır = 10 kart ---
A4_GENISLIK = 210 * mm
A4_YUKSEKLIK = 297 * mm
SUTUN_SAYISI = 2
SATIR_SAYISI = 5
KART_ARALIK = 2 * mm          # kartlar arası boşluk
SAYFA_MARGIN_X = 12 * mm      # yatay kenar boşluğu
SAYFA_MARGIN_Y = 10 * mm      # dikey kenar boşluğu

# --- Varsayılan metinler ---
VARSAYILAN_OKUL = "Hasandede İlkokulu"
VARSAYILAN_YIL = "2026-2027"
VARSAYILAN_SAAT = "12.00 - 13.00"
VARSAYILAN_BASLIK = "ÖĞLE ARASI ÇIKIŞ İZİN KARTI"
VARSAYILAN_ALT_YAZI = "Velisinin izniyle öğle arasında okuldan çıkabilir."

# --- Renk paleti ---
RENK_PALETI = {
    "Yeşil":   "#2E8B57",
    "Mavi":    "#1E5AA8",
    "Kırmızı": "#C0392B",
    "Turuncu": "#E67E22",
    "Mor":     "#6C3483",
    "Gri":     "#5D6D7E",
}

# --- Beklenen sütunlar (Taşımalı) ---
TASIMALI_BEKLEYEN = ["Öğrenci Adı", "Öğrenci Numarası", "Mevcut Şubesi", "Aktif Taşınan"]