import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import os
import sys
import re
import urllib.request
import json
import webbrowser
import subprocess 
from PIL import Image, ImageTk

from veritabani import veritabani_olustur, ogrencileri_kaydet, ogrencileri_yukle, veritabani_temizle
from ayar_islem import ayarlari_yukle, ayarlari_kaydet
from veri_islem import tasimali_oku, eokul_oku, birlestir, VeriHatasi
from kart_olusturucu import pdf_uret, ziyaretci_kart_uret, ogrenci_kimlik_uret

# --- GÜNCELLEME AYARLARI ---
GITHUB_KULLANICI = "github_kullanici_adiniz"
GITHUB_REPO = "proje_repo_adiniz"
MEVCUT_SURUM = "1.0.0" 

def guncelleme_kontrol_et():
    url = f"https://api.github.com/repos/{GITHUB_KULLANICI}/{GITHUB_REPO}/releases/latest"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OgleIzinKarti"})
        with urllib.request.urlopen(req, timeout=5) as response:
            data = json.loads(response.read().decode())
        son_surum = data["tag_name"].lstrip("v")
        if son_surum > MEVCUT_SURUM:
            return True, son_surum, data["html_url"]
    except Exception:
        return False, None, None
    return False, None, None

def sinif_formatla(sinif_str):
    sinif_str = str(sinif_str).strip().upper()
    if "SINIF" in sinif_str and "ŞUBE" in sinif_str: return sinif_str
    eslesme = re.match(r"^(\d+)\s*[-/ ]?\s*([A-ZÇĞİÖŞÜ])$", sinif_str)
    if eslesme: return f"{eslesme.group(1)}. Sınıf / {eslesme.group(2)} Şubesi"
    if sinif_str.isdigit(): return f"{sinif_str}. Sınıf"
    return sinif_str

class IzinKartiApp:
    def __init__(self, root):
        self.root = root
        # 3. Madde: Başlığa versiyon eklendi
        self.root.title(f"Kart Oluşturucu - Okul Yönetim Paneli (v{MEVCUT_SURUM})")
        self.root.geometry("1250x850")
        
        veritabani_olustur()
        self.kayitli_ayarlar = ayarlari_yukle()
        self.veri_df = pd.DataFrame()
        self.foto_klasoru = ""
        self.okul_logo_yolu = self.kayitli_ayarlar.get("okul_logo_yolu", "")
        
        self.meb_renkleri = {
            "Okul Öncesi (Pembe)": "#E66CA9", "İlkokul (Açık Mavi)": "#3DB3E3",
            "Ortaokul (Koyu Mavi)": "#0071B9", "Ortaöğretim (Turuncu)": "#F26829",
            "Diğer (Turkuaz)": "#19BBB7", "Ziyaretçi (Kırmızı)": "#D32F2F", "Kimlik (Mor)": "#8E24AA"
        }
        self.ipucu_metni = "Okul No, Ad Soyad, Sınıf veya Taşımalı (Evet) ile arama yapın..."
        
        self.arayuz_olustur()

    def arayuz_olustur(self):
        # --- SOL PANEL (Ortak Ayarlar) ---
        sol_panel = tk.Frame(self.root, width=360, bg="#f4f4f4", padx=10, pady=10)
        sol_panel.pack(side=tk.LEFT, fill=tk.Y)
        sol_panel.pack_propagate(False)

        tk.Label(sol_panel, text="⚙️ Genel Ayarlar", font=("Segoe UI", 14, "bold"), bg="#f4f4f4").pack(pady=(0, 10))

        self.ent_okul = self._etiket_input(sol_panel, "Okul Adı:", self.kayitli_ayarlar.get("okul_adi", "Hasandede İlkokulu"))
        self.ent_mudur = self._etiket_input(sol_panel, "Okul Müdürü Adı:", self.kayitli_ayarlar.get("mudur_adi", "Orhan ALKAN"))
        self.ent_yil = self._etiket_input(sol_panel, "Eğitim Yılı:", self.kayitli_ayarlar.get("yil", "2026-2027"))
        self.ent_saat = self._etiket_input(sol_panel, "Öğle Arası Saati:", self.kayitli_ayarlar.get("saat", "12.00 - 13.00"))

        # RENK SEÇİMİ
        tk.Label(sol_panel, text="🎨 Kurum / Kart Rengi:", bg="#f4f4f4").pack(anchor="w", pady=(5, 2))
        self.cmb_renk = ttk.Combobox(sol_panel, values=list(self.meb_renkleri.keys()), state="readonly")
        self.cmb_renk.set(self.kayitli_ayarlar.get("renk", "İlkokul (Açık Mavi)"))
        self.cmb_renk.pack(fill=tk.X, pady=(0, 5))
        self.cmb_renk.bind("<<ComboboxSelected>>", self.onizleme_guncelle)

        # LOGO YÜKLEME
        tk.Label(sol_panel, text="🏫 Okul Logosu:", bg="#f4f4f4").pack(anchor="w", pady=(5, 2))
        tk.Button(sol_panel, text="Logo Yükle", command=self.logo_sec).pack(fill=tk.X, pady=(0, 5))
        self.lbl_logo = tk.Label(sol_panel, text="Logo seçilmedi", fg="gray", bg="#f4f4f4", font=("Segoe UI", 8))
        self.lbl_logo.pack(anchor="w")

        # VERİ YÜKLEME
        tk.Label(sol_panel, text="📁 Veri İşlemleri", font=("Segoe UI", 10, "bold"), bg="#f4f4f4").pack(anchor="w", pady=(10, 5))
        tk.Button(sol_panel, text="Taşımalı Excel Yükle", bg="#2196F3", fg="white", command=self.tasimali_yukle).pack(fill=tk.X, pady=2)
        tk.Button(sol_panel, text="E-Okul Listesi Yükle", bg="#2196F3", fg="white", command=self.eokul_yukle).pack(fill=tk.X, pady=2)
        tk.Button(sol_panel, text="💾 Kayıtlı Listeyi Yükle", bg="#4CAF50", fg="white", command=self.veritabanindan_yukle).pack(fill=tk.X, pady=2)
        
        tk.Button(sol_panel, text="Fotoğraf Klasörü Seç", bg="#9E9E9E", fg="white", command=self.foto_sec).pack(fill=tk.X, pady=(5, 2))
        tk.Button(sol_panel, text="💾 Ayarları Kaydet", bg="#FF9800", fg="white", command=self.ayarlari_kaydet_btn).pack(fill=tk.X, pady=(2, 5))        

        # HAKKINDA BUTONU (2. Madde: Diğer butonlara yaklaştırıldı)
        tk.Button(sol_panel, text="ℹ️ Hakkında / Yardım", bg="#607D8B", fg="white", command=self.hakkinda_penceresi).pack(fill=tk.X, pady=(0, 10))

        # 1. Madde: Önizleme (Sol panelin en altına geri alındı)
        tk.Label(sol_panel, text="👁️ Tasarım Önizlemesi", font=("Segoe UI", 10, "bold"), bg="#f4f4f4").pack(anchor="w", pady=(10, 2))
        self.canvas_onizleme = tk.Canvas(sol_panel, width=320, height=200, bg="white", highlightthickness=1, highlightbackground="#ccc")
        self.canvas_onizleme.pack(side=tk.BOTTOM, pady=5)

        # --- SAĞ PANEL (Sekmeler) ---
        sag_panel = tk.Frame(self.root, padx=10, pady=10)
        sag_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(sag_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.tab_izin = tk.Frame(self.notebook)
        self.notebook.add(self.tab_izin, text="🚪 Öğle Arası İzin Kartı")
        self.arayuz_izin_karti(self.tab_izin)

        self.tab_ziyaretci = tk.Frame(self.notebook)
        self.notebook.add(self.tab_ziyaretci, text="🤝 Ziyaretçi Kartı")
        self.arayuz_ziyaretci_karti(self.tab_ziyaretci)

        self.tab_kimlik = tk.Frame(self.notebook)
        self.notebook.add(self.tab_kimlik, text="🎓 Öğrenci Kimlik Kartı")
        self.arayuz_kimlik_karti(self.tab_kimlik)

        self.onizleme_guncelle()

    def onizleme_guncelle(self, event=None):
        if not hasattr(self, 'canvas_onizleme'): return
        self.canvas_onizleme.delete("all")
        w, h = 320, 200
        serit_h = 40 
        
        secilen_renk_adi = self.cmb_renk.get()
        hex_renk = self.meb_renkleri.get(secilen_renk_adi, "#3DB3E3")

        self.canvas_onizleme.create_rectangle(0, 0, w, serit_h, fill=hex_renk, outline=hex_renk)

        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        meb_yol = os.path.join(base_path, "assets", "meb_logo.png")
        if os.path.exists(meb_yol):
            try:
                img = Image.open(meb_yol).resize((35, 35), Image.Resampling.LANCZOS)
                self.meb_img = ImageTk.PhotoImage(img)
                self.canvas_onizleme.create_image(25, serit_h//2, image=self.meb_img)
            except: pass

        if self.okul_logo_yolu and os.path.exists(self.okul_logo_yolu):
            try:
                img = Image.open(self.okul_logo_yolu).resize((30, 30), Image.Resampling.LANCZOS)
                self.okul_img = ImageTk.PhotoImage(img)
                self.canvas_onizleme.create_image(w - 25, serit_h//2, image=self.okul_img)
            except: pass

        self.canvas_onizleme.create_text(w//2, serit_h//2, text=self.ent_okul.get(), fill="white", font=("Segoe UI", 9, "bold"))
        self.canvas_onizleme.create_text(w//2, serit_h + 15, text="ÖĞLE ARASI ÇIKIŞ İZİN KARTI", fill=hex_renk, font=("Segoe UI", 9, "bold"))

        cizgi_x1 = 80
        cizgi_x2 = w - 20
        for i in range(4):
            y_pos = serit_h + 40 + (i * 25)
            self.canvas_onizleme.create_line(cizgi_x1, y_pos, cizgi_x2, y_pos, fill="#e0e0e0", dash=(2, 2))

        self.canvas_onizleme.create_rectangle(15, serit_h + 30, 65, serit_h + 120, outline="#ccc", dash=(2, 2))
        self.canvas_onizleme.create_text(40, serit_h + 75, text="FOTO", fill="#aaa", font=("Segoe UI", 7), angle=90)

        self.canvas_onizleme.create_line(w - 100, h - 30, w - 20, h - 30, fill="#666")
        self.canvas_onizleme.create_text(w - 60, h - 20, text=self.ent_mudur.get(), anchor="center", font=("Segoe UI", 7, "bold"))
        self.canvas_onizleme.create_text(w - 60, h - 8, text="Okul Müdürü", anchor="center", fill="#888", font=("Segoe UI", 6))


    # --- SEKME 1: İZİN KARTI ---
    def arayuz_izin_karti(self, parent):
        ust_frame = tk.Frame(parent)
        ust_frame.pack(fill=tk.X, pady=5)

        tk.Label(ust_frame, text="Öğrenci Seçimi ve Manuel Ekleme", font=("Segoe UI", 11, "bold")).pack(side=tk.LEFT)
        
        btn_frame = tk.Frame(ust_frame)
        btn_frame.pack(side=tk.RIGHT)
        tk.Button(btn_frame, text="🗑️ Seçili Öğrencileri Sil", bg="#f44336", fg="white", command=self.ogrenci_sil).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="+ Manuel Ekle", bg="#009688", fg="white", command=self.manuel_ekle).pack(side=tk.LEFT)

        # 1. Madde: Veritabanı durum yazısı buraya (Sağ üst köşeye, başlığın altına) taşındı
        self.lbl_durum = tk.Label(parent, text="Liste bekleniyor...", fg="gray", font=("Segoe UI", 9, "italic"))
        self.lbl_durum.pack(anchor="e", pady=(0, 5))

        arama_frame = tk.Frame(parent, pady=5)
        arama_frame.pack(fill=tk.X)
        tk.Label(arama_frame, text="🔍 Ara:").pack(side=tk.LEFT)
        
        self.ent_arama = tk.Entry(arama_frame, fg="gray")
        self.ent_arama.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.ent_arama.insert(0, self.ipucu_metni)
        self.ent_arama.bind("<FocusIn>", lambda e: self._ipucu_temizle(self.ent_arama, self.ipucu_metni))
        self.ent_arama.bind("<FocusOut>", lambda e: self._ipucu_geri_getir(self.ent_arama, self.ipucu_metni))
        self.ent_arama.bind("<KeyRelease>", self.arama_yap)

        self.tablo = ttk.Treeview(parent, columns=("Sec", "No", "Ad Soyad", "Sınıf", "Taşımalı"), show="headings", height=15)
        self.tablo.heading("Sec", text="Seç")
        self.tablo.heading("No", text="Okul No")
        self.tablo.heading("Ad Soyad", text="Adı Soyadı")
        self.tablo.heading("Sınıf", text="Sınıfı")
        self.tablo.heading("Taşımalı", text="Taşımalı")
        
        self.tablo.column("Sec", width=50, anchor="center")
        self.tablo.column("No", width=80, anchor="center")
        self.tablo.column("Ad Soyad", width=200)
        self.tablo.column("Sınıf", width=150)
        self.tablo.column("Taşımalı", width=70, anchor="center")
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tablo.yview)
        self.tablo.configure(yscroll=scrollbar.set)
        self.tablo.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tablo.bind("<Double-1>", self.satir_sec)

        # 4. Madde: PDF Butonu sağ panelin en altına, tam ortaya alındı
        alt_pdf_frame = tk.Frame(parent)
        alt_pdf_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        tk.Button(alt_pdf_frame, text="🖨️ Seçili Öğrencilerin İzin Kartlarını PDF Yap", bg="#4CAF50", fg="white", font=("Segoe UI", 11, "bold"), command=lambda: self.pdf_olustur("izin")).pack(expand=True)

    # --- SEKME 2: ZİYARETÇİ KARTI ---
    def arayuz_ziyaretci_karti(self, parent):
        tk.Label(parent, text="Ziyaretçi Kartı Oluşturma", font=("Segoe UI", 14, "bold")).pack(pady=(20, 10))
        bilgi_frame = tk.Frame(parent, bg="#f9f9f9", padx=20, pady=20, relief="groove", borderwidth=2)
        bilgi_frame.pack(pady=10)
        tk.Label(bilgi_frame, text="Kaç adet ziyaretçi kartı basmak istiyorsunuz?", font=("Segoe UI", 11), bg="#f9f9f9").pack(pady=5)
        self.ent_ziyaretci_adet = tk.Entry(bilgi_frame, font=("Segoe UI", 14), width=10, justify="center")
        self.ent_ziyaretci_adet.pack(pady=10)
        self.ent_ziyaretci_adet.insert(0, "1")
        tk.Button(bilgi_frame, text="🖨️ Ziyaretçi Kartlarını PDF Yap", bg="#D32F2F", fg="white", font=("Segoe UI", 11, "bold"), command=lambda: self.pdf_olustur("ziyaretci")).pack(pady=10)

    # --- SEKME 3: KİMLİK KARTI ---
    def arayuz_kimlik_karti(self, parent):
        tk.Label(parent, text="Öğrenci Kimlik Kartı Oluşturma", font=("Segoe UI", 14, "bold")).pack(pady=(10, 5))
        tk.Label(parent, text="Listeden çift tıklayarak seçim yapın.", font=("Segoe UI", 10), fg="gray").pack(pady=5)

        arama_frame = tk.Frame(parent, pady=5)
        arama_frame.pack(fill=tk.X)
        tk.Label(arama_frame, text="🔍 Ara:").pack(side=tk.LEFT)
        
        self.ent_arama_kimlik = tk.Entry(arama_frame, fg="gray")
        self.ent_arama_kimlik.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.ent_arama_kimlik.insert(0, "Okul No veya Ad Soyad ile arama yapın...")
        self.ent_arama_kimlik.bind("<FocusIn>", lambda e: self._ipucu_temizle(self.ent_arama_kimlik, "Okul No veya Ad Soyad ile arama yapın..."))
        self.ent_arama_kimlik.bind("<FocusOut>", lambda e: self._ipucu_geri_getir(self.ent_arama_kimlik, "Okul No veya Ad Soyad ile arama yapın..."))
        self.ent_arama_kimlik.bind("<KeyRelease>", self.arama_yap_kimlik)

        self.tablo_kimlik = ttk.Treeview(parent, columns=("Sec", "No", "Ad Soyad", "Sınıf"), show="headings", height=8)
        self.tablo_kimlik.heading("Sec", text="Seç")
        self.tablo_kimlik.heading("No", text="Okul No")
        self.tablo_kimlik.heading("Ad Soyad", text="Adı Soyadı")
        self.tablo_kimlik.heading("Sınıf", text="Sınıfı")
        
        self.tablo_kimlik.column("Sec", width=50, anchor="center")
        self.tablo_kimlik.column("No", width=80, anchor="center")
        self.tablo_kimlik.column("Ad Soyad", width=200)
        self.tablo_kimlik.column("Sınıf", width=150)
        
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=self.tablo_kimlik.yview)
        self.tablo_kimlik.configure(yscroll=scrollbar.set)
        self.tablo_kimlik.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tablo_kimlik.bind("<Double-1>", self.satir_sec_kimlik)

        tk.Button(parent, text="🖨️ Seçili Öğrencilerin Kimlik Kartlarını PDF Yap", bg="#8E24AA", fg="white", font=("Segoe UI", 11, "bold"), command=lambda: self.pdf_olustur("kimlik")).pack(fill=tk.X, pady=10)

    # --- HAKKINDA PENCERESİ ---
    def hakkinda_penceresi(self):
        pencere = tk.Toplevel(self.root)
        pencere.title("Hakkında - Okul Kart Oluşturucu")
        pencere.geometry("500x450")
        pencere.resizable(False, False)
        pencere.grab_set()

        tk.Label(pencere, text="🎒 Okul Kart Oluşturucu", font=("Segoe UI", 16, "bold"), fg="#2E8B57").pack(pady=(20, 5))
        tk.Label(pencere, text=f"Sürüm: {MEVCUT_SURUM}", font=("Segoe UI", 10), fg="gray").pack(pady=(0, 15))

        aciklama = """
        Bu program, okul yöneticileri ve öğretmenlerin ihtiyaç duyduğu 
        Öğle Arası İzin Kartı, Ziyaretçi Kartı ve Öğrenci Kimlik Kartı 
        gibi belgeleri hızlı ve pratik bir şekilde oluşturup PDF olarak 
        kaydetmelerini sağlar.

        • E-Okul ve Taşımalı Excel listeleri ile tam uyumludur.
        • Manuel öğrenci ekleme ve silme özelliği vardır.
        • Verileriniz yerel veritabanında (SQLite) güvenle saklanır.
        • MEB kurum renkleri ve logolar desteklenir.
        
        Geliştirici: [Adınız Soyadınız]
        GitHub: github.com/kullanici_adiniz
        """
        tk.Label(pencere, text=aciklama, font=("Segoe UI", 9), justify="left", wraplength=450).pack(pady=10)

        btn_frame = tk.Frame(pencere)
        btn_frame.pack(pady=20)

        def readme_ac():
            base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            readme_yolu = os.path.join(base_path, "README.md")
            if not os.path.exists(readme_yolu):
                readme_yolu = "README.md"

            if os.path.exists(readme_yolu):
                if os.name == 'nt':
                    os.startfile(readme_yolu)
                else:
                    subprocess.call(('open', readme_yolu))
            else:
                messagebox.showinfo("Bilgi", "README.md dosyası bulunamadı. Lütfen dosyanın programla aynı dizinde olduğundan emin olun.")

        tk.Button(btn_frame, text="📄 README Dosyasını Aç", bg="#2196F3", fg="white", command=readme_ac).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Kapat", bg="#9E9E9E", fg="white", command=pencere.destroy).pack(side=tk.LEFT, padx=10)

    # --- YARDIMCI FONKSİYONLAR ---
    def _etiket_input(self, parent, etiket, varsayilan):
        tk.Label(parent, text=etiket, bg="#f4f4f4").pack(anchor="w")
        ent = tk.Entry(parent)
        ent.insert(0, varsayilan)
        ent.pack(fill=tk.X, pady=(0, 8))
        return ent

    def _ipucu_temizle(self, entry, ipucu):
        if entry.get() == ipucu:
            entry.delete(0, tk.END)
            entry.config(fg="black")

    def _ipucu_geri_getir(self, entry, ipucu):
        if not entry.get():
            entry.insert(0, ipucu)
            entry.config(fg="gray")

    def ogrenci_sil(self):
        secilenler = []
        for child in self.tablo.get_children():
            degerler = self.tablo.item(child, "values")
            if degerler[0] == "[ X ]":
                secilenler.append(degerler[1])
        
        if not secilenler:
            messagebox.showwarning("Uyarı", "Lütfen silmek istediğiniz öğrencileri tablodan seçin.")
            return

        cevap = messagebox.askyesno("Emin misiniz?", f"Seçili {len(secilenler)} öğrenci kalıcı olarak silinecek. Onaylıyor musunuz?")
        if cevap:
            import sqlite3
            conn = sqlite3.connect("okul_veritabani.db")
            cursor = conn.cursor()
            for no in secilenler:
                cursor.execute("DELETE FROM ogrenciler WHERE okul_no = ?", (no,))
            conn.commit()
            conn.close()

            for item in self.tablo.get_children():
                degerler = self.tablo.item(item, "values")
                if degerler[1] in secilenler:
                    self.tablo.delete(item)
            
            self.veri_df = self.veri_df[~self.veri_df["okul_no"].isin(secilenler)]
            messagebox.showinfo("Başarılı", "Seçili öğrenciler silindi.")

    def manuel_ekle(self):
        pencere = tk.Toplevel(self.root)
        pencere.title("Manuel Öğrenci Ekle")
        pencere.geometry("320x320")
        pencere.grab_set()

        tk.Label(pencere, text="Okul No:").pack(pady=(10, 2))
        ent_no = tk.Entry(pencere)
        ent_no.pack()

        tk.Label(pencere, text="Adı Soyadı:").pack(pady=2)
        ent_ad = tk.Entry(pencere)
        ent_ad.pack()

        tk.Label(pencere, text="Sınıfı:").pack(pady=2)
        ent_sinif = tk.Entry(pencere)
        ent_sinif.pack()

        tk.Label(pencere, text="Taşımalı Durumu:").pack(pady=2)
        cmb_tasimali = ttk.Combobox(pencere, values=["Evet", "Hayır"], state="readonly")
        cmb_tasimali.set("Hayır")
        cmb_tasimali.pack()

        def kaydet():
            no = ent_no.get().strip()
            ad = ent_ad.get().strip()
            sinif = sinif_formatla(ent_sinif.get().strip())
            tasimali = cmb_tasimali.get()

            if not no or not ad:
                messagebox.showerror("Hata", "Okul No ve Ad Soyad zorunludur.")
                return
            
            yeni_kayit = pd.DataFrame([{"okul_no": no, "ad_soyad": ad, "sinif": sinif, "tasimali_durum": tasimali}])
            
            if self.veri_df.empty:
                self.veri_df = yeni_kayit
            else:
                self.veri_df = pd.concat([self.veri_df, yeni_kayit], ignore_index=True)
            
            ogrencileri_kaydet(self.veri_df)
            self.tabloya_yaz(self.veri_df)
            pencere.destroy()
            messagebox.showinfo("Başarılı", f"{ad} listeye eklendi.")

        tk.Button(pencere, text="Kaydet", bg="#4CAF50", fg="white", command=kaydet).pack(pady=20)

    def arama_yap(self, event=None):
        kelime = self.ent_arama.get().lower()
        if kelime == self.ipucu_metni.lower() or self.veri_df.empty: return
        filtreli = self.veri_df[self.veri_df.astype(str).apply(lambda x: x.str.lower().str.contains(kelime).any(), axis=1)]
        for i in self.tablo.get_children(): self.tablo.delete(i)
        for _, row in filtreli.iterrows():
            tasimali = row.get("tasimali_durum", "")
            self.tablo.insert("", tk.END, values=("[  ]", row["okul_no"], row["ad_soyad"], row["sinif"], tasimali))

    def arama_yap_kimlik(self, event=None):
        ipucu = "Okul No veya Ad Soyad ile arama yapın..."
        kelime = self.ent_arama_kimlik.get().lower()
        if kelime == ipucu.lower() or self.veri_df.empty: return
        filtreli = self.veri_df[self.veri_df.astype(str).apply(lambda x: x.str.lower().str.contains(kelime).any(), axis=1)]
        for i in self.tablo_kimlik.get_children(): self.tablo_kimlik.delete(i)
        for _, row in filtreli.iterrows():
            self.tablo_kimlik.insert("", tk.END, values=("[  ]", row["okul_no"], row["ad_soyad"], row["sinif"]))

    def tabloya_yaz(self, df):
        for i in self.tablo.get_children(): self.tablo.delete(i)
        for _, row in df.iterrows():
            tasimali = row.get("tasimali_durum", "")
            self.tablo.insert("", tk.END, values=("[  ]", row["okul_no"], row["ad_soyad"], row["sinif"], tasimali))
        if hasattr(self, 'tablo_kimlik'):
            for i in self.tablo_kimlik.get_children(): self.tablo_kimlik.delete(i)
            for _, row in df.iterrows():
                self.tablo_kimlik.insert("", tk.END, values=("[  ]", row["okul_no"], row["ad_soyad"], row["sinif"]))

    def satir_sec(self, event):
        secili = self.tablo.selection()
        if not secili: return
        for item in secili:
            degerler = self.tablo.item(item, "values")
            yeni_secim = "[ X ]" if degerler[0] == "[  ]" else "[  ]"
            self.tablo.item(item, values=(yeni_secim, degerler[1], degerler[2], degerler[3], degerler[4]))

    def satir_sec_kimlik(self, event):
        secili = self.tablo_kimlik.selection()
        if not secili: return
        for item in secili:
            degerler = self.tablo_kimlik.item(item, "values")
            yeni_secim = "[ X ]" if degerler[0] == "[  ]" else "[  ]"
            self.tablo_kimlik.item(item, values=(yeni_secim, degerler[1], degerler[2], degerler[3]))

    def logo_sec(self):
        dosya = filedialog.askopenfilename(filetypes=[("Resim", "*.png *.jpg *.jpeg")])
        if dosya:
            self.okul_logo_yolu = dosya
            self.lbl_logo.config(text=f"Seçildi: ...{dosya[-15:]}", fg="green")
            self.onizleme_guncelle()

    def tasimali_yukle(self):
        dosya = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xls")])
        if not dosya: return
        try:
            yeni_df = tasimali_oku(dosya)
            self.veri_df = yeni_df if self.veri_df.empty else pd.concat([self.veri_df, yeni_df]).drop_duplicates(subset=["okul_no"], keep="last")
            self.tabloya_yaz(self.veri_df)
            ogrencileri_kaydet(self.veri_df)            
            self.lbl_durum.config(text=f"✅ {len(self.veri_df)} öğrenci listelendi.", fg="green")
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    def eokul_yukle(self):
        dosya = filedialog.askopenfilename(filetypes=[("Excel", "*.xls *.xlsx")])
        if not dosya: return
        try:
            yeni_df = eokul_oku(dosya)
            self.veri_df = yeni_df if self.veri_df.empty else pd.concat([self.veri_df, yeni_df]).drop_duplicates(subset=["okul_no"], keep="last")
            self.tabloya_yaz(self.veri_df)
            ogrencileri_kaydet(self.veri_df)            
            self.lbl_durum.config(text=f"✅ {len(self.veri_df)} öğrenci listelendi.", fg="green")
        except Exception as e:
            messagebox.showerror("Hata", str(e))

    def veritabanindan_yukle(self):
        df = ogrencileri_yukle()
        if df.empty:
            messagebox.showwarning("Uyarı", "Veritabanında kayıtlı öğrenci bulunamadı.")
            return
        self.veri_df = df
        self.tabloya_yaz(df)
        self.lbl_durum.config(text=f"✅ Veritabanından {len(df)} öğrenci yüklendi.", fg="green")

    def foto_sec(self):
        self.foto_klasoru = filedialog.askdirectory()
        if self.foto_klasoru:
            self.lbl_durum.config(text=f"Foto Klasörü: ...{self.foto_klasoru[-15:]}", fg="blue")

    def ayarlari_kaydet_btn(self):
        yeni_ayarlar = self.kayitli_ayarlar.copy()
        yeni_ayarlar.update({
            "okul_adi": self.ent_okul.get(), "mudur_adi": self.ent_mudur.get(),
            "yil": self.ent_yil.get(), "saat": self.ent_saat.get(),
            "renk": self.cmb_renk.get(), "okul_logo_yolu": self.okul_logo_yolu
        })
        ayarlari_kaydet(yeni_ayarlar)
        self.kayitli_ayarlar = yeni_ayarlar
        messagebox.showinfo("Başarılı", "Ayarlarınız kaydedildi.")

    def _secili_ogrencileri_al(self, tablo):
        secilenler = []
        for child in tablo.get_children():
            degerler = tablo.item(child, "values")
            if degerler[0] == "[ X ]":
                secilenler.append({"okul_no": degerler[1], "ad_soyad": degerler[2], "sinif": degerler[3]})
        return secilenler

    def pdf_olustur(self, kart_tipi):
        if kart_tipi == "izin":
            secilenler = self._secili_ogrencileri_al(self.tablo)
            if not secilenler:
                messagebox.showwarning("Uyarı", "Lütfen tablodan en az bir öğrenci seçin.")
                return
            ayarlar = {
                "okul_adi": self.ent_okul.get(), "mudur_adi": self.ent_mudur.get(),
                "yil": self.ent_yil.get(), "saat": self.ent_saat.get(),
                "baslik": "ÖĞLE ARASI ÇIKIŞ İZİN KARTI",
                "alt_yazi": "Velisinin izniyle öğle arasında okuldan çıkabilir.",
                "renk": self.meb_renkleri[self.cmb_renk.get()],
                "foto_ekle": True, "foto_klasoru": self.foto_klasoru,
                "okul_logo_yolu": self.okul_logo_yolu
            }
            kayit_yolu = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="izin_kartlari.pdf")
            if kayit_yolu:
                try:
                    pdf_uret(secilenler, ayarlar, kayit_yolu)
                    messagebox.showinfo("Başarılı", f"İzin kartları kaydedildi:\n{kayit_yolu}")
                except Exception as e:
                    messagebox.showerror("PDF Hatası", str(e))

        elif kart_tipi == "ziyaretci":
            try:
                adet_str = self.ent_ziyaretci_adet.get().strip()
                if not adet_str.isdigit() or int(adet_str) <= 0:
                    messagebox.showerror("Hata", "Lütfen geçerli bir sayı giriniz.")
                    return
                adet = int(adet_str)
            except:
                messagebox.showerror("Hata", "Lütfen sadece sayı giriniz.")
                return
            son_no = self.kayitli_ayarlar.get("son_ziyaretci_no", 0)
            baslangic_no = son_no
            if son_no > 0:
                cevap = messagebox.askyesno("Hafıza", f"Daha önce en son {son_no} numaralı kart basılmış.\nKaldığınız yerden devam edilsin mi?")
                if not cevap: baslangic_no = 0 
            secilen_renk = self.meb_renkleri.get(self.cmb_renk.get(), "#D32F2F")
            ayarlar = {"renk": secilen_renk, "okul_adi": self.ent_okul.get()}
            kayit_yolu = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="ziyaretci_kartlari.pdf")
            if kayit_yolu:
                try:
                    ziyaretci_kart_uret(baslangic_no, adet, ayarlar, kayit_yolu)
                    yeni_son_no = baslangic_no + adet
                    self.kayitli_ayarlar["son_ziyaretci_no"] = yeni_son_no
                    ayarlari_kaydet(self.kayitli_ayarlar)
                    messagebox.showinfo("Başarılı", f"{adet} adet Ziyaretçi Kartı kaydedildi.\nSon numara: {yeni_son_no}")
                except Exception as e:
                    messagebox.showerror("PDF Hatası", str(e))

        elif kart_tipi == "kimlik":
            secilenler = self._secili_ogrencileri_al(self.tablo_kimlik)
            if not secilenler:
                messagebox.showwarning("Uyarı", "Lütfen tablodan en az bir öğrenci seçin.")
                return
            ayarlar = {
                "okul_adi": self.ent_okul.get(), "mudur_adi": self.ent_mudur.get(),
                "yil": self.ent_yil.get(), "renk": self.meb_renkleri["Kimlik (Mor)"],
                "foto_ekle": True, "foto_klasoru": self.foto_klasoru,
                "okul_logo_yolu": self.okul_logo_yolu
            }
            kayit_yolu = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], initialfile="kimlik_kartlari.pdf")
            if kayit_yolu:
                try:
                    ogrenci_kimlik_uret(secilenler, ayarlar, kayit_yolu)
                    messagebox.showinfo("Başarılı", f"Kimlik kartları kaydedildi:\n{kayit_yolu}")
                except Exception as e:
                    messagebox.showerror("PDF Hatası", str(e))

if __name__ == "__main__":
    yeni_var, surum, sayfa_linki = guncelleme_kontrol_et()
    if yeni_var:
        import tkinter.messagebox as msgbox
        root_guncelleme = tk.Tk()
        root_guncelleme.withdraw() 
        cevap = msgbox.askyesno("Yeni Güncelleme Mevcut", f"Yeni sürüm ({surum}) yayınlandı!\n\nİndirme sayfasına gitmek ister misiniz?")
        if cevap:
            webbrowser.open(sayfa_linki)
        root_guncelleme.destroy()

    root = tk.Tk()
    app = IzinKartiApp(root)
    root.mainloop()