from views.aws_s3_view import AwsS3View
from views.scp_view import SCPView
from views.polypus_view import PolypusView

class SettingsController:
    def __init__(self, aws_s3_view, scp_view, polypus_view):
        self.aws_s3_view = aws_s3_view
        self.scp_view = scp_view
        self.polypus_view = polypus_view

    def check_settings_valid(self):
        """ Ayarların doğruluğunu kontrol et """
        aws_s3_data = self.aws_s3_view.get_settings()
        scp_data = self.scp_view.get_settings()
        polypus_data = self.polypus_view.get_settings()
        
        # Ayarları kontrol et
        aws_s3_valid = (aws_s3_data['aws_ip'] == 'a' and
                        aws_s3_data['aws_user'] == 'a' and
                        aws_s3_data['aws_password'] == 'a')
        
        scp_valid = (scp_data['scp_ip'] == 'b' and
                     scp_data['scp_user'] == 'b' and
                     scp_data['scp_password'] == 'b')
        
        polypus_valid = (polypus_data['polypus_company'] == 'c' and
                         polypus_data['polypus_user'] == 'c' and
                         polypus_data['polypus_password'] == 'c')
        
        return aws_s3_valid and scp_valid and polypus_valid
