import sys
from PyQt5.QtWidgets import QApplication
from database.database import (
create_database, add_file, file_exists, fetch_files, reset_database
)
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import shutil
import json
import requests
import numpy as np
import subprocess
import cv2
import paramiko
import boto3
import atexit
import time
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, 
    QApplication, QScrollArea, QDialog, QFormLayout, QDialogButtonBox,
    QLineEdit, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QMenu, QAction
)
from PyQt5.QtGui import QImage, QPixmap, QCursor
from PyQt5.QtCore import QTimer, Qt
from pyzbar.pyzbar import decode
from datetime import datetime
from database.scheduler import start_schedule_thread
from views.dashboard_view import DashboardView

#database.create_database()

class UploadDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setWindowTitle('Yükleme Seçenekleri')
        
        self.layout = QFormLayout()

        self.polypus_check = QCheckBox('Polypus')
        self.scp_check = QCheckBox('SCP')
        self.aws_s3_check = QCheckBox('AWS S3')
        self.all_check = QCheckBox('Tüm Hesaplara Yükle')
        
        self.layout.addRow(self.polypus_check)
        self.layout.addRow(self.scp_check)
        self.layout.addRow(self.aws_s3_check)
        self.layout.addRow(self.all_check)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)
        
        self.layout.addWidget(self.button_box)
        self.setLayout(self.layout)

    def get_selected_options(self):
        selected_options = []
        if self.all_check.isChecked():
            selected_options = ['Polypus', 'SCP', 'AWS S3']
        else:
            if self.polypus_check.isChecked():
                selected_options.append('Polypus')
            if self.scp_check.isChecked():
                selected_options.append('SCP')
            if self.aws_s3_check.isChecked():
                selected_options.append('AWS S3')
        return selected_options

class CameraPanel(QWidget):
    def __init__(self):
        super().__init__()

        self.camera = cv2.VideoCapture(0)

        if not self.camera.isOpened():
            print("Kamera açılamadı!")
            self.camera = None  # Kamera açılamazsa None olarak ayarlayın
        else:
            print("Kamera başarıyla açıldı.")
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.capture_button_timer = QTimer()
        self.capture_button_timer.setSingleShot(True)  # Tek seferlik tetikleme
        self.capture_button_timer.timeout.connect(self.enable_capture_button)
        
        self.image_list = []
        self.selected_images = []
        self.barkod_numarasi = ""
        self.barkod_okuma_aktif = True

        self.settings_controller = None

        self.init_ui()
        self.apply_styles()

    def init_ui(self):
        # Ana düzen
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Sol kısımda yer alan checkbox’lar ve kontrol butonu
        checkbox_layout = QVBoxLayout()
        self.check_button = QPushButton('Kontrol Et')
        self.check_button.setFixedWidth(150)  # Genişliği daralt
        self.check_button.clicked.connect(self.check_devices)
        checkbox_layout.addWidget(self.check_button)

        self.camera_check = QCheckBox('Kamera Bağlı')
        self.camera_check.setChecked(True)
        self.camera_check.setEnabled(False)
        checkbox_layout.addWidget(self.camera_check)

        self.keyboard_check = QCheckBox('Klavye Bağlı')
        self.keyboard_check.setChecked(True)
        self.keyboard_check.setEnabled(False)
        checkbox_layout.addWidget(self.keyboard_check)

        self.mouse_check = QCheckBox('Fare Bağlı')
        self.mouse_check.setChecked(True)
        self.mouse_check.setEnabled(False)
        checkbox_layout.addWidget(self.mouse_check)

        self.barcode_check = QCheckBox('Barkod Tarayıcı Bağlı')
        self.barcode_check.setChecked(True)
        self.barcode_check.setEnabled(False)
        checkbox_layout.addWidget(self.barcode_check)

        self.setLayout(main_layout)

        # Sol üstteki yönetim paneli butonu
        self.management_button = QPushButton('Yönetim Paneline Git')
        self.management_button.clicked.connect(self.open_management_panel)

        # Kamera ve "Çek" butonu
        camera_layout = QVBoxLayout()
        self.camera_label = QLabel()
        self.camera_label.setFixedSize(640, 480)
        camera_layout.addWidget(self.camera_label)

        # Butonları hizalama düzeni
        button_layout = QHBoxLayout()
        self.capture_button = QPushButton('Çek')
        self.capture_button.clicked.connect(self.capture_image)
        button_layout.addWidget(self.capture_button)

        self.upload_button = QPushButton('Yükle')
        self.upload_button.clicked.connect(self.show_upload_dialog)
        button_layout.addWidget(self.upload_button)

        self.scan_button = QPushButton('Barkod Oku')
        self.scan_button.clicked.connect(self.toggle_barcode_scan)
        button_layout.addWidget(self.scan_button)

        camera_layout.addLayout(button_layout)

        # Barkod numarasını göstermek için etiket
        self.barkod_label = QLabel()
        self.barkod_label.setStyleSheet("color: #F2F2F2; font-size: 14px;")
        camera_layout.addWidget(self.barkod_label)
        
        # Manuel barkod girişi için QLineEdit alanı oluştur
        self.manual_barcode_input = QLineEdit()
        self.manual_barcode_input.setPlaceholderText('Barkod Numarasını Girin')
        self.manual_barcode_input.returnPressed.connect(self.process_manual_barcode)
        self.process_button = QPushButton('Barkodu İşle')
        self.process_button.clicked.connect(self.process_manual_barcode)
        camera_layout.addWidget(self.manual_barcode_input)
        camera_layout.addWidget(self.process_button)

        # Fotoğraf listesi (alt kısımda)
        self.image_container = QWidget()
        self.image_layout = QHBoxLayout()  # Düzeni yatay olarak ayarlayalım
        self.image_container.setLayout(self.image_layout)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.image_container)
        self.scroll_area.setFixedHeight(300)  # Daha fazla alan ekleyelim

        # Soldaki düzen (Kontrol butonu ve checkbox'lar)
        left_layout = QVBoxLayout()
        left_layout.addWidget(self.management_button, alignment=Qt.AlignmentFlag.AlignLeft)
        left_layout.addLayout(checkbox_layout)
        
        # Sol taraf - Arama Çubuğu ve Liste
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText('Dosya isimlerini arayın...')
        self.search_box.textChanged.connect(self.update_file_list)

        self.file_list = QListWidget()

        left_layout.addWidget(self.search_box)
        left_layout.addWidget(self.file_list)

        # Üstteki düzen (Sol kısım ve kamera)
        top_layout = QHBoxLayout()
        top_layout.addLayout(left_layout)
        top_layout.addLayout(camera_layout)

        # Ana düzeni yapılandır
        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.scroll_area)

        self.setLayout(main_layout)
        self.setWindowTitle('Kamera Paneli')
        self.setGeometry(100, 100, 1200, 900)
        self.show()

    def update_file_list(self):
        search_text = self.search_box.text().lower()
        self.file_list.clear()

        for file_name, platform_id, directory in fetch_files():
            if search_text in file_name.lower() or search_text in platform_id.lower():
                item_text = f"{file_name} - {platform_id} - {directory}"
                self.file_list.addItem(QListWidgetItem(item_text))
                
    def load_settings(self, filename):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return None                

    def show_upload_dialog(self):
        dialog = UploadDialog(self)
        
        # Ayarların geçerliliğini kontrol et ve ilgili checkboxları pasif hale getir
        aws_s3_data = self.load_settings('aws_s3_settings.json')
        scp_data = self.load_settings('scp_settings.json')
        polypus_data = self.load_settings('polypus_settings.json')
        
        aws_s3_valid = bool(aws_s3_data and aws_s3_data.get('aws_access_key') and aws_s3_data.get('aws_secret_key') and aws_s3_data.get('bucket_name'))
        scp_valid = bool(scp_data and scp_data.get('scp_ip') and scp_data.get('scp_user') and scp_data.get('scp_password'))
        polypus_valid = bool(polypus_data and polypus_data.get('polypus_company') and polypus_data.get('polypus_user') and polypus_data.get('polypus_password'))

        if not aws_s3_valid:
            dialog.aws_s3_check.setEnabled(False)
        if not scp_valid:
            dialog.scp_check.setEnabled(False)
        if not polypus_valid:
            dialog.polypus_check.setEnabled(False)
        
        # Tüm hesaplara yükle seçeneği, sadece tüm ayarlar geçerli olduğunda aktif olsun
        all_valid = aws_s3_valid and scp_valid and polypus_valid
        if not all_valid:
            dialog.all_check.setEnabled(False)
        
        if dialog.exec():
            selected_options = dialog.get_selected_options()
            if selected_options:
                self.upload_images(selected_options)
            else:
                print("Herhangi bir hesap seçilmedi.")

    def get_today_date(self):
        return datetime.now().strftime('%Y/%m/%d')            

    def upload_images(self, selected_options):        
        if not self.selected_images:
            print("Yüklenecek görüntü yok.")
            return
            
        today_date = self.get_today_date().replace('/', '')
        directory = f"GörüntüKontrolSistemi/{today_date}/"
        
        all_success = True

        for image_path in self.selected_images:
            file_name = os.path.basename(image_path)
            
            for platform in selected_options:
                # Platform bilgilerini belirleyici string
                platform_info = f"{platform.lower()}:{self.get_platform_info(platform)}"

                if file_exists(file_name, platform_info, directory):
                    print(f"{file_name} zaten yüklendi, atlanıyor.")
                    continue

                success = False
                if platform == "Polypus":
                    success = self.upload_to_polypus(image_path, directory)

                elif platform == "SCP":
                    success = self.upload_to_scp(image_path, directory)

                elif platform == "AWS S3":
                    success = self.upload_to_aws_s3(image_path, directory)

                if success:
                    print(f"{image_path} {platform} hesabına başarıyla yüklendi.")
                    add_file(file_name, platform_info, directory)
                    item_text = f"{file_name} - {platform_info} - {directory}"
                    self.file_list.insertItem(0, QListWidgetItem(item_text))
                else:
                    print(f"{image_path} {platform} hesabına yüklenemedi.")
                    all_success = False  # Herhangi bir yükleme başarısızsa flag'i güncelle

        if all_success:
            self.cleanup_after_upload()
            self.show_success_dialog()
        else:
            print("Bazı fotoğraflar yüklenemedi, temizlik işlemi yapılmadı.")

    def get_platform_info(self, platform):
        if platform == "SCP":
            return self.load_settings('scp_settings.json').get('scp_ip')
        elif platform == "AWS S3":
            return self.load_settings('aws_s3_settings.json').get('bucket_name')
        elif platform == "Polypus":
            return self.load_settings('polypus_settings.json').get('polypus_company')
        return ""

    def show_success_dialog(self):
        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setWindowTitle("Yükleme Başarılı")
        msg_box.setText("Fotoğraflar başarıyla yüklendi!")
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec()  

    def cleanup_after_upload(self):
        # Yüklenen fotoğrafları sil
        for timestamp, image_file in self.image_list:
            try:
                if os.path.isfile(image_file):
                    os.remove(image_file)
                    print(f"Silindi: {image_file}")
            except Exception as e:
                    print(f"Silme hatası: {e}")

        self.image_list.clear()
        self.update_image_list()
                
    def upload_to_polypus(self, file_path, directory):
        try:
            config = self.load_settings('polypus_settings.json')
            polypus_url = "https://worldef.polypus.app/#!/dashboard"
            polypus_company = config.get("polypus_company")
            polypus_user = config.get("polypus_user")
            polypus_password = config.get("polypus_password")

            if not polypus_company or not polypus_user or not polypus_password:
                raise ValueError("Polypus ayarları eksik veya geçersiz.")

            headers = {'Company-Name': polypus_company}
            files = {'file': open(file_path, 'rb')}
            response = requests.post(polypus_url, auth=(polypus_user, polypus_password), files=files, headers=headers)

            return response.status_code == 200
        except Exception as e:
            print(f"Polypus yükleme hatası: {e}")
            return False

    def upload_to_scp(self, file_path, directory):
        try:
            config = self.load_settings('scp_settings.json')
            scp_ip = config.get('scp_ip')
            scp_user = config.get('scp_user')
            scp_password = config.get('scp_password')

            if not scp_ip or not scp_user or not scp_password:
                raise ValueError("SCP ayarları eksik veya geçersiz.")

            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(scp_ip, port=22, username=scp_user, password=scp_password)
            sftp = ssh.open_sftp()
            
            # Temel ve güncel dizinler
            base_directory = '/home/' + scp_user + '/GörüntüKontrolSistemi/'
            today_date = self.get_today_date().replace('/', '')
            remote_directory = os.path.join(base_directory, today_date).replace("\\", "/")
            
            print(f"Temel dizin: {base_directory}")
            print(f"Güncel dizin: {remote_directory}")

            # Temel dizini oluştur
            try:
                sftp.chdir(base_directory)  # Temel dizine git
                print(f"{base_directory} mevcut.")
            except IOError:
                print(f"{base_directory} mevcut değil, oluşturuluyor.")
                sftp.mkdir(base_directory)  # Temel dizini oluştur
                sftp.chdir(base_directory)

            # Güncel dizini oluştur
            try:
                sftp.chdir(remote_directory)  # Güncel dizine git
                print(f"{remote_directory} mevcut.")
            except IOError:
                print(f"{remote_directory} mevcut değil, oluşturuluyor.")
                sftp.mkdir(remote_directory)  # Güncel dizini oluştur
                sftp.chdir(remote_directory)

            # Dosyayı yükle
            remote_file_path = os.path.join(remote_directory, os.path.basename(file_path)).replace("\\", "/")
            print(f"Yüklenen dosya: {remote_file_path}")
            sftp.put(file_path, remote_file_path)
            
            # Bağlantıları kapat
            sftp.close()
            ssh.close()
            return True
        except Exception as e:
            print(f"SCP yükleme hatası: {e}")
            return False


    def upload_to_aws_s3(self, file_path, directory):
        try:
            config = self.load_settings('aws_s3_settings.json')
            aws_access_key = config.get("aws_access_key")
            aws_secret_key = config.get("aws_secret_key")
            bucket_name = config.get("bucket_name")

            if not aws_access_key or not aws_secret_key or not bucket_name:
                raise ValueError("AWS S3 ayarları eksik veya geçersiz.")

            s3 = boto3.client('s3', aws_access_key_id=aws_access_key, aws_secret_access_key=aws_secret_key)
            s3_key = f'GörüntüKontrolSistemi/{directory}/{os.path.basename(file_path)}'
            s3.upload_file(file_path, bucket_name, s3_key)
            return True
        except Exception as e:
            print(f"AWS S3 yükleme hatası: {e}")
            return False

        except Exception as e:
            print(f"AWS S3 yükleme hatası: {e}")
            return False

    def update_frame(self):
        try:
            if self.camera and self.camera.isOpened():
                ret, frame = self.camera.read()
                if not ret:
                    print("Kare alınamadı.")
                    return

                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                if self.barkod_okuma_aktif:
                    decoded_objects = decode(frame_rgb)
                    for obj in decoded_objects:
                        self.barkod_numarasi = obj.data.decode('utf-8')
                        self.barkod_label.setText(f"Okunan Barkodun Numarası: {self.barkod_numarasi}")
                        self.barkod_label.setStyleSheet("color: blue; font-size: 20px;")
                        self.capture_button.setEnabled(True)
                        break

                h, w, ch = frame_rgb.shape
                bytes_per_line = ch * w
                q_img = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
                self.camera_label.setPixmap(QPixmap.fromImage(q_img))
            else:
                self.camera_check.setChecked(False)
        except Exception as e:
            print(f"Bir hata oluştu: {e}")



    def capture_image(self):
        if self.camera and self.camera.isOpened():
            try:
                ret, frame = self.camera.read()
                if not ret:
                    raise ValueError("Kamera görüntüsü alınamadı")

                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                image_file = f'Captured/{self.barkod_numarasi}_{timestamp}.png'

                # 'Captured' klasörünü oluştur
                if not os.path.exists('Captured'):
                    os.makedirs('Captured')

                # Frame formatını kontrol et ve dönüştür
                if frame.shape[2] == 4:
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_RGBA2RGB)
                elif frame.shape[2] == 3:
                    frame_rgb = frame
                    if frame_rgb.shape[2] == 3 and frame_rgb.dtype == np.uint8:
                        frame_rgb = cv2.cvtColor(frame_rgb, cv2.COLOR_BGR2RGB)
                else:
                    raise ValueError("Unsupported image format")

                # Görüntüyü kaydet
                if not cv2.imwrite(image_file, cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)):
                    raise ValueError("Görüntü dosyası kaydedilemedi.")

                # Seçilen görüntüler listesine ekleme
                self.selected_images.append(image_file)
                self.image_list.insert(0, (timestamp, image_file))
                self.update_image_list()

                print(f"Fotoğraf başarıyla kaydedildi: {image_file}")

            except Exception as e:
                print(f"An error occurred while capturing the image: {e}")
            
            # 0.8 saniye sonra butonu tekrar etkinleştir
            self.capture_button_timer.start(800)

    def enable_capture_button(self):
        self.capture_button.setEnabled(True)

    def toggle_barcode_scan(self):
        self.manual_barcode_input.clear()  # Manuel barkod girişini sıfırla
        if self.barkod_okuma_aktif:
            self.scan_button.setText("Yeni Sipariş")
            self.barkod_label.setText("Barkod okuma aktif. Lütfen barkodu kameraya tutun...")
            self.barkod_label.setStyleSheet("color: green; font-size: 20px;")
            self.capture_button.setEnabled(False)# Çek butonunu işlevsiz yap
        else:
            # Barkod okuma aktif değilse, başlat
            self.barkod_okuma_aktif = True
            self.scan_button.setText("Yeni Sipariş")
            self.barkod_label.setText("Barkod okuma aktif. Lütfen barkodu kameraya tutun...")
            self.barkod_label.setStyleSheet("color: green; font-size: 20px;")
            self.capture_button.setEnabled(False)# Çek butonunu işlevsiz yap
            # Yeni barkod okumaya başla
            self.update_frame()

        def keyPressEvent(self, event):
            if self.manual_barkod_active and event.key() == Qt.Key_Return:
                self.process_manual_barcode()
            else:
                super().keyPressEvent(event)

    def process_manual_barcode(self):
        manual_barkod = self.manual_barcode_input.text().strip()
        if manual_barkod:
            self.barkod_numarasi = manual_barkod
            self.barkod_label.setText(f"Manuel Girilen Barkod Numarası: {self.barkod_numarasi}")
            self.barkod_label.setStyleSheet("color: blue; font-size: 20px;")
            self.capture_button.setEnabled(True)  # Çek butonunu etkinleştir
            
            # Manuel barkod giriş alanını sıfırla
            self.manual_barcode_input.clear()
            
        else:
            self.barkod_label.setText("Barkod numarası girilmedi.")
            self.barkod_label.setStyleSheet("color: red; font-size: 20px;")

    def refresh_barcode_scan(self):
        # Mevcut barkod okuma durumunu değiştirmeden yenile
        self.update_frame()         

    def update_image_list(self):
        # Mevcut görüntüleri temizle
        for i in reversed(range(self.image_layout.count())):
            widget = self.image_layout.itemAt(i).widget()
            if widget is not None:
                widget.deleteLater()

        # Yeni görüntüleri ekle
        for timestamp, image_file in self.image_list:
            image_widget = QWidget()
            image_widget_layout = QVBoxLayout()

            image_pixmap = QPixmap(image_file).scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio)
            image_label = QLabel()
            image_label.setPixmap(image_pixmap)
            image_widget_layout.addWidget(image_label)

            # Fotoğraf ismini iki satıra bölme
            file_name = os.path.basename(image_file)
            if len(file_name) > 20:  # İsim çok uzunsa iki satıra bölelim
                name_label = QLabel(f"{file_name[:len(file_name)//2]}\n{file_name[len(file_name)//2:]}")
            else:
                name_label = QLabel(file_name)
            name_label.setStyleSheet("font-size: 18px;")
            image_widget_layout.addWidget(name_label)
            
            # Sağ tıklama menüsü oluştur
            image_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            image_widget.customContextMenuRequested.connect(lambda pos, file=image_file: self.show_context_menu(pos, file))

            image_widget.setLayout(image_widget_layout)
            self.image_layout.addWidget(image_widget)
            
    def show_context_menu(self, pos, file):
        self.current_image_file = file
        # Sağ tıklama menüsünü göster
        self.context_menu.exec(QCursor.pos())

    def delete_image(self):
        if self.current_image_file:
            try:
                if os.path.exists(self.current_image_file):
                    os.remove(self.current_image_file)
                    print(f"Deleted image file: {self.current_image_file}")
                    
                    # Fotoğrafı yükleme kuyruğundan çıkar
                    if self.current_image_file in self.selected_images:
                        self.selected_images.remove(self.current_image_file)
                    
                    # Fotoğrafı arayüzden kaldır
                    self.update_image_list()
                else:
                    print(f"File not found for deletion: {self.current_image_file}")

            except Exception as e:
                print(f"Error deleting file: {e}")

    def check_devices(self):
        try:
            # WSL içinde Bash betiğini arka planda terminal açılmadan çalıştırıyoruz
            output = subprocess.check_output(
                ['wsl', 'bash', './check_devices.sh'], 
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW  # Terminal penceresini gizlemek için
            )
                
            self.keyboard_check.setChecked(False)
            self.mouse_check.setChecked(False)
            self.camera_check.setChecked(False)
            self.barcode_check.setChecked(False)

            if 'USB keyboard is connected.' in output:
                self.keyboard_check.setChecked(True)
            else:
                self.keyboard_check.setChecked(False)

            if 'USB mouse is connected.' in output:
                self.mouse_check.setChecked(True)
            else:
                self.mouse_check.setChecked(False)
                
            if 'USB barcode scanner is connected.' in output:
                self.barcode_check.setChecked(True)
            else:
                self.barcode_check.setChecked(False)

            if 'CSI camera is connected.' in output:
                self.camera_check.setChecked(True)
            else:
                self.camera_check.setChecked(False)

        except Exception as e:
            print(f"An error occurred while running check_devices.sh: {e}")

    def open_management_panel(self):
        self.management_window = QMainWindow()
        self.management_panel = DashboardView(self.settings_controller)
        self.management_window.setCentralWidget(self.management_panel)  # Widget'ı merkez widget olarak ayarlıyoruz
        self.management_window.setWindowTitle('Yönetim Paneli')
        self.management_window.resize(1200, 800)
        self.management_window.show()  # Pencereyi gösteriyoruz, widget'ı ayrıca göstermiyoruz

    def apply_styles(self):
        try:
            with open('styles/style.qss', 'r') as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            print("QSS dosyası bulunamadı.")

    def closeEvent(self, event):
        try:
            if hasattr(self, 'camera') and self.camera is not None:
                try:
                    self.camera.release()  # Kamera serbest bırakma işlemi
                except Exception as e:
                    print(f"An error occurred while stopping the camera: {e}")

            if hasattr(self, 'timer') and self.timer is not None:
                try:
                    self.timer.stop()  # Timer'ı durdurma
                except Exception as e:
                    print(f"An error occurred while stopping the timer: {e}")

            #reset_database()  # Veritabanını sıfırlama işlemi
            event.accept()  #  Pencereyi kapatma işlemi

        except Exception as e:
            # Genel hata yakalama
            print(f"An unexpected error occurred: {e}")
            event.ignore()  # Hata durumunda pencereyi kapatma işlemini engelle

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = CameraPanel()
    create_database()
    start_schedule_thread()  # Zamanlayıcıyı başlat
    try:
        sys.exit(app.exec_())
    except Exception as e:
        print(f"An error occurred: {e}")
            
