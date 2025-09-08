#dashboard_view.py
import json
from PyQt5.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget, QMessageBox
from views.aws_s3_view import AwsS3View
from views.scp_view import SCPView
from views.polypus_view import PolypusView


class DashboardView(QMainWindow):
    def __init__(self, settings_controller):
        super().__init__()
        self.settings_controller = settings_controller
        self.initUI()
        self.apply_styles()

    def initUI(self):
        self.setWindowTitle('Yönetim Paneli')

        layout = QVBoxLayout()

        aws_button = QPushButton('AWS S3 Ayarları')
        scp_button = QPushButton('SCP Ayarları')
        polypus_button = QPushButton('Polypus Ayarları')

        aws_button.clicked.connect(self.open_aws_s3_settings)
        scp_button.clicked.connect(self.open_scp_settings)
        polypus_button.clicked.connect(self.open_polypus_settings)

        layout.addWidget(aws_button)
        layout.addWidget(scp_button)
        layout.addWidget(polypus_button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def open_aws_s3_settings(self):
        self.aws_s3_view = AwsS3View()
        self.aws_s3_view.show()

    def open_scp_settings(self):
        self.scp_view = SCPView()
        self.scp_view.show()

    def open_polypus_settings(self):
        self.polypus_view = PolypusView()
        self.polypus_view.show()

    def check_settings_valid(self):
        aws_s3_data = self.load_settings('aws_s3_settings.json')
        scp_data = self.load_settings('scp_settings.json')
        polypus_data = self.load_settings('polypus_settings.json')

        aws_s3_valid = True
        if aws_s3_data:
            aws_s3_valid = (aws_s3_data.get('aws_access_key') == 'a' and
                            aws_s3_data.get('aws_secret_key') == 'a' and
                            aws_s3_data.get('bucket_name') == 'a')
        
        scp_valid = True
        if scp_data:
            scp_valid = (scp_data.get('scp_ip') == '192.168.1.137' and
                         scp_data.get('scp_user') == 'pi' and
                         scp_data.get('scp_password') == '1234')
        
        polypus_valid = True
        if polypus_data:
            polypus_valid = (polypus_data.get('polypus_company') == 'c' and
                             polypus_data.get('polypus_user') == 'c' and
                             polypus_data.get('polypus_password') == 'c')

        return aws_s3_valid and scp_valid and polypus_valid

    def load_settings(self, filename):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def apply_styles(self):
        try:
            with open('styles/style.qss', 'r') as file:
                self.setStyleSheet(file.read())
        except FileNotFoundError:
            print("QSS dosyası bulunamadı.")
    