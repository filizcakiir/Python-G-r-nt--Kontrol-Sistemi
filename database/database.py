import sqlite3
import os

def create_database():
    """Veritabanını ve tabloyu oluşturur."""
    db_path = 'files.db'
    if not os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS uploaded_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT,
                platform TEXT,
                directory TEXT,
                UNIQUE(file_name, platform, directory)
            )
        ''')
        conn.commit()
        conn.close()
        print("Veritabanı ve tablo başarıyla oluşturuldu.")
    else:
        print("Veritabanı zaten mevcut.")

def check_table_structure():
    """Tablo yapısını kontrol eder ve sütun bilgilerini yazdırır."""
    conn = sqlite3.connect('files.db')
    cursor = conn.cursor()
    cursor.execute('PRAGMA table_info(uploaded_files)')
    columns = cursor.fetchall()
    for column in columns:
        print(column)
    conn.close()

def add_file(file_name, platform_id, directory):
    """Dosya bilgilerini veritabanına ekler."""
    try:
        with sqlite3.connect('files.db') as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO uploaded_files (file_name, platform, directory) 
                VALUES (?, ?, ?)
            ''', (file_name, platform_id, directory))
            conn.commit()
            print(f"{file_name} başarıyla eklendi.")
    except sqlite3.IntegrityError:
        print(f"{file_name} zaten veritabanında mevcut.")
    except sqlite3.OperationalError as e:
        print(f"OperationalError: {e}")

def file_exists(file_name, platform_id, directory):
    """Veritabanında dosyanın var olup olmadığını kontrol eder."""
    conn = sqlite3.connect('files.db')
    cursor = conn.cursor()
    cursor.execute('SELECT 1 FROM uploaded_files WHERE file_name = ? AND platform = ? AND directory = ?', (file_name, platform_id, directory))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def fetch_files():
    """Veritabanındaki dosyaları getirir."""
    conn = sqlite3.connect('files.db')
    cursor = conn.cursor()
    cursor.execute("SELECT file_name, platform, directory FROM uploaded_files")
    files = cursor.fetchall()
    conn.close()
    files.reverse()
    return files

def reset_database():
    """Veritabanını sıfırlar ve 'Captured' klasöründeki dosyaları siler."""
    # Veritabanını sıfırla
    conn = sqlite3.connect('files.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM uploaded_files')
    conn.commit()
    conn.close()
    print("Veritabanı sıfırlandı.")

    # 'Captured' klasöründeki dosyaları sil
    captured_dir = 'Captured'
    if os.path.exists(captured_dir):
        for file_name in os.listdir(captured_dir):
            file_path = os.path.join(captured_dir, file_name)
            if os.path.isfile(file_path):
                os.remove(file_path)
        os.rmdir(captured_dir)  # Klasörü sil
        print("'Captured' klasörü ve içindeki dosyalar silindi.")
    else:
        print("'Captured' klasörü bulunamadı.")

# Kodunuzu test etmek için
if __name__ == "__main__":
    create_database()
    check_table_structure()
    # Test ekleme
    add_file('example.png', 'platform1', '/path/to/dir')
    # Test dosya kontrolü
    exists = file_exists('example.png', 'platform1', '/path/to/dir')
    print(f"Dosya var mı: {exists}")
    # Test dosyaları getirme
    files = fetch_files()
    print("Dosyalar:", files)
    # Veritabanını sıfırlama
    reset_database()
