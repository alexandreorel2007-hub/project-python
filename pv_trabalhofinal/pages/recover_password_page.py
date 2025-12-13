from PyQt5.QtWidgets import QWidget, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from data_manager import DataManager 
from models.system_manager import generate_code

# CLASSE NOVA: MOSTRA O CÓDIGO E PEDE AO UTILIZADOR PARA MEMORIZAR
class JanelaMostrarCodigo(QDialog):
    """
    Diálogo para exibir o código de recuperação gerado
    e solicitar ao utilizador que o memorize.
    """
    def __init__(self, user_data, recovery_code, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Memorize o Código")
        self.setFixedSize(400, 250)
        self.user_data = user_data
        self.recovery_code = recovery_code
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Passo 2: Memorize o seu Código de Recuperação:", 
                                styleSheet="font-weight: bold; font-size: 16px;"))
        
        lbl_code = QLabel(self.recovery_code)
        lbl_code.setAlignment(Qt.AlignCenter)
        lbl_code.setFont(QFont("Arial", 36))
        lbl_code.setStyleSheet("color: #FF5722; padding: 20px; border: 2px dashed #ccc;")
        layout.addWidget(lbl_code)
        
        layout.addWidget(QLabel("AVISO: Este código não será mostrado novamente."))
        
        btn_continue = QPushButton("Código Memorizado (Continuar)")
        btn_continue.setStyleSheet("background-color: #4CAF50; color: white; padding: 12px;")
        btn_continue.clicked.connect(self.abrir_reset_password)
        
        layout.addWidget(btn_continue)
        self.setLayout(layout)

    def abrir_reset_password(self):
        """
        Abre o Passo 3: Janela para inserir o código e a nova palavra-passe.
        """
        # Aceita e fecha a janela atual
        self.accept()
        
        # Abre a Janela de Reset (Passo 3)
        self.reset_win = JanelaResetPassword(self.user_data)
        # Usamos exec_() pois é um diálogo modal
        self.reset_win.exec_()


# A classe JanelaResetPassword foi mantida e não precisa de grandes alterações,
# pois a lógica de verificação do código no JSON já estava correta.
class JanelaResetPassword(QDialog):
    """Diálogo para o utilizador introduzir o código de recuperação e a nova palavra-passe."""
    def __init__(self, user_data):
        """
        Inicializa o diálogo.
        
        Args:
            user_data (dict): Dados do utilizador que está a recuperar a palavra-passe.
        """
        super().__init__()
        self.setWindowTitle("Nova Palavra-passe")
        self.user_data_temp = user_data 
        self.setFixedSize(350, 250)
        self.init_ui()

    def init_ui(self):
        """Configura a interface de utilizador."""
        l = QVBoxLayout()
        l.addWidget(QLabel("Passo 3: Insira o código memorizado e a nova palavra-passe.", styleSheet="font-weight: bold;"))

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
        """
        Verifica o código de recuperação e atualiza a palavra-passe do utilizador no JSON.
        Remove o código temporário após a alteração.
        """
        code_in = self.input_code.text().strip()
        new_pass = self.input_new_pass.text().strip()
        
        if not new_pass:
            QMessageBox.warning(self, "Erro", "A nova palavra-passe é obrigatória.")
            return

        # 1. Verificar o código (A partir dos dados guardados no JSON)
        data = DataManager.load_data()
        current_user = next((u for u in data['users'] if u['username'] == self.user_data_temp['username']), None)
        
        if not current_user:
             QMessageBox.critical(self, "Erro Fatal", "Utilizador não encontrado na base de dados.")
             return

        expected_code = current_user.get('recovery_code')
        
        if code_in == expected_code:
            # 2. Alterar a palavra-passe e limpar o código temporário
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
    """
    Janela inicial (Passo 1) para pedir o email de registo e 
    iniciar o processo de recuperação (agora mostrando o código).
    """
    def __init__(self):
        """Inicializa a Janela de Recuperação."""
        super().__init__()
        self.setWindowTitle("Recuperação de Acesso - Passo 1")
        self.setFixedSize(350, 200)
        self.init_ui()

    def init_ui(self):
        """Configura a interface de utilizador."""
        l = QVBoxLayout()
        l.addWidget(QLabel("Passo 1: Introduza o seu Email de Registo", styleSheet="font-weight: bold;"))
        
        self.email = QLineEdit()
        self.email.setPlaceholderText("Email de Registo")
        self.email.setStyleSheet("padding: 5px;")
        
        btn = QPushButton("Ver Código de Recuperação")
        btn.setStyleSheet("background-color: #FF9800; color: white; padding: 10px;")
        btn.clicked.connect(self.show_code)
        
        l.addWidget(self.email)
        l.addWidget(btn)
        self.setLayout(l)

    def show_code(self):
        """
        Verifica se o email existe, gera um código, salva-o no JSON 
        e abre a janela para o utilizador visualizar o código.
        """
        email_in = self.email.text().strip()
        data = DataManager.load_data()
        
        found_user = None
        for u in data['users']:
            if u.get('email') == email_in:
                found_user = u
                break
        
        if found_user:
            recovery_code = generate_code()
            
            # Salvar o código temporário no JSON
            for u in data['users']:
                if u['username'] == found_user['username']:
                    u['recovery_code'] = recovery_code
                    break
            DataManager.save_data(data)
            
            # Abrir a nova janela para mostrar o código (Passo 2)
            self.show_code_win = JanelaMostrarCodigo(found_user, recovery_code)
            self.show_code_win.exec_()
            
            # Após o Passo 2 e Passo 3 serem concluídos, fechar o Passo 1
            self.close() 
        else:
            QMessageBox.warning(self, "Erro", "Email não encontrado na nossa base de dados.")