import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QComboBox, QFormLayout, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from data_manager import DataManager 

class JanelaRegisto(QWidget):
    """Janela para registar um novo utilizador ('vendor' ou 'buyer')."""
    def __init__(self):
        """Inicializa a Janela de Registo."""
        super().__init__()
        self.setWindowTitle("Novo Utilizador")
        self.setGeometry(200, 200, 450, 650)
        self.image_path = None
        self.init_ui()

    def init_ui(self):
        """Configura a interface de utilizador do formulário de registo."""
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
        """Abre um diálogo para o utilizador selecionar a foto de perfil."""
        fname, _ = QFileDialog.getOpenFileName(self, 'Escolher Foto', '.', "Imagens (*.jpg *.png *.jpeg)")
        if fname:
            self.image_path = fname
            pixmap = QPixmap(fname)
            self.lbl_foto.setPixmap(pixmap.scaled(120, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.lbl_foto.setText("")

    def save(self):
        """
        Valida os dados e salva o novo utilizador no ficheiro JSON.
        Verifica se o username já existe.
        """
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