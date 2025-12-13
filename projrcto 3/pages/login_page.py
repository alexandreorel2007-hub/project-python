# pages/login_page.py
import sys
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QPainter
# Importações dos módulos (agora funcionam graças à correção no main.py)
from data_manager import DataManager
# Estas importações foram removidas do topo e colocadas em check() para quebrar o ciclo:
# from pages.management_page import AdminWindow, ProductsManagementWindow
# from pages.sales_page import SalesWindow
from pages.recover_password_page import JanelaRecuperacao

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login"); self.setFixedSize(500, 400)
        # Note: Por questões de portabilidade, o caminho de imagem deve ser absoluto
        self.img = QPixmap(r"C:\Users\alexa\Desktop\Universidade\IPS-Introdução á Programação de Scripts\projrcto 3\imagens\360_F_344673825_6fU6IORyipkYpfU1mg2vmxtHxDToUO6Q.jpg")
        self.init_ui()

    def paintEvent(self, e):
        if not self.img.isNull(): QPainter(self).drawPixmap(self.rect(), self.img)

    def init_ui(self):
        l = QVBoxLayout()
        l.addStretch()
        self.u = QLineEdit(); self.u.setPlaceholderText("User"); self.u.setStyleSheet("padding:10px;")
        self.p = QLineEdit(); self.p.setPlaceholderText("Pass"); self.p.setEchoMode(QLineEdit.Password); self.p.setStyleSheet("padding:10px;")
        b = QPushButton("Entrar"); b.setStyleSheet("background:#4CAF50; color:white; padding:10px; font-weight:bold;")
        b.clicked.connect(self.check)
        rec = QPushButton("Recuperar Password"); rec.setStyleSheet("border:none; color:white; text-decoration: underline;")
        # ABRIR NOVA JANELA DE RECUPERAÇÃO DE CÓDIGO
        rec.clicked.connect(self.abrir_recuperacao) 
        
        l.addWidget(self.u); l.addWidget(self.p); l.addWidget(b); l.addWidget(rec, alignment=Qt.AlignRight)
        l.setContentsMargins(50,50,50,50)
        self.setLayout(l)

    def abrir_recuperacao(self):
        # Abre o primeiro passo da recuperação: pedido de email
        self.janela_recup = JanelaRecuperacao() 
        self.janela_recup.show()

    def check(self):
        # Corrigido o ciclo de importação, as classes são importadas aqui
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