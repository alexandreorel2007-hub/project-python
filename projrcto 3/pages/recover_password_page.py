# pages/recover_password_page.py
from PyQt5.QtWidgets import QWidget, QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
# Importações dos módulos (ajustar conforme a sua estrutura de pastas)
from data_manager import DataManager 
from models.system_manager import generate_code, enviar_email_recuperacao 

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