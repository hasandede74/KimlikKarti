# 🎒 Okul Kart Oluşturucu (İzin, Ziyaretçi ve Kimlik Kartları)

Bu proje, okul yöneticileri ve öğretmenlerin ihtiyaç duyduğu **Öğle Arası İzin Kartı**, **Ziyaretçi Kartı** ve **Öğrenci Kimlik Kartı** gibi belgeleri hızlı, pratik ve profesyonel bir şekilde oluşturup PDF olarak kaydetmelerini sağlayan masaüstü (Windows) uygulamasıdır.

Program, internet bağlantısı gerektirmeden (sadece güncelleme kontrolü için internet kullanır) tamamen yerel olarak çalışır ve verilerinizi güvenle bilgisayarınızda saklar.

## ✨ Özellikler

*   **3 Farklı Modül:** Öğle Arası İzin Kartı, Ziyaretçi Kartı ve Öğrenci Kimlik Kartı sekmeleri.
*   **Excel Entegrasyonu:** E-Okul sınıf listelerini ve Taşımalı Eğitim listelerini (.xls, .xlsx) tek tıkla okur.
*   **Akıllı Veri Birleştirme:** Manuel eklenen öğrenciler ile Excel'den yüklenen öğrencileri Okul Numarası üzerinden birleştirir, veri kaybını önler.
*   **Manuel Öğrenci Ekleme:** Listede olmayan öğrencileri (nakil, misafir vb.) sisteme anında ekleme.
*   **Otomatik Sınıf Formatlama:** "3/a" gibi kısa yazımları "3. Sınıf / A Şubesi" formatına otomatik dönüştürür.
*   **MEB Kurum Renkleri:** Türkiye Cumhuriyeti Milli Eğitim Bakanlığı standartlarına uygun kurum renkleri seçeneği.
*   **Canlı Önizleme:** Kart tasarımlarını PDF oluşturmadan önce anlık olarak görme imkanı.
*   **Fotoğraf Desteği:** Öğrenci fotoğraflarını `OkulNo.jpg` (ör. `159.jpg`) formatında ekleyerek kartlara otomatik yerleştirme.
*   **Ziyaretçi Kartı Numaratörü:** Ziyaretçi kartlarını otomatik numaralandırır ve hafızada tutarak bir sonraki basımda kaldığı yerden devam etme seçeneği sunar.
*   **Otomatik Güncelleme Kontrolü:** Program açılışında GitHub üzerinden yeni sürüm olup olmadığını kontrol eder.
*   **Yerel Veritabanı:** Öğrenci listesini `okul_veritabani.db` (SQLite) üzerinde saklar, program kapansa bile veriler korunur.
*   **Ayarların Saklanması:** Okul adı, müdür adı, renk ve logo gibi ayarlar `ayarlar.json` dosyasında saklanır.

## 🚀 Kurulum ve Çalıştırma (Geliştiriciler İçin)

Eğer projeyi kaynak koddan çalıştırmak istiyorsanız:

1. Bilgisayarınızda Python (3.9 veya üzeri) yüklü olmalıdır.
2. Bu depoyu klonlayın veya indirin.
3. Proje klasöründe bir terminal (cmd / PowerShell) açın.
4. Gerekli kütüphaneleri yükleyin:
   ```bash
   pip install -r requirements.txt
Programı başlatın:

bash
python app.py
📦 Bağımsız EXE Olarak Derleme
Uygulamayı Python yüklü olmayan bilgisayarlarda da çalıştırmak için PyInstaller kullanarak derleyebilirsiniz.

PyInstaller'ı yükleyin:

bash
pip install pyinstaller
Aşağıdaki komutu çalıştırarak tek dosyalık .exe oluşturun:

bash
pyinstaller --noconfirm --onefile --windowed --icon="app_icon.ico" --add-data "assets;assets" launcher.py
dist klasörü içinde oluşan launcher.exe dosyasını dilediğiniz yere kopyalayarak kullanabilirsiniz.

📁 Proje Yapısı
app.py: Ana arayüz (Tkinter) kodları.

kart_olusturucu.py: PDF çizim ve tasarım kodları (ReportLab).

veri_islem.py: Excel okuma ve veri temizleme işlemleri.

veritabani.py: SQLite veritabanı işlemleri.

ayar_islem.py: JSON ayar dosyası işlemleri.

config.py: Kart ölçüleri ve sabit değerler.

launcher.py: EXE derlemesi için başlatıcı dosya.

assets/: Fontlar ve MEB logosu.

📸 Ekran Görüntüleri
(Buraya projenizin birkaç ekran görüntüsünü ekleyebilirsiniz. Örneğin:)

![Ana Ekran](ekran_goruntusu_1.png)

![Önizleme](ekran_goruntusu_2.png)

🤝 Katkıda Bulunma
Bu proje açık kaynaklıdır. Hata bildirimleri, öneriler veya geliştirmeler için "Issues" sekmesini kullanabilir veya "Pull Request" gönderebilirsiniz.

📄 Lisans
Bu proje MIT Lisansı altında lisanslanmıştır. Dilediğiniz gibi kullanabilir, değiştirebilir ve dağıtabilirsiniz.