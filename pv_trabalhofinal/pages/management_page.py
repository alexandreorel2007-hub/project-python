import os
from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QComboBox, QFileDialog, QMessageBox, QStackedWidget, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont
from data_manager import DataManager # Importação direta
# Importações de classes que criam ciclos (LoginWindow e SalesWindow) foram removidas daqui
# e movidas para os respetivos métodos (back_to_login e go_pos).
from pages.register_page import JanelaRegisto
# from pages.sales_page import SalesWindow # REMOVIDO DAQUI

# Janela Auxiliar: Novo/Editar Produto
class JanelaNovoProduto(QDialog):
    """Diálogo para criar ou editar um produto."""
    def __init__(self, parent=None, product_index=None):
        """
        Inicializa o diálogo.
        
        Args:
            parent (QWidget, optional): Widget pai. Defaults to None.
            product_index (int, optional): Índice do produto a editar. None para novo produto. Defaults to None.
        """
        super().__init__(parent)
        self.product_index = product_index
        titulo = "Editar Produto" if product_index is not None else "Criar Novo Produto"
        self.setWindowTitle(titulo)
        self.setFixedSize(450, 600)
        self.image_path = None
        self.init_ui()
        if product_index is not None: self.load_existing_data()

    def init_ui(self):
        """Configura a interface de utilizador do diálogo de produto."""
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
        """Carrega os dados de um produto existente para edição."""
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
        """Abre um diálogo para o utilizador selecionar a imagem do produto."""
        f, _ = QFileDialog.getOpenFileName(self, 'Img', '.', "Images (*.jpg *.png)")
        if f:
            self.image_path = f
            self.lbl_foto.setPixmap(QPixmap(f).scaled(150, 150, Qt.KeepAspectRatio))

    def guardar(self):
        """Salva os dados do novo produto ou do produto editado no ficheiro JSON."""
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

# Janela Principal: Gestão de Produtos (Vendor)
class ProductsManagementWindow(QMainWindow):
    """Janela principal para gerir a lista de produtos (acessível por 'vendor' ou 'admin')."""
    def __init__(self, parent=None, user_data=None):
        """
        Inicializa a janela.
        
        Args:
            parent (QWidget, optional): Widget pai. Defaults to None.
            user_data (dict, optional): Dados do utilizador autenticado. Defaults to None.
        """
        super().__init__(parent)
        self.user_data = user_data
        self.setWindowTitle(f"Gestão de Produtos - {user_data.get('name')}")
        self.setGeometry(100, 100, 900, 600)
        self.init_ui()
        self.load_prods()

    def init_ui(self):
        """Configura a interface: cabeçalho, botão Novo Produto e tabela de produtos."""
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
        """Abre o diálogo para adicionar um novo produto."""
        if JanelaNovoProduto(self).exec_(): 
            self.load_prods()

    def edit_prod(self, idx):
        """
        Abre o diálogo para editar um produto existente.
        
        Args:
            idx (int): Índice do produto na lista.
        """
        if JanelaNovoProduto(self, idx).exec_(): 
            self.load_prods()

    def load_prods(self):
        """Carrega a lista de produtos do JSON e preenche a tabela."""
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
        """Volta para a Janela de Login e fecha a janela atual."""
        # Corrigido o ciclo de importação, LoginWindow importada aqui
        from pages.login_page import LoginWindow
        self.login_win = LoginWindow()
        self.login_win.show()
        self.close()

# Janela Principal: Painel de Administrador
class AdminWindow(QMainWindow):
    """Janela principal do Painel de Administração, com dashboard, gestão de produtos e utilizadores."""
    def __init__(self, user_data):
        """
        Inicializa a janela do Admin.
        
        Args:
            user_data (dict): Dados do utilizador 'admin' autenticado.
        """
        super().__init__()
        self.user_data = user_data
        self.setWindowTitle("Painel Admin")
        self.setGeometry(50, 50, 1200, 800)
        self.init_ui()

    def init_ui(self):
        """Configura a interface principal com sidebar e conteúdo empilhado (QStackedWidget)."""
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
        """Cria e retorna a página de Dashboard com métricas e histórico de vendas."""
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
        """Cria e retorna a página de Gestão de Produtos (com botão para abrir Janela de Gestão)."""
        p = QWidget(); l = QVBoxLayout(p)
        l.addWidget(QLabel("Gerir Produtos", styleSheet="font-size:24px; font-weight:bold; margin-bottom: 15px;"))
        
        btn_open_manage = QPushButton("Abrir Gestão de Produtos")
        btn_open_manage.setStyleSheet("background-color: #00BCD4; color: white; padding: 15px; font-weight: bold; border-radius: 5px; margin-top: 50px;")
        btn_open_manage.clicked.connect(self.open_products_management)
        
        l.addWidget(btn_open_manage)
        l.addStretch()
        return p

    def open_products_management(self):
        """Abre a Janela de Gestão de Produtos (`ProductsManagementWindow`)."""
        # AdminWindow pode abrir ProductsManagementWindow sem ciclo de importação
        self.products_win = ProductsManagementWindow(self, self.user_data)
        self.products_win.show()

    def page_users(self):
        """Cria e retorna a página de Gestão de Utilizadores (com tabela e botão para registo)."""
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
        """Abre a janela para criar um novo utilizador."""
        self.janela_reg = JanelaRegisto()
        self.janela_reg.show()

    def load_users(self):
        """Carrega a lista de utilizadores do JSON e preenche a tabela."""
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
        """
        Remove um utilizador do JSON (com confirmação e verificação de 'role').
        
        Args:
            idx (int): Índice do utilizador na lista.
        """
        d = DataManager.load_data()
        user_role = d['users'][idx]['role']
        if user_role in ['admin']: 
            QMessageBox.warning(self, "Erro", f"Não pode apagar utilizadores com a role '{user_role}'."); return
        
        if QMessageBox.question(self, "Confirmar", "Apagar user?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            del d['users'][idx]; DataManager.save_data(d); self.load_users()

    def go_pos(self):
        """Redireciona para a Janela de Vendas (`SalesWindow`)."""
        # Corrigido o ciclo de importação, SalesWindow importada aqui
        from pages.sales_page import SalesWindow
        self.w = SalesWindow(self.user_data); self.w.show(); self.close()