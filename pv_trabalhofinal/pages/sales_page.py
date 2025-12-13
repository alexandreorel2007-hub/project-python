from datetime import datetime
from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QDoubleSpinBox, QFrame, QScrollArea, QGridLayout, QTextEdit, QDialog, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPixmap
from data_manager import DataManager # Corrigido
from pages.login_page import LoginWindow
import os

# Janela Auxiliar: Recibo/Fatura
class JanelaRecibo(QDialog):
    """Diálogo para exibir a fatura simplificada após a conclusão de uma venda."""
    def __init__(self, fatura_data):
        """
        Inicializa o diálogo com os dados da fatura.
        
        Args:
            fatura_data (dict): Dados completos da fatura/invoice.
        """
        super().__init__()
        self.setWindowTitle("Fatura Simplificada")
        self.setFixedSize(400, 600)
        self.fatura = fatura_data
        self.init_ui()

    def init_ui(self):
        """Configura a interface de utilizador e gera o conteúdo HTML do recibo."""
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

# Janela Principal: Ponto de Venda (Buyer)
class SalesWindow(QMainWindow):
    """Janela principal do Ponto de Venda (Point of Sale - POS), utilizada para realizar vendas."""
    def __init__(self, user_data):
        """
        Inicializa a Janela POS.
        
        Args:
            user_data (dict): Dados do utilizador ('buyer' ou 'admin') a usar o POS.
        """
        super().__init__()
        self.user_data = user_data
        self.carrinho = []
        self.setWindowTitle(f"POS - {user_data['name']} (Comprador)")
        self.setGeometry(50, 50, 1200, 700)
        self.setStyleSheet("background-color: #f4f7fa;")
        self.init_ui()

    def init_ui(self):
        """Configura a interface: catálogo de produtos (esquerda) e carrinho/checkout (direita)."""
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
        """Carrega os produtos do JSON e exibe-os como 'cards' clicáveis no grid."""
        # Limpar o grid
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
        """
        Adiciona um produto ao carrinho. Se o produto já existir, aumenta a quantidade.
        
        Args:
            produto (dict): O dicionário do produto a adicionar.
        """
        for item in self.carrinho:
            if item['codigo'] == produto['codigo']:
                item['qtd'] += 1
                self.refresh_cart()
                return
        self.carrinho.append({"codigo": produto['codigo'], "nome": produto['nome'], "preco": float(produto['preco']), "qtd": 1})
        self.refresh_cart()

    def refresh_cart(self):
        """Atualiza a tabela do carrinho e o total da fatura."""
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
        """Esvazia o carrinho e atualiza a interface."""
        self.carrinho = []; self.refresh_cart()

    def gerar_fatura(self):
        """
        Finaliza a venda: calcula valores (IVA), cria o registo da fatura no JSON, 
        e abre o diálogo do recibo.
        """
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
        """Volta para a Janela de Login e fecha a janela atual."""
        self.login_win = LoginWindow()
        self.login_win.show()
        self.close()