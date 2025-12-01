# main.py
import sys
from PyQt5.QtWidgets import QApplication
# Importa apenas o necessário para iniciar
import data_manager
DataManager = data_manager.DataManager
from pages.login_page import LoginWindow 

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())