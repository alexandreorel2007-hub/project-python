import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QPainter
# Importações dos módulos (agora funcionam graças à correção no main.py)
from data_manager import DataManager
from pages.recover_password_page import JanelaRecuperacao
import os # Necessário para corrigir o path

class LoginWindow(QWidget):
    """
    Janela de Login Principal da Aplicação.
    Permite ao utilizador autenticar-se e navegar para a área de Admin, Gestão de Produtos ou Vendas,
    dependendo da sua 'role'.
    Também fornece acesso à função de recuperação de palavra-passe.
    """
    def __init__(self):
        """Inicializa a Janela de Login e carrega a imagem de fundo."""
        super().__init__()
        self.setWindowTitle("Login"); self.setFixedSize(500, 400)
        
        # CORRIGIDO: Usar caminho relativo para portabilidade (assumindo que 'imagens' está na raiz do projeto)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(base_dir, "..", "imagens", "360_F_344673825_6fU6IORyipkYpfU1mg2vmxtHxDToUO6Q.jpg")
        
        self.img = QPixmap(image_path)
        self.init_ui()

    def paintEvent(self, e):
        """Desenha a imagem de fundo na janela."""
        if not self.img.isNull(): QPainter(self).drawPixmap(self.rect(), self.img)

    def init_ui(self):
        """Configura os elementos da interface de utilizador (inputs e botões)."""
        l = QVBoxLayout()
        l.addStretch()
        self.u = QLineEdit(); self.u.setPlaceholderText("User"); self.u.setStyleSheet("padding:10px;")
        self.p = QLineEdit(); self.p.setPlaceholderText("Pass"); self.p.setEchoMode(QLineEdit.Password); self.p.setStyleSheet("padding:10px;")
        b = QPushButton("Entrar"); b.setStyleSheet("background:#4CAF50; color:white; padding:10px; font-weight:bold;")
        b.clicked.connect(self.check)
        rec = QPushButton("Recuperar Password"); rec.setStyleSheet("border:none; color:white; text-decoration: underline;")
        rec.clicked.connect(self.abrir_recuperacao) 
        
        l.addWidget(self.u); l.addWidget(self.p); l.addWidget(b); l.addWidget(rec, alignment=Qt.AlignRight)
        l.setContentsMargins(50,50,50,50)
        self.setLayout(l)

    def abrir_recuperacao(self):
        """Abre a janela para iniciar o processo de recuperação de palavra-passe."""
        self.janela_recup = JanelaRecuperacao() 
        self.janela_recup.show()

    def check(self):
        """
        Verifica as credenciais de login e redireciona para a janela apropriada.
        """
        # A importação continua dentro do método para evitar ciclos
        from pages.management_page import AdminWindow, ProductsManagementWindow
        from pages.sales_page import SalesWindow

        d = DataManager.load_data()
        user_in = self.u.text().strip()
        pass_in = self.p.text().strip()
        for u in d['users']:
            if u['username'] == user_in and u['password'] == pass_in:
                if u['role'] == 'admin': 
                    self.w = AdminWindow(u)
                elif u['role'] == 'vendor': 
                    self.w = ProductsManagementWindow(user_data=u) 
                elif u['role'] == 'buyer': 
                    self.w = SalesWindow(u)
                else: 
                    QMessageBox.warning(self, "Erro", "Role desconhecida. Contacte o administrador."); return
                
                self.w.show(); self.close(); return
                
        QMessageBox.warning(self, "Erro", "Dados inválidos")