import sqlite3
import pandas as pd

DB_ADI = "okul_veritabani.db"

def veritabani_olustur():
    """Veritabanı dosyasını ve tabloyu oluşturur (varsa dokunmaz)."""
    conn = sqlite3.connect(DB_ADI)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ogrenciler (
            okul_no TEXT PRIMARY KEY,
            ad_soyad TEXT,
            sinif TEXT,
            tasimali_durum TEXT
        )
    """)
    conn.commit()
    conn.close()

def ogrencileri_kaydet(df: pd.DataFrame):
    """Pandas DataFrame'ini SQLite veritabanına kaydeder.
    Mevcut kayıtları SİLMEZ, sadece yenileri ekler veya günceller."""
    import sqlite3
    import pandas as pd
    
    conn = sqlite3.connect(DB_ADI)
    
    # Veritabanındaki mevcut verileri al
    try:
        mevcut_df = pd.read_sql_query("SELECT * FROM ogrenciler", conn)
    except Exception:
        mevcut_df = pd.DataFrame()

    if mevcut_df.empty:
        # Veritabanı boşsa doğrudan yaz
        df.to_sql("ogrenciler", conn, if_exists="replace", index=False)
    else:
        # Veritabanında veri varsa, gelen yeni verilerle birleştir (okul_no bazında)
        birlesmis = pd.concat([mevcut_df, df]).drop_duplicates(subset=["okul_no"], keep="last")
        birlesmis.to_sql("ogrenciler", conn, if_exists="replace", index=False)
    
    conn.commit()
    conn.close()

def ogrencileri_yukle() -> pd.DataFrame:
    """Veritabanından öğrencileri okur. Eğer tablo yoksa boş DataFrame döner."""
    try:
        conn = sqlite3.connect(DB_ADI)
        df = pd.read_sql_query("SELECT * FROM ogrenciler", conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()

def veritabani_temizle():
    """Tüm öğrencileri veritabanından siler."""
    conn = sqlite3.connect(DB_ADI)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM ogrenciler")
    conn.commit()
    conn.close()