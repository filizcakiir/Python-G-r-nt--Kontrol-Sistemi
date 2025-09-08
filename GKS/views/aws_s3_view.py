from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QWidget, QMessageBox
from utils import save_to_file, load_from_file

class AwsS3View(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.load_settings()  # Ayarları yükle
        self.apply_styles()

    def initUI(self):
        self.setWindowTitle('AWS S3 Ayarları')
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        self.aws_access_key_input = QLineEdit()
        self.aws_secret_key_input = QLineEdit()
        self.bucket_name_input = QLineEdit()
        
        form_layout.addRow('AWS Access Key:', self.aws_access_key_input)
        form_layout.addRow('AWS Secret Key:', self.aws_secret_key_input)
        form_layout.addRow('Bucket Name:', self.bucket_name_input)
        
        save_button = QPushButton('Kaydet')
        save_button.clicked.connect(self.save_settings)
        
        layout.addLayout(form_layout)
        layout.addWidget(save_button)
        
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def save_settings(self):
        if self.is_configured():
            data = {
                'aws_access_key': self.aws_access_key_input.text(),
                'aws_secret_key': self.aws_secret_key_input.text(),
                'bucket_name': self.bucket_name_input.text()
            }
            save_to_file(data, 'aws_s3_settings.json')
            QMessageBox.information(self, 'Başarılı', 'AWS S3 ayarları başarıyla kaydedildi!', QMessageBox.Ok)
            self.close()  # Pencereyi kapat
        else:
            QMessageBox.warning(self, 'Hata', 'Lütfen tüm alanları doldurun!')

    def is_configured(self):
        aws_access_key = self.aws_access_key_input.text()
        aws_secret_key = self.aws_secret_key_input.text()
        bucket_name = self.bucket_name_input.text()
        
        return bool(aws_access_key and aws_secret_key and bucket_name)

    def load_settings(self):
        try:
            data = load_from_file('aws_s3_settings.json')
            self.aws_access_key_input.setText(data.get('aws_access_key', ''))
            self.aws_secret_key_input.setText(data.get('aws_secret_key', ''))
            self.bucket_name_input.setText(data.get('bucket_name', ''))
        except FileNotFoundError:
            pass  # Dosya bulunamazsa bir şey yapma


    def apply_styles(self):
        try:
            with open('styles/style.qss', 'r') as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            print("QSS dosyası bulunamadı.")    
    
