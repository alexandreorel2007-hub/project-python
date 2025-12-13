import sys
import os

# Adiciona o diretório raiz do projeto (projrcto 3) ao sys.path.
# Isto é crucial para que módulos internos consigam encontrar data_manager
sys.path.append(os.path.dirname(os.path.abspath(__file__))) 
    
from PyQt5.QtWidgets import QApplication
# Importa apenas a classe inicial de login
from pages.login_page import LoginWindow

if __name__ == "__main__":
    """Ponto de entrada principal da aplicação."""
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())