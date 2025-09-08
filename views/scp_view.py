# scp_view.py
from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QWidget, QMessageBox
from utils import save_to_file, load_from_file

class SCPView(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.load_settings()  # Ayarları yükle
        self.apply_styles()

    def initUI(self):
        self.setWindowTitle('SCP Ayarları')
        
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        self.scp_ip_input = QLineEdit()
        self.scp_user_input = QLineEdit()
        self.scp_password_input = QLineEdit()
        
        form_layout.addRow('IP:', self.scp_ip_input)
        form_layout.addRow('Kullanıcı Adı:', self.scp_user_input)
        form_layout.addRow('Şifre:', self.scp_password_input)
        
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
                'scp_ip': self.scp_ip_input.text(),
                'scp_user': self.scp_user_input.text(),
                'scp_password': self.scp_password_input.text()
            }
            save_to_file(data, 'scp_settings.json')
            QMessageBox.information(self, 'Başarılı', 'SCP ayarları başarıyla kaydedildi!', QMessageBox.Ok)
            self.close()  # Pencereyi kapat
        else:
            QMessageBox.warning(self, 'Hata', 'Lütfen tüm alanları doldurun!')

    def is_configured(self):
        return bool(self.scp_ip_input.text() and 
                    self.scp_user_input.text() and 
                    self.scp_password_input.text())

    def load_settings(self):
        try:
            data = load_from_file('scp_settings.json')
            self.scp_ip_input.setText(data.get('scp_ip', ''))
            self.scp_user_input.setText(data.get('scp_user', ''))
            self.scp_password_input.setText(data.get('scp_password', ''))
        except FileNotFoundError:
            pass  # Dosya bulunamazsa bir şey yapma


    def apply_styles(self):
        try:
            with open('styles/style.qss', 'r') as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            print("QSS dosyası bulunamadı.")    
    

