import sys
import os
from PyQt5.QtWidgets import QApplication
from controllers.auth_controller import AuthController

# Uygulamanın çalışma dizinini projenin kök dizinine ayarlayın
os.chdir('C:/Users/cakir/Desktop/GKS')

# Mutlak yol kullanarak .qss dosyasını yükleme
style_file = 'C:/Users/cakir/Desktop/GKS/styles/style.qss'

def load_stylesheet(filename):
    """ QSS dosyasını yükler ve string olarak döndürür """
    from PyQt5.QtCore import QFile, QTextStream
    file = QFile(filename)
    file.open(QFile.ReadOnly | QFile.Text)
    stream = QTextStream(file)
    return stream.readAll()

def main():
    app = QApplication(sys.argv)
    
    # QSS dosyasını yükle ve uygula
    stylesheet = load_stylesheet('styles/style.qss')
    app.setStyleSheet(stylesheet)
    
    # AuthController'ı oluştur ve çalıştır
    controller = AuthController()
    controller.run()

    sys.exit(app.exec_())

if __name__ == '__main__':
    main()

