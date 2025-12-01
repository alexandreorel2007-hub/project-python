import sys
import json
import os
from datetime import datetime
import random 
import smtplib # NOVO: Importar biblioteca SMTP
from email.mime.text import MIMEText # NOVO: Importar para criar o corpo do email
from email.mime.multipart import MIMEMultipart # NOVO: Importar para o email completo
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QMessageBox, QComboBox, QFormLayout, 
                             QFileDialog, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QDoubleSpinBox, QFrame, QStackedWidget,
                             QDialog, QScrollArea, QGridLayout, QTextEdit)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QPixmap, QPainter, QIcon

# =============================================================================
# 1. GESTÃO DE DADOS (JSON)
# =============================================================================
DATA_FILE = 'data.json'

class DataManager:
    @staticmethod
    def load_data():
        if not os.path.exists(DATA_FILE):
            default_data = {
                "users": [
                    {"username": "admin", "password": "123", "role": "admin", "name": "Admin", "email": "admin@istec.pt"},
                    {"username": "vendedor", "password": "123", "role": "vendor", "name": "Empresa/Vendedor", "email": "vend@istec.pt"},
                    {"username": "comprador", "password": "123", "role": "buyer", "name": "Comprador", "email": "buyer@istec.pt"}
                ],
                "products": [],
                "invoices": []
            }
            DataManager.save_data(default_data)
            return default_data
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {"users": [], "products": [], "invoices": []}

    @staticmethod
    def save_data(data):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

# =============================================================================
# FUNÇÕES AUXILIARES DE SEGURANÇA
# =============================================================================
def generate_code():
    # Gera um código de recuperação aleatório de 6 dígitos
    return str(random.randint(100000, 999999))

# NOVA FUNÇÃO DE ENVIO DE EMAIL COM SMTP
def enviar_email_recuperacao(email_destino, codigo_recuperacao):
    """Envia o código de recuperação para o email de destino via SMTP."""
    
    # --- Configurações SMTP ---
    # !! SUBSTITUA PELAS SUAS CREDENCIAIS REAIS !!
    smtp_server = "smtp.gmail.com"  # Host do servidor SMTP (Ex: Gmail)
    smtp_port = 587                 # Porta TLS padrão (para Gmail/Outlook)
    sender_email = "seu_email@gmail.com" # Seu email remetente
    # USE UMA SENHA DE APLICAÇÃO PARA MAIOR SEGURANÇA (Ver Google/Microsoft Docs)
    sender_password = "sua_senha_de_aplicacao" 
    
    # --- Criação da Mensagem ---
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = email_destino
    msg['Subject'] = "Codigo de Recuperacao de Palavra-Passe ISTEC POS"

    # Corpo do Email
    body = f"""Olá,
    
    Recebemos um pedido de recuperação de palavra-passe para o email {email_destino}.
    O seu código de recuperação é: {codigo_recuperacao}
    
    Este código é válido por um tempo limitado. 
    Se não solicitou esta recuperação, por favor ignore este email.
    
    Obrigado,
    A Sua Equipa
    """
    
    msg.attach(MIMEText(body, 'plain'))
    
    # --- Envio do Email ---
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls() # Inicia a segurança TLS
        server.login(sender_email, sender_password)
        text = msg.as_string()
        server.sendmail(sender_email, email_destino, text)
        server.quit() 
        return True
    except Exception as e:
        # Imprime o erro no console para debug
        print(f"ERRO SMTP: Falha ao enviar email para {email_destino}: {e}")
        return False

# =============================================================================
# 2. JANELAS AUXILIARES (DIALOGS)
# =============================================================================

class JanelaRecibo(QDialog):
# ... (código JanelaRecibo inalterado) ...
    def __init__(self, fatura_data):
        super().__init__()
        self.setWindowTitle("Fatura Simplificada")
        self.setFixedSize(400, 600)
        self.fatura = fatura_data
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setStyleSheet("background-color: #fcfcfc;")
        self.recibo_area = QTextEdit()
        self.recibo_area.setReadOnly(True)
        self.recibo_area.setFont(QFont("Courier New", 10))
        self.recibo_area.setStyleSheet("border: 1px solid #ddd; background-color: white; padding: 10px;")

        html = f"""
        <div style="text-align: center;">
            <h2>ISTEC POS</h2>
            <p>Rua da Universidade, Lisboa</p>
            <p>NIF: 999999999</p>
            <hr>
            <h3>FATURA SIMPLIFICADA</h3>
            <p><b>Num:</b> FT {self.fatura['id']} &nbsp;&nbsp; <b>Data:</b> {self.fatura['data']}</p>
        </div>
        <hr>
        <table width="100%">
            <tr>
                <th align="left">Artigo</th>
                <th align="center">Qtd</th>
                <th align="right">Total</th>
            </tr>
        """
        for item in self.fatura['itens']:
            total_item = item['preco'] * item['qtd']
            html += f"""
            <tr>
                <td>{item['nome']}</td>
                <td align="center">{item['qtd']}</td>
                <td align="right">{total_item:.2f}€</td>
            </tr>
            """
        html += f"""
        </table>
        <hr>
        <div style="text-align: right;">
            <p>Total Ilíquido: {self.fatura['total_sem_iva']:.2f}€</p>
            <p>IVA (23%): {self.fatura['iva']:.2f}€</p>
            <h2 style="color: black;">TOTAL: {self.fatura['total']:.2f}€</h2>
        </div>
        <hr>
        <div style="text-align: center;">
            <p><b>Funcionário:</b> {self.fatura['vendedor']}</p>
            <p>Obrigado pela sua visita!</p>
            <p>*** Processado por Computador ***</p>
        </div>
        """
        self.recibo_area.setHtml(html)
        layout.addWidget(self.recibo_area)
        btn_fechar = QPushButton("Fechar / Imprimir")
        btn_fechar.setStyleSheet("background-color: #2196F3; color: white; padding: 10px; font-weight: bold;")
        btn_fechar.clicked.connect(self.accept)
        layout.addWidget(btn_fechar)
        self.setLayout(layout)

class JanelaNovoProduto(QDialog):
# ... (código JanelaNovoProduto inalterado) ...
    def __init__(self, parent=None, product_index=None):
        super().__init__(parent)
        self.product_index = product_index
        titulo = "Editar Produto" if product_index is not None else "Criar Novo Produto"
        self.setWindowTitle(titulo)
        self.setFixedSize(450, 600)
        self.image_path = None
        self.init_ui()
        if product_index is not None: self.load_existing_data()

    def init_ui(self):
        layout = QVBoxLayout()
        self.lbl_foto = QLabel("Sem Imagem")
        self.lbl_foto.setFixedSize(150, 150)
        self.lbl_foto.setStyleSheet("border: 1px dashed #ccc; background: #f9f9f9;")
        self.lbl_foto.setAlignment(Qt.AlignCenter)
        btn_foto = QPushButton("Carregar Imagem"); btn_foto.clicked.connect(self.escolher_foto)
        center_img = QVBoxLayout(); center_img.addWidget(self.lbl_foto, alignment=Qt.AlignCenter); center_img.addWidget(btn_foto, alignment=Qt.AlignCenter)
        layout.addLayout(center_img)

        form = QFormLayout()
        self.input_cod = QLineEdit()
        self.input_nome = QLineEdit()
        self.input_preco = QDoubleSpinBox(); self.input_preco.setMaximum(9999); self.input_preco.setPrefix("€ ")
        self.combo_tipo = QComboBox(); self.combo_tipo.addItems(["Bebidas", "Comida", "Outros"])
        form.addRow("Código:", self.input_cod); form.addRow("Nome:", self.input_nome)
        form.addRow("Preço:", self.input_preco); form.addRow("Tipo:", self.combo_tipo)
        layout.addLayout(form)

        btn_save = QPushButton("Guardar")
        btn_save.setStyleSheet("background: #4CAF50; color: white; padding: 10px; font-weight: bold;")
        btn_save.clicked.connect(self.guardar)
        layout.addWidget(btn_save)
        self.setLayout(layout)

    def load_existing_data(self):
        data = DataManager.load_data()
        try:
            prod = data['products'][self.product_index]
            self.input_cod.setText(prod.get('codigo', ''))
            self.input_nome.setText(prod.get('nome', ''))
            self.input_preco.setValue(prod.get('preco', 0.0))
            self.combo_tipo.setCurrentText(prod.get('categoria', 'Outros'))
            img = prod.get('imagem', 'N/A')
            if img != "N/A" and os.path.exists(img):
                self.image_path = img
                self.lbl_foto.setPixmap(QPixmap(img).scaled(150, 150, Qt.KeepAspectRatio))
        except IndexError: pass

    def escolher_foto(self):
        f, _ = QFileDialog.getOpenFileName(self, 'Img', '.', "Images (*.jpg *.png)")
        if f:
            self.image_path = f
            self.lbl_foto.setPixmap(QPixmap(f).scaled(150, 150, Qt.KeepAspectRatio))

    def guardar(self):
        if not self.input_nome.text(): QMessageBox.warning(self, "Erro", "Nome obrigatório"); return
        data = DataManager.load_data()
        novo = {
            "codigo": self.input_cod.text(), "nome": self.input_nome.text(),
            "preco": self.input_preco.value(), "categoria": self.combo_tipo.currentText(),
            "imagem": self.image_path if self.image_path else "N/A"
        }
        if self.product_index is not None: data['products'][self.product_index] = novo
        else: data['products'].append(novo)
        DataManager.save_data(data); self.accept()

class JanelaRegisto(QWidget):
# ... (código JanelaRegisto inalterado) ...
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Novo Utilizador")
        self.setGeometry(200, 200, 450, 650)
        self.image_path = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        lbl_titulo = QLabel("Criar Novo Utilizador")
        lbl_titulo.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        lbl_titulo.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_titulo)

        self.lbl_foto = QLabel("Sem Foto")
        self.lbl_foto.setFixedSize(120, 120)
        self.lbl_foto.setStyleSheet("border: 1px dashed gray; background-color: #f0f0f0; border-radius: 60px;")
        self.lbl_foto.setAlignment(Qt.AlignCenter)
        btn_foto = QPushButton("Carregar Foto")
        btn_foto.clicked.connect(self.escolher_foto)
        foto_layout = QVBoxLayout()
        foto_layout.addWidget(self.lbl_foto, alignment=Qt.AlignCenter)
        foto_layout.addWidget(btn_foto, alignment=Qt.AlignCenter)
        layout.addLayout(foto_layout)

        form_layout = QFormLayout()
        self.input_user = QLineEdit(); self.input_user.setPlaceholderText("Ex: joao.silva")
        form_layout.addRow("Username:", self.input_user)
        self.input_email = QLineEdit(); self.input_email.setPlaceholderText("Ex: joao@empresa.com")
        form_layout.addRow("Email:", self.input_email)
        self.input_pass = QLineEdit(); self.input_pass.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.input_pass)
        self.input_confirm_pass = QLineEdit(); self.input_confirm_pass.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Confirmar Password:", self.input_confirm_pass)
        self.input_nome = QLineEdit(); self.input_nome.setPlaceholderText("Nome Completo / Empresa")
        form_layout.addRow("Nome:", self.input_nome)
        
        self.combo_role = QComboBox()
        self.combo_role.addItem("Empresa / Vendedor", "vendor")
        self.combo_role.addItem("Comprador", "buyer")
        form_layout.addRow("Função:", self.combo_role)
        
        layout.addLayout(form_layout)

        btn_registar = QPushButton("Registar Utilizador")
        btn_registar.setStyleSheet("background-color: #2196F3; color: white; padding: 12px; font-weight: bold; border-radius: 5px; margin-top: 20px;")
        btn_registar.clicked.connect(self.save)
        layout.addWidget(btn_registar)
        self.setLayout(layout)

    def escolher_foto(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Escolher Foto', '.', "Imagens (*.jpg *.png *.jpeg)")
        if fname:
            self.image_path = fname
            pixmap = QPixmap(fname)
            self.lbl_foto.setPixmap(pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.lbl_foto.setText("")

    def save(self):
        username = self.input_user.text().strip()
        email = self.input_email.text().strip()
        pwd = self.input_pass.text()
        pwd_conf = self.input_confirm_pass.text()
        nome = self.input_nome.text().strip()
        role = self.combo_role.currentData()

        if not username or not email or not pwd:
            QMessageBox.warning(self, "Erro", "Preencha Username, Email e Password.")
            return
        if pwd != pwd_conf:
            QMessageBox.warning(self, "Erro", "As passwords não coincidem!")
            return

        data = DataManager.load_data()
        for u in data['users']:
            if u['username'] == username:
                QMessageBox.warning(self, "Erro", "Username já existe.")
                return

        new_user = {
            "username": username,
            "password": pwd,
            "email": email,
            "name": nome if nome else username,
            "role": role, 
            "foto": self.image_path if self.image_path else "N/A"
        }
        data['users'].append(new_user)
        DataManager.save_data(data)
        QMessageBox.information(self, "Sucesso", f"Utilizador ({role}) criado com sucesso!")
        self.close()

# NOVA CLASSE PARA O PASSO 2 DA RECUPERAÇÃO: INTRODUZIR CÓDIGO E NOVA PASSWORD
class JanelaResetPassword(QDialog):
    def __init__(self, user_data):
        super().__init__()
        self.setWindowTitle("Nova Palavra-passe")
        # É importante manter uma cópia atualizada do user
        # (Mas neste caso, a lógica de validação já está feita no JanelaRecuperacao)
        self.user_data_temp = user_data 
        self.setFixedSize(350, 250)
        self.init_ui()

    def init_ui(self):
        l = QVBoxLayout()
        l.addWidget(QLabel(f"Código enviado para: {self.user_data_temp['email']}", styleSheet="font-weight: bold;"))

        self.input_code = QLineEdit()
        self.input_code.setPlaceholderText("Código de 6 dígitos")
        
        self.input_new_pass = QLineEdit()
        self.input_new_pass.setPlaceholderText("Nova Palavra-passe")
        self.input_new_pass.setEchoMode(QLineEdit.Password)

        btn = QPushButton("Alterar Palavra-passe")
        btn.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        btn.clicked.connect(self.reset_password)

        l.addWidget(self.input_code)
        l.addWidget(self.input_new_pass)
        l.addWidget(btn)
        self.setLayout(l)

    def reset_password(self):
        code_in = self.input_code.text().strip()
        new_pass = self.input_new_pass.text().strip()
        
        if not new_pass:
            QMessageBox.warning(self, "Erro", "A nova palavra-passe é obrigatória.")
            return

        # 1. Verificar o código (A partir dos dados guardados na JanelaRecuperacao/JSON)
        data = DataManager.load_data()
        current_user = next((u for u in data['users'] if u['username'] == self.user_data_temp['username']), None)
        
        if not current_user:
             QMessageBox.critical(self, "Erro Fatal", "Utilizador não encontrado na base de dados.")
             return

        expected_code = current_user.get('recovery_code')
        
        if code_in == expected_code:
            # 2. Alterar a palavra-passe e limpar o código temporário
            # A alteração é feita diretamente na estrutura 'data'
            for u in data['users']:
                if u['username'] == self.user_data_temp['username']:
                    u['password'] = new_pass
                    if 'recovery_code' in u:
                        del u['recovery_code'] # Limpar código temporário
                    break
            
            DataManager.save_data(data)
            QMessageBox.information(self, "Sucesso", "Palavra-passe alterada! Pode fazer login.")
            self.accept() # Fecha o diálogo
        else:
            QMessageBox.warning(self, "Erro", "Código de recuperação inválido ou expirado.")

# CLASSE DE INÍCIO DA RECUPERAÇÃO (PEDIDO DE EMAIL)
class JanelaRecuperacao(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Recuperação de Acesso")
        self.setFixedSize(350, 200)
        self.init_ui()

    def init_ui(self):
        l = QVBoxLayout()
        l.addWidget(QLabel("Passo 1: Introduza o seu Email de Registo", styleSheet="font-weight: bold;"))
        
        self.email = QLineEdit()
        self.email.setPlaceholderText("Email de Registo")
        self.email.setStyleSheet("padding: 5px;")
        
        btn = QPushButton("Enviar Código de Recuperação")
        btn.setStyleSheet("background-color: #FF9800; color: white; padding: 10px;")
        btn.clicked.connect(self.send_code)
        
        l.addWidget(self.email)
        l.addWidget(btn)
        self.setLayout(l)

    def send_code(self):
        email_in = self.email.text().strip()
        data = DataManager.load_data()
        
        found_user = None
        for u in data['users']:
            if u.get('email') == email_in:
                found_user = u
                break
        
        if found_user:
            recovery_code = generate_code()
            
            # Tentar enviar o email
            if enviar_email_recuperacao(email_in, recovery_code):
                # Se o email for enviado, salvar o código temporário no JSON
                for u in data['users']:
                    if u['username'] == found_user['username']:
                        u['recovery_code'] = recovery_code
                        break
                DataManager.save_data(data)
                
                QMessageBox.information(self, "Código Enviado", 
                                        f"O código de recuperação foi enviado para o email: **{email_in}**.\n\n"
                                        f"Clique OK para introduzir o código na próxima janela.")
                
                # Abrir a janela para introduzir o código e a nova palavra-passe
                # Passamos uma cópia dos dados do user que acabamos de encontrar/atualizar
                self.reset_win = JanelaResetPassword(found_user)
                self.reset_win.exec_()
                self.close() # Fechar a janela de email após o processo
            else:
                QMessageBox.critical(self, "Erro de Envio", 
                                     "Não foi possível enviar o email de recuperação. Verifique as suas configurações SMTP (servidor, porta, email, password) ou a sua conexão com a internet.")
        else:
            QMessageBox.warning(self, "Erro", "Email não encontrado na nossa base de dados.")

class ProductsManagementWindow(QMainWindow):
# ... (código ProductsManagementWindow inalterado) ...
    def __init__(self, parent=None, user_data=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setWindowTitle(f"Gestão de Produtos - {user_data.get('name')}")
        self.setGeometry(100, 100, 900, 600)
        self.init_ui()
        self.load_prods()

    def init_ui(self):
        p = QWidget(); l = QVBoxLayout(p); self.setCentralWidget(p)
        h = QHBoxLayout()
        
        h.addWidget(QLabel("Gestão de Produtos", styleSheet="font-size:24px; font-weight:bold;"))
        h.addStretch()
        
        btn = QPushButton("+ Novo Produto")
        btn.setFixedSize(150, 40)
        btn.setStyleSheet("background:#2196F3; color:white; font-weight: bold; border-radius: 5px;")
        btn.clicked.connect(self.add_prod)
        h.addWidget(btn)

        if self.user_data.get('role') == 'vendor':
            btn_back = QPushButton("⬅ Logout")
            btn_back.setStyleSheet("background-color: #607D8B; color: white; font-weight: bold; padding: 8px; border-radius: 5px;")
            btn_back.clicked.connect(self.back_to_login)
            h.addWidget(btn_back)

        l.addLayout(h)
        
        self.tab_prod = QTableWidget()
        self.tab_prod.setColumnCount(5)
        self.tab_prod.setHorizontalHeaderLabels(["Img", "Cod", "Nome", "Preço", "Ação"])
        self.tab_prod.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tab_prod.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed); self.tab_prod.setColumnWidth(0, 80)
        self.tab_prod.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed); self.tab_prod.setColumnWidth(4, 100)
        l.addWidget(self.tab_prod)

    def add_prod(self):
        if JanelaNovoProduto(self).exec_(): 
            self.load_prods()

    def edit_prod(self, idx):
        if JanelaNovoProduto(self, idx).exec_(): 
            self.load_prods()

    def load_prods(self):
        d = DataManager.load_data(); prods = d['products']
        self.tab_prod.setRowCount(len(prods))
        for r, p in enumerate(prods):
            self.tab_prod.setRowHeight(r, 70)
            
            lbl = QLabel(); lbl.setAlignment(Qt.AlignCenter)
            if p.get('imagem') != "N/A" and os.path.exists(p['imagem']):
                lbl.setPixmap(QPixmap(p['imagem']).scaled(60, 60, Qt.KeepAspectRatio))
            else: lbl.setText("Sem Foto")
            self.tab_prod.setCellWidget(r, 0, lbl)
            
            self.tab_prod.setItem(r, 1, QTableWidgetItem(p.get('codigo', '')))
            self.tab_prod.setItem(r, 2, QTableWidgetItem(p.get('nome', '')))
            self.tab_prod.setItem(r, 3, QTableWidgetItem(f"{p.get('preco', 0.0):.2f} €"))
            
            btn = QPushButton("Editar")
            btn.setStyleSheet("background:#FFC107; padding: 5px;")
            btn.clicked.connect(lambda ch, i=r: self.edit_prod(i))
            
            w = QWidget(); wl = QHBoxLayout(w)
            wl.addWidget(btn); wl.setAlignment(Qt.AlignCenter); wl.setContentsMargins(0,0,0,0)
            self.tab_prod.setCellWidget(r, 4, w)

    def back_to_login(self):
        self.login_win = LoginWindow()
        self.login_win.show()
        self.close()

# =============================================================================
# 3. SALES WINDOW (POS)
# =============================================================================
class SalesWindow(QMainWindow):
# ... (código SalesWindow inalterado) ...
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.carrinho = []
        self.setWindowTitle(f"POS - {user_data['name']} (Comprador)")
        self.setGeometry(50, 50, 1200, 700)
        self.setStyleSheet("background-color: #f4f7fa;")
        self.init_ui()

    def init_ui(self):
        widget = QWidget(); self.setCentralWidget(widget); main = QHBoxLayout(widget)
        
        left = QWidget(); left_l = QVBoxLayout(left)
        
        header = QHBoxLayout()
        header.addWidget(QLabel("Catálogo de Produtos", styleSheet="font-size: 18px; font-weight: bold;"))
        header.addStretch()
        
        btn_back = QPushButton("⬅ Logout")
        btn_back.setStyleSheet("background-color: #F44336; color: white; font-weight: bold; padding: 8px; border-radius: 5px;")
        btn_back.clicked.connect(self.back_to_login)
        header.addWidget(btn_back)
            
        left_l.addLayout(header)
        
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setStyleSheet("border:none;")
        self.grid_container = QWidget(); self.grid = QGridLayout(self.grid_container); self.grid.setAlignment(Qt.AlignTop|Qt.AlignLeft)
        scroll.setWidget(self.grid_container)
        left_l.addWidget(scroll)
        
        right = QFrame(); right.setFixedWidth(400); right.setStyleSheet("background: white;")
        right_l = QVBoxLayout(right)
        right_l.addWidget(QLabel("Fatura Atual", styleSheet="font-size: 16px; font-weight: bold;"))
        
        self.table = QTableWidget(); self.table.setColumnCount(3); self.table.setHorizontalHeaderLabels(["Prod", "Qtd", "Preço"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed); self.table.setColumnWidth(1, 50)
        right_l.addWidget(self.table)
        
        self.lbl_total = QLabel("Total: 0.00 €", styleSheet="font-size: 22px; font-weight: bold; color: #2c3e50;")
        right_l.addWidget(self.lbl_total, alignment=Qt.AlignRight)
        
        btn_limpar = QPushButton("Limpar Carrinho"); btn_limpar.clicked.connect(self.limpar_carrinho)
        right_l.addWidget(btn_limpar)
        
        btn_checkout = QPushButton("CONFIRMAR FATURA"); 
        btn_checkout.setStyleSheet("background-color: #4CAF50; color: white; padding: 15px; font-weight: bold; margin-top: 10px;")
        btn_checkout.clicked.connect(self.gerar_fatura)
        right_l.addWidget(btn_checkout)

        main.addWidget(left, 2); main.addWidget(right, 1)
        self.carregar_produtos()

    def carregar_produtos(self):
        for i in reversed(range(self.grid.count())): 
            widget_item = self.grid.itemAt(i)
            if widget_item is not None and widget_item.widget() is not None:
                widget_item.widget().setParent(None)
                
        data = DataManager.load_data()
        row, col = 0, 0
        for p in data['products']:
            card = QFrame(); card.setFixedSize(160, 190); card.setStyleSheet("background:white; border-radius:8px; border:1px solid #ddd;")
            cl = QVBoxLayout(card)
            
            lbl_img = QLabel("IMG"); lbl_img.setAlignment(Qt.AlignCenter); lbl_img.setStyleSheet("background:#eee;")
            if p.get('imagem') != "N/A" and os.path.exists(p['imagem']):
                lbl_img.setPixmap(QPixmap(p['imagem']).scaled(140, 80, Qt.KeepAspectRatio))
            
            cl.addWidget(lbl_img)
            cl.addWidget(QLabel(p['nome'], styleSheet="font-weight:bold;"))
            cl.addWidget(QLabel(f"{p['preco']} €", styleSheet="color:green;"))
            
            btn = QPushButton("Adicionar"); btn.setStyleSheet("background:#2196F3; color:white;")
            btn.clicked.connect(lambda ch, prod=p: self.add_cart(prod))
            cl.addWidget(btn)
            
            self.grid.addWidget(card, row, col)
            col += 1; 
            if col > 3: col=0; row+=1
        
        self.grid_container.update()

    def add_cart(self, produto):
        for item in self.carrinho:
            if item['codigo'] == produto['codigo']:
                item['qtd'] += 1
                self.refresh_cart()
                return
        self.carrinho.append({"codigo": produto['codigo'], "nome": produto['nome'], "preco": float(produto['preco']), "qtd": 1})
        self.refresh_cart()

    def refresh_cart(self):
        self.table.setRowCount(len(self.carrinho))
        total = 0.0
        for r, item in enumerate(self.carrinho):
            subtotal = item['preco'] * item['qtd']
            total += subtotal
            self.table.setItem(r, 0, QTableWidgetItem(item['nome']))
            self.table.setItem(r, 1, QTableWidgetItem(str(item['qtd'])))
            self.table.setItem(r, 2, QTableWidgetItem(f"{subtotal:.2f}€"))
        self.lbl_total.setText(f"Total: {total:.2f} €")

    def limpar_carrinho(self):
        self.carrinho = []; self.refresh_cart()

    def gerar_fatura(self):
        if not self.carrinho: QMessageBox.warning(self, "Erro", "Carrinho vazio."); return
        
        data = DataManager.load_data()
        total_com_iva = sum(i['preco'] * i['qtd'] for i in self.carrinho)
        total_sem_iva = total_com_iva / 1.23
        valor_iva = total_com_iva - total_sem_iva

        inv = {
            "id": len(data['invoices']) + 1,
            "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "vendedor": self.user_data['username'],
            "itens": self.carrinho,
            "total": total_com_iva,
            "total_sem_iva": total_sem_iva,
            "iva": valor_iva
        }
        data['invoices'].append(inv)
        DataManager.save_data(data)
        
        recibo = JanelaRecibo(inv)
        recibo.exec_()
        
        self.limpar_carrinho()
        self.carregar_produtos() 

    def back_to_login(self):
        self.login_win = LoginWindow()
        self.login_win.show()
        self.close()

# =============================================================================
# 4. ADMIN WINDOW (DASHBOARD)
# =============================================================================
class AdminWindow(QMainWindow):
# ... (código AdminWindow inalterado) ...
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setWindowTitle("Painel Admin")
        self.setGeometry(50, 50, 1200, 800)
        self.init_ui()

    def init_ui(self):
        widget = QWidget(); self.setCentralWidget(widget); main = QHBoxLayout(widget)
        main.setContentsMargins(0,0,0,0); main.setSpacing(0)

        sidebar = QFrame(); sidebar.setFixedWidth(250); sidebar.setStyleSheet("background:#2c3e50; color:white;")
        sl = QVBoxLayout(sidebar)
        sl.addWidget(QLabel("ISTEC Pos", styleSheet="font-size:20px; font-weight:bold; padding:20px;"))
        
        b1 = QPushButton("Dashboard"); b1.clicked.connect(lambda: self.pages.setCurrentIndex(0))
        b2 = QPushButton("Produtos (Gerir)"); b2.clicked.connect(lambda: self.pages.setCurrentIndex(1))
        b3 = QPushButton("Utilizadores"); b3.clicked.connect(lambda: self.pages.setCurrentIndex(2))
        b4 = QPushButton("Fazer Venda (Buyer)"); b4.clicked.connect(self.go_pos)
        
        for b in [b1, b2, b3, b4]: 
            b.setStyleSheet("text-align:left; padding:15px; border:none; color:#b0bec5;")
            sl.addWidget(b)
        sl.addStretch()
        
        content = QWidget(); cl = QVBoxLayout(content)
        self.pages = QStackedWidget()
        self.pages.addWidget(self.page_dashboard())
        self.pages.addWidget(self.page_products()) 
        self.pages.addWidget(self.page_users())
        
        cl.addWidget(self.pages)
        main.addWidget(sidebar); main.addWidget(content)

    def page_dashboard(self):
        p = QWidget(); l = QVBoxLayout(p)
        l.addWidget(QLabel("Visão Geral", styleSheet="font-size:24px; font-weight:bold; margin-bottom: 15px;"))
        
        data = DataManager.load_data()
        total_sales = len(data.get('invoices', []))
        revenue = sum(i['total'] for i in data.get('invoices', []))
        
        hl = QHBoxLayout()
        c1 = QFrame(); c1.setStyleSheet("background:#FF9800; color:white; border-radius:10px;")
        c1.setFixedHeight(120); cl1 = QVBoxLayout(c1)
        cl1.addWidget(QLabel("Total Vendas")); cl1.addWidget(QLabel(str(total_sales), styleSheet="font-size:24px; font-weight:bold;"))
        
        c2 = QFrame(); c2.setStyleSheet("background:#4CAF50; color:white; border-radius:10px;")
        c2.setFixedHeight(120); cl2 = QVBoxLayout(c2)
        cl2.addWidget(QLabel("Receita Total")); cl2.addWidget(QLabel(f"{revenue:.2f} €", styleSheet="font-size:24px; font-weight:bold;"))
        
        hl.addWidget(c1); hl.addWidget(c2); l.addLayout(hl)

        l.addWidget(QLabel("Histórico de Vendas Recentes", styleSheet="font-size:18px; font-weight:bold; margin-top: 20px;"))
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["ID", "Data", "Vendedor/Comprador", "Produtos (Resumo)", "Total"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed); table.setColumnWidth(0, 50)
        table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed); table.setColumnWidth(4, 100)
        
        invoices = data.get('invoices', [])
        recent_invoices = invoices[-15:][::-1] 
        
        table.setRowCount(len(recent_invoices))
        
        for r, inv in enumerate(recent_invoices):
            table.setItem(r, 0, QTableWidgetItem(str(inv['id'])))
            table.setItem(r, 1, QTableWidgetItem(inv['data']))
            table.setItem(r, 2, QTableWidgetItem(inv['vendedor']))
            
            desc = ", ".join([f"{i['qtd']}x {i['nome']}" for i in inv['itens']])
            table.setItem(r, 3, QTableWidgetItem(desc))
            
            table.setItem(r, 4, QTableWidgetItem(f"{inv['total']:.2f} €"))

        l.addWidget(table)
        return p

    def page_products(self):
        p = QWidget(); l = QVBoxLayout(p)
        l.addWidget(QLabel("Gerir Produtos", styleSheet="font-size:24px; font-weight:bold; margin-bottom: 15px;"))
        
        btn_open_manage = QPushButton("Abrir Gestão de Produtos")
        btn_open_manage.setStyleSheet("background-color: #00BCD4; color: white; padding: 15px; font-weight: bold; border-radius: 5px; margin-top: 50px;")
        btn_open_manage.clicked.connect(self.open_products_management)
        
        l.addWidget(btn_open_manage)
        l.addStretch()
        return p

    def open_products_management(self):
        self.products_win = ProductsManagementWindow(self, self.user_data)
        self.products_win.show()

    def page_users(self):
        p = QWidget(); l = QVBoxLayout(p)
        h = QHBoxLayout(); h.addWidget(QLabel("Utilizadores", styleSheet="font-size:18px; font-weight:bold;")); h.addStretch()
        btn = QPushButton("Novo Utilizador"); btn.clicked.connect(self.abrir_registo); h.addWidget(btn)
        l.addLayout(h)
        self.tab_user = QTableWidget(); self.tab_user.setColumnCount(3)
        self.tab_user.setHorizontalHeaderLabels(["User", "Role", "Ação"])
        self.tab_user.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        l.addWidget(self.tab_user)
        self.load_users()
        return p

    def abrir_registo(self):
        self.janela_reg = JanelaRegisto()
        self.janela_reg.show()

    def load_users(self):
        d = DataManager.load_data(); users = d['users']
        self.tab_user.setRowCount(len(users))
        for r, u in enumerate(users):
            self.tab_user.setItem(r, 0, QTableWidgetItem(u['username']))
            self.tab_user.setItem(r, 1, QTableWidgetItem(u['role']))
            btn = QPushButton("Remover"); btn.setStyleSheet("background:#F44336; color:white;")
            btn.clicked.connect(lambda ch, i=r: self.del_user(i))
            w = QWidget(); wl = QHBoxLayout(w); wl.addWidget(btn); wl.setAlignment(Qt.AlignCenter); wl.setContentsMargins(0,0,0,0)
            self.tab_user.setCellWidget(r, 2, w)

    def del_user(self, idx):
        d = DataManager.load_data()
        user_role = d['users'][idx]['role']
        if user_role in ['admin']: 
            QMessageBox.warning(self, "Erro", f"Não pode apagar utilizadores com a role '{user_role}'."); return
        
        if QMessageBox.question(self, "Confirmar", "Apagar user?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            del d['users'][idx]; DataManager.save_data(d); self.load_users()

    def go_pos(self):
        self.w = SalesWindow(self.user_data); self.w.show(); self.close()

# =============================================================================
# 5. LOGIN
# =============================================================================
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login"); self.setFixedSize(500, 400)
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

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = LoginWindow()
    w.show()
    sys.exit(app.exec_())