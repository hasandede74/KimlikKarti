# kart_olusturucu.py
import os
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageOps
from config import *

# --- Font kaydı (Hata Toleranslı) ---
FONT_NORMAL = "Helvetica"
FONT_BOLD = "Helvetica-Bold"

def _font_kaydet():
    global FONT_NORMAL, FONT_BOLD
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    yol_n = os.path.join(base_path, "assets", "DejaVuSans.ttf")
    yol_b = os.path.join(base_path, "assets", "DejaVuSans-Bold.ttf")
    
    try:
        if os.path.exists(yol_n) and os.path.getsize(yol_n) > 100_000:
            pdfmetrics.registerFont(TTFont("DejaVu", yol_n))
            FONT_NORMAL = "DejaVu"
        if os.path.exists(yol_b) and os.path.getsize(yol_b) > 100_000:
            pdfmetrics.registerFont(TTFont("DejaVu-Bold", yol_b))
            FONT_BOLD = "DejaVu-Bold"
    except Exception as e:
        print(f"[UYARI] Font yüklenemedi: {e}")

_font_kaydet()


def _foto_bul(okul_no: str, foto_klasoru: str):
    for ext in (".jpg", ".JPG", ".jpeg", ".png"):
        yol = os.path.join(foto_klasoru, f"{okul_no}{ext}")
        if os.path.exists(yol):
            return yol
    return None


def _kart_ciz(c, x, y, ogr, ayarlar):
    """Tek bir kartı (x, y) sol-alt köşesine çizer."""
    renk = HexColor(ayarlar["renk"])

    # --- Çerçeve ---
    c.setStrokeColorRGB(0.75, 0.75, 0.75)
    c.setLineWidth(0.5)
    c.rect(x, y, KART_GENISLIK, KART_YUKSEKLIK)

    # --- Üst şerit (renkli) ---
    serit_h = 11 * mm
    c.setFillColor(renk)
    c.rect(x, y + KART_YUKSEKLIK - serit_h, KART_GENISLIK, serit_h, fill=1, stroke=0)

    # --- Logolar (Sol MEB, Sağ Okul) ---
    logo_boyut = 8 * mm 
    logo_y = y + KART_YUKSEKLIK - serit_h + (serit_h - logo_boyut) / 2

    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    meb_yol = os.path.join(base_path, "assets", "meb_logo.png")

    if os.path.exists(meb_yol):
        c.drawImage(ImageReader(meb_yol), x + 2*mm, logo_y, width=logo_boyut, height=logo_boyut, preserveAspectRatio=True, mask='auto')

    if ayarlar.get("okul_logo_yolu") and os.path.exists(ayarlar["okul_logo_yolu"]):
        c.drawImage(ImageReader(ayarlar["okul_logo_yolu"]),
                    x + KART_GENISLIK - (logo_boyut + 2*mm), logo_y,
                    width=logo_boyut, height=logo_boyut, preserveAspectRatio=True, mask='auto')

    # Okul adı (orta)
    c.setFillColorRGB(1, 1, 1)
    c.setFont(FONT_BOLD, 8)
    c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK - serit_h/2 - 2.5, ayarlar["okul_adi"][:40])

    # --- Başlık ---
    c.setFillColor(renk)
    c.setFont(FONT_BOLD, 7.5)
    c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK - serit_h - 4*mm, ayarlar["baslik"])

    # --- Fotoğraf alanı (sol) ---
    foto_x = x + 2*mm
    foto_y = y + 12*mm
    foto_w = 16*mm
    foto_h = 20*mm
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.rect(foto_x, foto_y, foto_w, foto_h, fill=0, stroke=1)

    if ayarlar.get("foto_ekle") and ayarlar.get("foto_klasoru"):
        foto = _foto_bul(ogr["okul_no"], ayarlar["foto_klasoru"])
        if foto:
            c.drawImage(ImageReader(foto), foto_x, foto_y,
                        width=foto_w, height=foto_h,
                        preserveAspectRatio=True, anchor='c', mask='auto')
        else:
            c.setFillColorRGB(0.6, 0.6, 0.6)
            c.setFont(FONT_NORMAL, 4)
            c.drawCentredString(foto_x + foto_w/2, foto_y + foto_h/2, "FOTOĞRAF")
    else:
        c.setFillColorRGB(0.55, 0.55, 0.55)
        c.saveState()
        c.translate(foto_x + foto_w/2, foto_y + foto_h/2)
        c.rotate(90)
        c.setFont(FONT_NORMAL, 4.5)
        c.drawCentredString(0, -1.5, "FOTOĞRAF")
        c.restoreState()

    # --- Bilgi alanı (sağ) ---
    bilgi_x = foto_x + foto_w + 3*mm
    satir_y = y + KART_YUKSEKLIK - serit_h - 9*mm
    c.setFillColorRGB(0, 0, 0)

    def satir(etiket, deger, bold=False):
        nonlocal satir_y
        c.setFont(FONT_NORMAL, 5.5)
        c.setFillColorRGB(0.45, 0.45, 0.45)
        c.drawString(bilgi_x, satir_y, etiket)
        c.setFillColorRGB(0, 0, 0)
        c.setFont(FONT_BOLD if bold else FONT_NORMAL, 6)
        c.drawString(bilgi_x, satir_y - 3.2*mm, deger[:28])
        c.setStrokeColorRGB(0.88, 0.88, 0.88)
        c.setDash(1, 1)
        c.line(bilgi_x, satir_y - 4*mm, x + KART_GENISLIK - 2*mm, satir_y - 4*mm)
        c.setDash()
        satir_y -= 6.5*mm

    satir("Adı Soyadı", ogr["ad_soyad"], bold=True)
    satir("Sınıfı", ogr["sinif"])
    satir("Okul No", ogr["okul_no"])
    satir("Öğle arası", ayarlar["saat"])
    satir("Geçerlilik", ayarlar["yil"])

    # --- Alt yazı (En alt sol) ---
    c.setFont(FONT_NORMAL, 8) 
    c.setFillColorRGB(0.4, 0.4, 0.4) 
    c.drawString(x + 2*mm, y + 1.5*mm, ayarlar["alt_yazi"][:70])

    # --- İmza, Müdür Adı ve Unvan (Sağ alt) ---
    c.setStrokeColorRGB(0.3, 0.3, 0.3)
    c.setLineWidth(0.5)
    
    merkez_x = x + KART_GENISLIK - 16*mm 
    cizgi_y = y + 10.05*mm
    c.line(x + KART_GENISLIK - 28*mm, cizgi_y, x + KART_GENISLIK - 4*mm, cizgi_y)
    
    mudur_adi = ayarlar.get("mudur_adi", "")
    if mudur_adi:
        c.setFont(FONT_BOLD, 5)
        c.setFillColorRGB(0, 0, 0)
        c.drawCentredString(merkez_x, cizgi_y - 3.5*mm, mudur_adi[:25])
        
    c.setFont(FONT_NORMAL, 4)
    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.drawCentredString(merkez_x, cizgi_y - 5.2*mm, "Okul Müdürü")


def pdf_uret(ogrenciler, ayarlar, cikti_yolu):
    c = canvas.Canvas(cikti_yolu, pagesize=(A4_GENISLIK, A4_YUKSEKLIK))
    kart_basi = SUTUN_SAYISI * SATIR_SAYISI

    for idx, ogr in enumerate(ogrenciler):
        if idx > 0 and idx % kart_basi == 0:
            c.showPage()
        poz = idx % kart_basi
        sutun = poz % SUTUN_SAYISI
        satir = poz // SUTUN_SAYISI

        x = SAYFA_MARGIN_X + sutun * (KART_GENISLIK + KART_ARALIK)
        y = A4_YUKSEKLIK - SAYFA_MARGIN_Y - (satir + 1) * KART_YUKSEKLIK - satir * KART_ARALIK
        _kart_ciz(c, x, y, ogr, ayarlar)

    c.save()
    return cikti_yolu


def ziyaretci_kart_uret(baslangic_no, adet, ayarlar, cikti_yolu):
    c = canvas.Canvas(cikti_yolu, pagesize=(A4_GENISLIK, A4_YUKSEKLIK))
    kart_basi = SUTUN_SAYISI * SATIR_SAYISI
    renk = HexColor(ayarlar["renk"])
    
    # --- MEB Logosunu Beyaza Çevirme İşlemi ---
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    meb_yol = os.path.join(base_path, "assets", "meb_logo.png")
    
    beyaz_logo_yolu = None
    if os.path.exists(meb_yol):
        try:
            img = Image.open(meb_yol).convert("RGBA")
            datas = img.getdata()
            newData = []
            for item in datas:
                if item[3] > 0: # Şeffaf olmayan her pikseli beyaz yap
                    newData.append((255, 255, 255, item[3]))
                else:
                    newData.append(item)
            img.putdata(newData)
            beyaz_logo_yolu = os.path.join(base_path, "temp_meb_logo_white.png")
            img.save(beyaz_logo_yolu, "PNG")
        except Exception as e:
            print(f"Logo renklendirme hatası: {e}")
    # ------------------------------------------

    for idx in range(adet):
        if idx > 0 and idx % kart_basi == 0:
            c.showPage()
        
        poz = idx % kart_basi
        sutun = poz % SUTUN_SAYISI
        satir = poz // SUTUN_SAYISI

        x = SAYFA_MARGIN_X + sutun * (KART_GENISLIK + KART_ARALIK)
        y = A4_YUKSEKLIK - SAYFA_MARGIN_Y - (satir + 1) * KART_YUKSEKLIK - satir * KART_ARALIK
        
        c.setStrokeColorRGB(0.75, 0.75, 0.75)
        c.setLineWidth(0.5)
        c.rect(x, y, KART_GENISLIK, KART_YUKSEKLIK)

        serit_h = 11 * mm
        c.setFillColor(renk)
        c.rect(x, y + KART_YUKSEKLIK - serit_h, KART_GENISLIK, serit_h, fill=1, stroke=0)

        # --- LOGO BOYUTU: Kırmızı çerçeveden 1mm küçük (serit_h - 1mm) ---
        logo_boyut = serit_h - 1*mm  # 10mm boyutunda
        logo_y = y + KART_YUKSEKLIK - serit_h + (serit_h - logo_boyut) / 2
        
        cizilecek_logo = beyaz_logo_yolu if beyaz_logo_yolu else meb_yol
        if os.path.exists(cizilecek_logo):
            c.drawImage(ImageReader(cizilecek_logo), x + 1*mm, logo_y, width=logo_boyut, height=logo_boyut, preserveAspectRatio=True, mask='auto')

        c.setFillColorRGB(1, 1, 1)
        c.setFont(FONT_BOLD, 8)
        c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK - serit_h/2 - 2.5, ayarlar.get("okul_adi", "OKUL ADI"))

        c.setFillColor(renk)
        c.setFont(FONT_BOLD, 20)
        c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK/2 - 5*mm, "ZİYARETÇİ")

        c.setFillColorRGB(0, 0, 0)
        c.setFont(FONT_BOLD, 12)
        mevcut_no = baslangic_no + idx + 1
        c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK/2 - 15*mm, f"No: {mevcut_no}")

        # --- ALT YAZI: 2 SATIR HALİNDE ---
        c.setFillColorRGB(0.2, 0.2, 0.2) 
        c.setFont(FONT_NORMAL, 4.5)      
        c.drawCentredString(x + KART_GENISLIK/2, y + 6*mm, "Okulda bulunduğunuz süre boyunca bu kartı görünür şekilde takınız.")
        c.drawCentredString(x + KART_GENISLIK/2, y + 3.5*mm, "Çıkışta görevliye teslim ediniz.")

    c.save()
    return cikti_yolu
    
def ogrenci_kimlik_uret(ogrenciler, ayarlar, cikti_yolu):
    c = canvas.Canvas(cikti_yolu, pagesize=(A4_GENISLIK, A4_YUKSEKLIK))
    kart_basi = SUTUN_SAYISI * SATIR_SAYISI
    renk = HexColor(ayarlar["renk"])
    
    # --- MEB Logosunu Beyaza Çevirme İşlemi (Ziyaretçi kartındaki ile aynı) ---
    base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    meb_yol = os.path.join(base_path, "assets", "meb_logo.png")
    
    beyaz_logo_yolu = None
    if os.path.exists(meb_yol):
        try:
            img = Image.open(meb_yol).convert("RGBA")
            datas = img.getdata()
            newData = []
            for item in datas:
                if item[3] > 0:
                    newData.append((255, 255, 255, item[3]))
                else:
                    newData.append(item)
            img.putdata(newData)
            beyaz_logo_yolu = os.path.join(base_path, "temp_meb_logo_white.png")
            img.save(beyaz_logo_yolu, "PNG")
        except Exception as e:
            print(f"Logo renklendirme hatası: {e}")
    # ------------------------------------------

    for idx, ogr in enumerate(ogrenciler):
        if idx > 0 and idx % kart_basi == 0:
            c.showPage()
        
        poz = idx % kart_basi
        sutun = poz % SUTUN_SAYISI
        satir = poz // SUTUN_SAYISI

        x = SAYFA_MARGIN_X + sutun * (KART_GENISLIK + KART_ARALIK)
        y = A4_YUKSEKLIK - SAYFA_MARGIN_Y - (satir + 1) * KART_YUKSEKLIK - satir * KART_ARALIK
        
        # --- Kimlik Kartı Çizimi ---
        c.setStrokeColorRGB(0.75, 0.75, 0.75)
        c.setLineWidth(0.5)
        c.rect(x, y, KART_GENISLIK, KART_YUKSEKLIK)

        # Üst Renkli Şerit
        serit_h = 11 * mm
        c.setFillColor(renk)
        c.rect(x, y + KART_YUKSEKLIK - serit_h, KART_GENISLIK, serit_h, fill=1, stroke=0)

        # Sol Tarafa MEB Logosu (Çerçeveden 1mm küçük)
        logo_boyut = serit_h - 1*mm 
        logo_y = y + KART_YUKSEKLIK - serit_h + (serit_h - logo_boyut) / 2
        
        cizilecek_logo = beyaz_logo_yolu if beyaz_logo_yolu else meb_yol
        if os.path.exists(cizilecek_logo):
            c.drawImage(ImageReader(cizilecek_logo), x + 1*mm, logo_y, width=logo_boyut, height=logo_boyut, preserveAspectRatio=True, mask='auto')

        # Okul Adı (Ortada)
        c.setFillColorRGB(1, 1, 1)
        c.setFont(FONT_BOLD, 8)
        c.drawCentredString(x + KART_GENISLIK/2, y + KART_YUKSEKLIK - serit_h/2 - 2.5, ayarlar.get("okul_adi", "OKUL ADI"))

        # Orta Kısım: Başlık
        c.setFillColor(renk)
        c.setFont(FONT_BOLD, 9)
        c.drawString(x + 22*mm, y + KART_YUKSEKLIK - serit_h - 6*mm, "ÖĞRENCİ KİMLİK KARTI")

        # Fotoğraf Alanı (Sol)
        foto_x = x + 2*mm
        foto_y = y + 12*mm
        foto_w = 16*mm
        foto_h = 20*mm
        c.setStrokeColorRGB(0.8, 0.8, 0.8)
        c.rect(foto_x, foto_y, foto_w, foto_h, fill=0, stroke=1)
        
        if ayarlar.get("foto_ekle") and ayarlar.get("foto_klasoru"):
            foto = _foto_bul(ogr["okul_no"], ayarlar["foto_klasoru"])
            if foto:
                c.drawImage(ImageReader(foto), foto_x, foto_y, width=foto_w, height=foto_h, preserveAspectRatio=True, anchor='c', mask='auto')
            else:
                c.setFillColorRGB(0.6, 0.6, 0.6)
                c.setFont(FONT_NORMAL, 4)
                c.drawCentredString(foto_x + foto_w/2, foto_y + foto_h/2, "FOTOĞRAF")
        else:
            c.setFillColorRGB(0.55, 0.55, 0.55)
            c.saveState()
            c.translate(foto_x + foto_w/2, foto_y + foto_h/2)
            c.rotate(90)
            c.setFont(FONT_NORMAL, 4.5)
            c.drawCentredString(0, -1.5, "FOTOĞRAF")
            c.restoreState()

        # Bilgi Alanı (Sağ)
        bilgi_x = foto_x + foto_w + 3*mm
        satir_y = y + KART_YUKSEKLIK - serit_h - 12*mm
        c.setFillColorRGB(0, 0, 0)

        def satir(etiket, deger, bold=False):
            nonlocal satir_y
            c.setFont(FONT_NORMAL, 5.5)
            c.setFillColorRGB(0.45, 0.45, 0.45)
            c.drawString(bilgi_x, satir_y, etiket)
            c.setFillColorRGB(0, 0, 0)
            c.setFont(FONT_BOLD if bold else FONT_NORMAL, 6)
            c.drawString(bilgi_x, satir_y - 3.2*mm, deger[:28])
            c.setStrokeColorRGB(0.88, 0.88, 0.88)
            c.setDash(1, 1)
            c.line(bilgi_x, satir_y - 4*mm, x + KART_GENISLIK - 2*mm, satir_y - 4*mm)
            c.setDash()
            satir_y -= 6.5*mm

        satir("Adı Soyadı", ogr["ad_soyad"], bold=True)
        satir("Sınıfı", ogr["sinif"])
        satir("Okul No", ogr["okul_no"])
        satir("Geçerlilik", ayarlar["yil"])

        # Alt Kısım: Alt Yazı
        c.setFillColorRGB(0.4, 0.4, 0.4)
        c.setFont(FONT_NORMAL, 4.5)
        c.drawString(x + 2*mm, y + 4*mm, "Bu kart sahibinin okulumuz öğrencisi olduğunu gösterir.")

        # Alt Kısım: İmza ve Müdür
        c.setStrokeColorRGB(0.3, 0.3, 0.3)
        c.setLineWidth(0.5)
        merkez_x = x + KART_GENISLIK - 16*mm 
        cizgi_y = y + 9*mm
        c.line(x + KART_GENISLIK - 28*mm, cizgi_y, x + KART_GENISLIK - 4*mm, cizgi_y)
        
        mudur_adi = ayarlar.get("mudur_adi", "")
        if mudur_adi:
            c.setFont(FONT_BOLD, 4.5)
            c.setFillColorRGB(0, 0, 0)
            c.drawCentredString(merkez_x, cizgi_y - 3*mm, mudur_adi[:25])
            
        c.setFont(FONT_NORMAL, 3.5)
        c.setFillColorRGB(0.5, 0.5, 0.5)
        c.drawCentredString(merkez_x, cizgi_y - 5*mm, "İmza - Mühür")

    c.save()
    return cikti_yolu    