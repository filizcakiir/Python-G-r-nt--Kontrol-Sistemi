# polypus_view.py
from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QWidget, QMessageBox
from utils import save_to_file, load_from_file

class PolypusView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.load_settings()  # Ayarları yükle
        self.apply_styles()

    def initUI(self):
        self.setWindowTitle('Polypus Ayarları')
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        self.polypus_company_input = QLineEdit()
        self.polypus_user_input = QLineEdit()
        self.polypus_password_input = QLineEdit()
        
        form_layout.addRow('Firma Adı:', self.polypus_company_input)
        form_layout.addRow('Kullanıcı Adı:', self.polypus_user_input)
        form_layout.addRow('Şifre:', self.polypus_password_input)
        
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
                'polypus_company': self.polypus_company_input.text(),
                'polypus_user': self.polypus_user_input.text(),
                'polypus_password': self.polypus_password_input.text()
            }
            save_to_file(data, 'polypus_settings.json')
            QMessageBox.information(self, 'Başarılı', 'Polypus ayarları başarıyla kaydedildi!', QMessageBox.Ok)
            self.close()  # Pencereyi kapat
        else:
            QMessageBox.warning(self, 'Hata', 'Lütfen tüm alanları doldurun!')

    def is_configured(self):
        return bool(self.polypus_company_input.text() and 
                    self.polypus_user_input.text() and 
                    self.polypus_password_input.text())

    def load_settings(self):
        try:
            data = load_from_file('polypus_settings.json')
            self.polypus_company_input.setText(data.get('polypus_company', ''))
            self.polypus_user_input.setText(data.get('polypus_user', ''))
            self.polypus_password_input.setText(data.get('polypus_password', ''))
        except FileNotFoundError:
            pass  # Dosya bulunamazsa bir şey yapma

    def apply_styles(self):
        try:
            with open('styles/style.qss', 'r') as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            print("QSS dosyası bulunamadı.")    
