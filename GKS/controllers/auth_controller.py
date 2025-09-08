import os
from models.auth_model import AuthModel
from views.login_view import LoginView
from views.dashboard_view import DashboardView
from controllers.settings_controller import SettingsController
from views.aws_s3_view import AwsS3View
from views.scp_view import SCPView
from views.polypus_view import PolypusView
from camera_panel import CameraPanel

class AuthController:
    def __init__(self):
        self.model = AuthModel()
        self.login_view = LoginView(self)
        self.camera_panel = None

    def run(self):
        self.login_view.show()

    def login(self, username, password):
        if self.model.check_credentials(username, password):
            # self.reset_settings()  # Giriş başarılı olduğunda ayarları sıfırla
            self.open_camera_panel()
        else:
            self.login_view.show_error_message("Kullanıcı adı veya şifre hatalı!")

    def open_camera_panel(self):
        self.camera_panel = CameraPanel()
        self.login_view.close()  # LoginView'i kapat
        self.camera_panel.show()

    def reset_settings(self):
        """Ayarları sıfırla"""
        settings_files = [
            'aws_s3_settings.json',
            'scp_settings.json',
            'polypus_settings.json'
        ]
        
        for filename in settings_files:
            if os.path.exists(filename):
                os.remove(filename)  # Dosyayı sil
        
        print("Ayarlar sıfırlandı.")
