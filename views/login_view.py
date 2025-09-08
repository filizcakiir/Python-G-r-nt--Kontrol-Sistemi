from PyQt5.QtWidgets import QMainWindow, QPushButton, QLineEdit, QVBoxLayout, QWidget, QMessageBox
from PyQt5.QtCore import Qt

class LoginView(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.initUI()

    def initUI(self):
        self.setWindowTitle('Giriş Yap')

        # Layout oluşturma
        layout = QVBoxLayout()

        # Kullanıcı adı ve şifre için giriş alanları
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('Kullanıcı Adı')
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('Şifre')
        self.password_input.setEchoMode(QLineEdit.Password)

        # Giriş butonu
        self.login_button = QPushButton('Giriş Yap')
        self.login_button.clicked.connect(self.handle_login)

        # Layout'a widget'ları ekleme
        layout.addWidget(self.username_input)
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_button)

        # Pencere düzeni
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Enter tuşuna basıldığında giriş işlevini çağır
        self.password_input.returnPressed.connect(self.handle_login)

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        self.controller.login(username, password)

    def show_error_message(self, message):
        QMessageBox.warning(self, 'Hata', message, QMessageBox.Ok)

