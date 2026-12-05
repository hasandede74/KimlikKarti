import json
import os
import sys

def _kaynak_yolu(dosya_adi):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, dosya_adi)
    return dosya_adi

AYAR_DOSYASI = "ayarlar.json"

def varsayilan_ayarlar():
    return {
        "okul_adi": "Hasandede İlkokulu",
        "mudur_adi": "Orhan ALKAN",
        "yil": "2026-2027",
        "saat": "12.00 - 13.00",
        "renk": "İlkokul (Açık Mavi)",
        "okul_logo_yolu": "",
        "son_ziyaretci_no": 0  # <-- YENİ EKLENDİ
    }

def ayarlari_yukle():
    if os.path.exists(AYAR_DOSYASI):
        try:
            with open(AYAR_DOSYASI, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return varsayilan_ayarlar()
    return varsayilan_ayarlar()

def ayarlari_kaydet(ayarlar):
    with open(AYAR_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(ayarlar, f, ensure_ascii=False, indent=4)