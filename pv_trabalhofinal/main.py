import sys
import os

# Assume que o sys.path.append não é mais necessário se a execução for feita 
# a partir do diretório-pai e 'pv_trabalhofinal' for um pacote válido.
    
from PyQt5.QtWidgets import QApplication
# Importa apenas a classe inicial de login
from pages.login_page import LoginWindow

if __name__ == "__main__":
    """Ponto de entrada principal da aplicação."""
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())