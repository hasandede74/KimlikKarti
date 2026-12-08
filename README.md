# 🎒 Okul Kart Oluşturucu (İzin, Ziyaretçi ve Kimlik Kartları)

Okul yöneticileri ve öğretmenler için **Öğle Arası İzin Kartı**, **Ziyaretçi Kartı** ve **Öğrenci Kimlik Kartı** 
hazırlayıp A4 PDF olarak kaydetmeyi sağlayan Windows masaüstü uygulamasıdır.

Program tamamen yerel çalışır; öğrenci verileri ve fotoğraflar bilgisayarınızdan çıkmaz. 
İnternet yalnızca güncelleme kontrolü için kullanılır (arka planda, açılışı yavaşlatmaz).

## ✨ Özellikler

**Kartlar**
- **Öğle Arası İzin Kartı:** yatay (85,6 × 54 mm), A4'e 2×5 = **10 kart**. 
Fotoğraf, ad soyad, sınıf, okul no, öğle arası saati, açıklama metni, müdür imza alanı ve isteğe bağlı QR kod.
- **Öğrenci Kimlik Kartı:** dikey (54 × 85,6 mm), A4'e 3×3 = **9 kart**. 
Yuvarlak fotoğraf, ad soyad, sınıf, okul no, geçerlilik yılı, imza alanı ve isteğe bağlı QR kod.
- **Ziyaretçi Kartı:** dikey, A4'e 3×3 = **9 kart**. 
Otomatik numaralandırma; bir sonraki basımda kaldığı numaradan devam edebilir.
- Uzun isimler ve okul adları karttan taşmaz; yazı otomatik küçülür veya iki satıra bölünür.
- Kartlar yuvarlak köşeli tasarlanmıştır, etraflarında ince kesim çerçevesi bulunur. Sayfa ortalanır.

**Canlı önizleme**
- Sol paneldeki önizleme PDF'e giden çizimin birebir aynısıdır. 
Aktif sekmeye göre izin, ziyaretçi veya kimlik kartını gösterir; seçili öğrencinin gerçek bilgileri ve fotoğrafıyla güncellenir.

**Öğrenci listesi**
- **Excel entegrasyonu:** E-Okul "Sınıf Listesi" (IOG…) ve Taşımalı Eğitim listelerini (.xls, .xlsx) okur.
- **Akıllı birleştirme:** Okul numarasına göre birleştirir. 
Yeni listede boş olan bilgi eskisini silmez (örneğin E-Okul listesi yüklenince "Taşımalı" bilgisi kaybolmaz).
- **Manuel ekleme / silme:** "3/a" gibi kısa sınıf yazımları "3. Sınıf / A Şubesi" biçimine çevrilir.
- **Arama:** Okul no, ad, sınıf, taşımalı durumu veya fotoğraf durumuna göre; Türkçe harf duyarsızdır ("ibrahim" yazınca "İBRAHİM" bulunur).
- **Seçim:** Çift tıkla veya boşluk tuşuyla seçilir. "Tümünü Seç" görünen (filtrelenmiş) satırları seçer. Arama yapınca seçimler kaybolmaz.
- Liste `okul_veritabani.db` (SQLite) içinde saklanır ve program açılırken otomatik yüklenir.

**Fotoğraflar**
- **📷 Fotoğraflı Liste (PDF) Yükle:** e-Okul'dan aldığınız "Fotoğraflı Liste" PDF'lerini (bir veya birkaç tane birden) okur, 
fotoğrafları okul numarasına göre `OkulNo.jpg` olarak kaydeder.
- **Fotoğraf sütunu:** Tablolarda her öğrenci için **✔ Var / ✘ Yok** gösterilir; 
durum etiketinde `Fotoğraf: 160/233` gibi bir sayaç bulunur.
- Aramaya **`fotoğrafsız`** veya **`fotoğraflı`** yazarak eksikleri hızlıca bulabilirsiniz.
- Fotoğrafı olmayan öğrenci seçili halde PDF yapılırsa program uyarır; o kartta boş silüet çıkar.
- Fotoğraflar kırpılarak kutuya doldurulur, telefon fotoğraflarının dönme (EXIF) bilgisi düzeltilir.

**Diğer**
- **Ayarlar:** Okul adı, müdür adı, eğitim yılı, saat, renk, logo, QR tercihi ve fotoğraf klasörü `ayarlar.json` içinde saklanır.
- **MEB kurum renkleri:** Okul öncesi, ilkokul, ortaokul, ortaöğretim vb. için hazır renkler. 
Kartların başlık ve vurguları seçilen renkten otomatik türetilir.
- **Güncelleme kontrolü:** Açılışta GitHub'daki son sürümü arka planda kontrol eder.

## 📷 Fotoğrafları Programa Aktarma

1. e-Okul'dan sınıfların **Fotoğraflı Liste** PDF'ini alın (birden fazla dosya olabilir).
2. Programda **📷 Fotoğraflı Liste (PDF) Yükle** butonuna basıp PDF'leri seçin.
3. Fotoğraf klasörü seçili değilse program, kendi yanında `fotograflar` klasörünü açar ve ayara kaydeder. 
Daha önce klasör seçtiyseniz oraya yazar.
4. Aynı numaralı fotoğraf zaten varsa "üzerine yaz / mevcutları koru / iptal" seçeneği sorulur.
5. İşlem sonunda kaç fotoğraf aktarıldığı ve kimlerin fotoğrafının hâlâ eksik olduğu gösterilir.

> **Not:** e-Okul PDF'indeki fotoğraflar küçüktür (yaklaşık 131 × 169 piksel). 
Kartta ve ekranda sorunsuzdur, baskıda biraz yumuşak görünebilir. 
Yüksek çözünürlüklü orijinalleriniz varsa bunları `OkulNo.jpg` adıyla fotoğraf klasörüne koymanız daha net sonuç verir. 
Fotoğrafları elle eklemek için klasörü **Fotoğraf Klasörü Seç** ile belirtmeniz yeterlidir (`.jpg`, `.jpeg`, `.png` desteklenir).

## 🚀 Kurulum ve Çalıştırma (Geliştiriciler İçin)

1. Bilgisayarınızda Python (3.9 veya üzeri) yüklü olmalıdır.
2. Bu depoyu klonlayın veya indirin.
3. Proje klasöründe bir terminal (cmd / PowerShell) açın.
4. Gerekli kütüphaneleri yükleyin:

   ```bash
   pip install -r requirements.txt
   ```

5. `assets/` klasöründe şu dosyaların bulunduğundan emin olun:
   - `DejaVuSans.ttf` ve `DejaVuSans-Bold.ttf` (Türkçe karakterler için)
   - `meb_logo.png`

   Font dosyaları bulunamazsa program Windows'taki Segoe UI veya Arial'ı dener.
6. Programı başlatın:

   ```bash
   python app.py
   ```

### Gerekli kütüphaneler

| Kütüphane | Ne için |
|---|---|
| `pandas`, `openpyxl`, `xlrd` | Excel (.xls / .xlsx) okuma |
| `reportlab` | PDF kart çizimi |
| `Pillow` | Fotoğraf ve logo işleme |
| `qrcode[pil]` | QR kod |
| `pymupdf` | Canlı önizleme ve fotoğraflı liste PDF'ini okuma |

## 📦 Bağımsız EXE Olarak Derleme

Python yüklü olmayan bilgisayarlarda çalıştırmak için PyInstaller kullanabilirsiniz.

1. PyInstaller'ı yükleyin:

   ```bash
   pip install pyinstaller
   ```

2. Tek dosyalık `.exe` oluşturun:

   ```bash
   pyinstaller --noconfirm --onefile --windowed --icon="app_icon.ico" --add-data "assets;assets" --add-data "app_icon.ico;." --add-data "README.md;." launcher.py
   ```

   `--add-data "app_icon.ico;."` pencere ikonunun, `--add-data "README.md;."` ise "Hakkında" penceresindeki README düğmesinin EXE içinde çalışması içindir.

3. `dist` klasöründeki `launcher.exe` dosyasını dilediğiniz yere kopyalayıp kullanabilirsiniz.

EXE ilk çalıştığında kendi yanında şu dosyaları oluşturur ve kullanır: `okul_veritabani.db` (öğrenci listesi), `ayarlar.json` (ayarlar) ve `fotograflar/` (aktarılan fotoğraflar). EXE'yi başka bir yere taşırken bu dosyaları da birlikte taşıyın.

## 📁 Proje Yapısı

| Dosya | Görevi |
|---|---|
| `app.py` | Ana arayüz (Tkinter): sekmeler, tablolar, seçim, önizleme |
| `kart_olusturucu.py` | Kart tasarımları ve PDF çizimi (ReportLab), önizleme görüntüsü |
| `foto_liste.py` | e-Okul Fotoğraflı Liste PDF'inden fotoğraf çıkarma |
| `veri_islem.py` | Excel okuma, sınıf biçimlendirme, liste birleştirme |
| `veritabani.py` | SQLite öğrenci veritabanı işlemleri |
| `ayar_islem.py` | JSON ayar dosyası işlemleri |
| `config.py` | Kart ölçüleri ve sabit değerler |
| `launcher.py` | EXE derlemesi için başlatıcı |
| `assets/` | Fontlar ve MEB logosu |

## 🤝 Katkıda Bulunma

Bu proje açık kaynaklıdır. Hata bildirimleri, öneriler veya geliştirmeler için "Issues" sekmesini kullanabilir 
veya "Pull Request" gönderebilirsiniz.

## 📄 Lisans

Bu proje MIT Lisansı altında lisanslanmıştır. Dilediğiniz gibi kullanabilir, değiştirebilir ve dağıtabilirsiniz.
