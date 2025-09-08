import schedule
import time
from database.database import reset_database
import threading

def job():
    reset_database()

# Haftada bir, her Pazartesi saat 00:00'da veritabanını sıfırlamak için:
schedule.every().monday.at("00:00").do(job)

def run_schedule():
    while True:
        schedule.run_pending()  # Zamanlayıcıyı sürekli kontrol et
        time.sleep(1)  # 1 saniye bekle

def start_schedule_thread():
    schedule_thread = threading.Thread(target=run_schedule)
    schedule_thread.daemon = True  # Ana program kapanınca thread'i de kapat
    schedule_thread.start()