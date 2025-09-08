class AuthModel:
    def __init__(self):
        # Şu anda sabit değerler kullanılıyor. Veritabanı ile değiştirilmesi gerekecek.
        self.username = 'admin'
        self.password = 'admin'

    def check_credentials(self, username, password):
        return username == self.username and password == self.password

