# veri_islem.py
import pandas as pd
import re
from config import TASIMALI_BEKLEYEN

class VeriHatasi(Exception):
    pass

# ---------------------------------------------------------------
# 1) TAŞIMALI EĞİTİM LİSTESİ (Artık Tümünü Alıyor, Taşımalıları İşaretliyor)
# ---------------------------------------------------------------
def tasimali_oku(dosya) -> pd.DataFrame:
    """Taşımalı Eğitim modülünden alınan Excel'i okur.
    Tüm öğrencileri döndürür ancak 'Aktif Taşınan' = 'Evet' olanları işaretler."""
    df = pd.read_excel(dosya, dtype=str)
    
    eksik = [c for c in TASIMALI_BEKLEYEN if c not in df.columns]
    if eksik:
        raise VeriHatasi(
            f"Dosyada şu sütun(lar) bulunamadı: {', '.join(eksik)}. "
            "Lütfen Taşımalı Eğitim modülünden alınan standart dosyayı yükleyin."
        )
    
    # Filtreleme İPTAL EDİLDİ, tüm liste alınıyor.
    # df = df[df["Aktif Taşınan"].str.strip().str.lower() == "evet"].copy()
    
    df["okul_no"] = df["Öğrenci Numarası"].astype(str).str.strip()
    df["ad_soyad"] = df["Öğrenci Adı"].astype(str).str.strip()
    df["sinif"] = df["Mevcut Şubesi"].astype(str).str.strip()
    
    # Taşımalı durumunu belirten yeni sütun
    df["tasimali_durum"] = df["Aktif Taşınan"].apply(
        lambda x: "Evet" if str(x).strip().lower() == "evet" else "Hayır"
    )

    # Okul No boş olanları at
    df = df[df["okul_no"].str.match(r"^\d+$")]
    return df[["okul_no", "ad_soyad", "sinif", "tasimali_durum"]].reset_index(drop=True)

# ---------------------------------------------------------------
# 2) E-OKUL SINIF LİSTESİ (IOG...)
# ---------------------------------------------------------------
def eokul_oku(dosya) -> pd.DataFrame:
    """E-Okul 'Sınıf Listesi' dosyasını (IOG...) satır satır tarayarak
    gerçek öğrenci satırlarını ayıklar. Özet satırlarını atlar."""
    # .xls / .xlsx fark etmez; header=None ile ham okuma
    df = pd.read_excel(dosya, header=None, dtype=str)
    df = df.fillna("")

    kayitlar = []
    aktif_sinif = ""

    for _, satir in df.iterrows():
        hucreler = [str(x).strip() for x in satir.tolist()]

        # --- Sınıf bilgisini yakala: "... Sınıf / A Şubesi Sınıf Listesi" ---
        for h in hucreler:
            m = re.search(r"(\d+\.\s*Sınıf.*?Şubesi)", h)
            if m and "Sınıf Listesi" in h:
                aktif_sinif = m.group(1).strip()

        # --- Özet satırlarını atla ---
        birlesik = " ".join(hucreler).lower()
        if "öğrenci sayısı" in birlesik:
            continue

        # --- Öğrenci satırı mı? A=sayı (S.No), C=sayı (Okul No) ---
        a = hucreler[0] if len(hucreler) > 0 else ""
        c = hucreler[2] if len(hucreler) > 2 else ""
        f = hucreler[5] if len(hucreler) > 5 else ""   # Adı
        j = hucreler[9] if len(hucreler) > 9 else ""   # Soyadı

        if a.isdigit() and c.isdigit() and f and j:
            kayitlar.append({
                "okul_no": c,
                "ad_soyad": f"{f} {j}".strip(),
                "sinif": aktif_sinif or "-",
            })

    if not kayitlar:
        raise VeriHatasi(
            "E-Okul dosyasında öğrenci satırı bulunamadı. "
            "Lütfen E-Okul'dan alınan standart 'Sınıf Listesi' (IOG...) dosyasını yükleyin."
        )
    return pd.DataFrame(kayitlar).drop_duplicates(subset="okul_no").reset_index(drop=True)

# ---------------------------------------------------------------
# 3) BİRLEŞTİRME (Taşımalı + E-Okul)
# ---------------------------------------------------------------
def birlestir(tasimali_df: pd.DataFrame, eokul_df: pd.DataFrame) -> pd.DataFrame:
    """Taşımalı öğrencilerin sınıf bilgisini E-Okul'dan tamamlar."""
    if eokul_df.empty:
        return tasimali_df
    
    # E-Okul'dan gelen veride taşımalı_durum yoksa ekle (birleşme sırasında hata vermemesi için)
    if "tasimali_durum" not in tasimali_df.columns:
        tasimali_df["tasimali_durum"] = ""
    
    birlesik = tasimali_df.merge(
        eokul_df[["okul_no", "sinif"]].rename(columns={"sinif": "sinif_eokul"}),
        on="okul_no", how="left"
    )
    birlesik["sinif"] = birlesik["sinif_eokul"].fillna(birlesik["sinif"])
    return birlesik.drop(columns=["sinif_eokul"])