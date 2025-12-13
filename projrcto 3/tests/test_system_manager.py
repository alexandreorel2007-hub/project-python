import unittest
import os
import json
from unittest.mock import patch, MagicMock
from datetime import datetime

# --- Configuração do Ambiente de Teste ---
# Define o nome do arquivo JSON temporário para testes
TEST_DATA_FILE = 'test_data.json'

# Garantir que o diretório 'tests' está no PATH para importar módulos
import sys
# Adiciona o diretório-pai (o diretório do projeto 'projrcto 3') ao path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Módulos do seu projeto
from data_manager import DataManager
from models.system_manager import generate_code, enviar_email_recuperacao
from pages.register_page import JanelaRegisto # Usada para a lógica de registo
from pages.recover_password_page import JanelaRecuperacao # Usada para a lógica de email/código

# Funções auxiliares para simular o DataManager usando um arquivo temporário
def setup_test_data_manager():
    """Configura o DataManager para usar um arquivo de teste."""
    DataManager.DATA_FILE = TEST_DATA_FILE

def reset_test_data_manager():
    """Limpa e restaura o DataManager."""
    if os.path.exists(TEST_DATA_FILE):
        os.remove(TEST_DATA_FILE)
    DataManager.DATA_FILE = 'data.json' # Volta ao arquivo original

class TestSystemLogic(unittest.TestCase):
    """Testa a lógica de negócio principal do sistema (não-GUI)."""
    
    # Executa antes de CADA teste
    def setUp(self):
        setup_test_data_manager()
        reset_test_data_manager()
        # Garante que o estado inicial é o padrão (admin, vendedor, comprador)
        self.initial_data = DataManager.load_data()
        self.dm = DataManager # Alias para a classe

    # Executa depois de CADA teste
    def tearDown(self):
        reset_test_data_manager()

    # --- 1. Testar Registo e Login ---

    @patch('pages.register_page.QMessageBox')
    def test_a_register_new_user(self, mock_msg):
        """Testar o registo de um novo utilizador ('vendor')."""
        mock_msg.information = MagicMock() # Simular a exibição de mensagem de sucesso
        
        # Simular a janela de registo e os inputs
        janela_reg = JanelaRegisto()
        janela_reg.input_user.setText("novo_vendedor")
        janela_reg.input_email.setText("novo@vend.com")
        janela_reg.input_pass.setText("secure123")
        janela_reg.input_confirm_pass.setText("secure123")
        janela_reg.input_nome.setText("Novo Vendedor Teste")
        janela_reg.combo_role.setCurrentIndex(0) # 'vendor'
        
        # Simular o método save()
        janela_reg.save()
        
        data_after = self.dm.load_data()
        
        # Verifica se o novo utilizador foi adicionado
        self.assertEqual(len(data_after['users']), len(self.initial_data['users']) + 1)
        
        new_user = next(u for u in data_after['users'] if u['username'] == 'novo_vendedor')
        self.assertIsNotNone(new_user)
        self.assertEqual(new_user['role'], 'vendor')
        self.assertEqual(new_user['password'], 'secure123')
        
    def test_b_user_login(self):
        """Testar a lógica de login (busca no DataManager)."""
        data = self.dm.load_data()
        
        # Simular a lógica de login (como em pages/login_page.py check())
        def check_login(user_in, pass_in):
            return next((u for u in data['users'] if u['username'] == user_in and u['password'] == pass_in), None)

        # Testar login de administrador (válido)
        admin_user = check_login("admin", "123")
        self.assertIsNotNone(admin_user)
        self.assertEqual(admin_user['role'], 'admin')

        # Testar login inválido
        invalid_user = check_login("admin", "wrong_pass")
        self.assertIsNone(invalid_user)
        
        invalid_user_2 = check_login("nao_existe", "123")
        self.assertIsNone(invalid_user_2)

    # --- 2. Testar Recuperação de Senha (Funções do system_manager) ---
    
    def test_c_generate_code(self):
        """Testar a geração de um código aleatório de 6 dígitos."""
        code = generate_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isdigit())
        
    @patch('models.system_manager.smtplib.SMTP')
    def test_d_send_recovery_email(self, MockSMTP):
        """Testar o envio de e-mail (simulando a conexão SMTP)."""
        
        # Configurar o mock para simular sucesso no envio
        mock_server = MockSMTP.return_value
        mock_server.starttls.return_value = None
        mock_server.login.return_value = None
        mock_server.sendmail.return_value = {} # Retorno de sucesso (vazio)
        mock_server.quit.return_value = None
        
        # A função deve retornar True em caso de sucesso
        success = enviar_email_recuperacao("teste@email.com", "123456")
        self.assertTrue(success)
        
        # Verificar se os métodos chave foram chamados
        MockSMTP.assert_called_once_with("smtp.gmail.com", 587)
        mock_server.starttls.assert_called_once()
        mock_server.login.assert_called_once()
        mock_server.sendmail.assert_called_once()
        
    # --- 3. Testar Adição de Produtos (Lógica do management_page) ---

    @patch('pages.management_page.QDialog.exec_') # Simular que a janela é aceita
    def test_e_add_product(self, mock_exec):
        """Testar a adição de um novo produto (JanelaNovoProduto / DataManager)."""
        
        # 1. Simular a JanelaNovoProduto e os inputs (sem a GUI)
        from pages.management_page import JanelaNovoProduto
        janela_prod = JanelaNovoProduto()
        
        # Inputs
        janela_prod.input_cod.setText("PROD001")
        janela_prod.input_nome.setText("Café Expresso")
        janela_prod.input_preco.setValue(0.75)
        janela_prod.combo_tipo.setCurrentText("Bebidas")
        janela_prod.image_path = "/path/to/image.jpg" # Simular um caminho
        
        # 2. Executar a lógica de guardar
        janela_prod.guardar()
        
        # 3. Verificar o resultado no JSON
        data_after = self.dm.load_data()
        self.assertEqual(len(data_after['products']), len(self.initial_data['products']) + 1)
        
        new_prod = data_after['products'][-1]
        self.assertEqual(new_prod['nome'], "Café Expresso")
        self.assertEqual(new_prod['preco'], 0.75)
        self.assertEqual(new_prod['codigo'], "PROD001")
        self.assertEqual(new_prod['imagem'], "/path/to/image.jpg")
        
        # 4. Testar a edição
        janela_edit = JanelaNovoProduto(product_index=0) # Index 0 será o Café Expresso
        janela_edit.load_existing_data() # Carregar os dados (do 'guardar' anterior)
        
        janela_edit.input_preco.setValue(0.80) # Mudar o preço
        janela_edit.guardar()

        data_edited = self.dm.load_data()
        edited_prod = data_edited['products'][0]
        self.assertEqual(edited_prod['preco'], 0.80)


    # --- 4. Testar Criação de Faturas (Lógica do sales_page) ---
    
    @patch('pages.sales_page.JanelaRecibo.exec_')
    def test_f_create_invoice_and_checkout(self, mock_recibo_exec):
        """Testar a adição ao carrinho e a geração da fatura/invoice."""
        
        # 1. Adicionar um produto inicial para simular o setup
        # Deve estar no JSON de teste. Usaremos a JanelaNovoProduto para isso.
        from pages.management_page import JanelaNovoProduto
        prod_data = {"codigo": "REF002", "nome": "Sumo Laranja", "preco": 1.50, "categoria": "Bebidas", "imagem": "N/A"}
        data = self.dm.load_data(); data['products'].append(prod_data); self.dm.save_data(data)
        
        # 2. Simular a SalesWindow (sem a GUI)
        from pages.sales_page import SalesWindow
        # Usamos o user 'comprador' (buyer) do estado inicial
        user_data = self.initial_data['users'][2] 
        sales_win = SalesWindow(user_data)
        
        # 3. Simular a adição ao carrinho
        sales_win.add_cart(prod_data) # Adicionar 1x Sumo Laranja
        sales_win.add_cart(prod_data) # Adicionar 2x Sumo Laranja
        
        # 4. Verificar o carrinho
        self.assertEqual(len(sales_win.carrinho), 1)
        self.assertEqual(sales_win.carrinho[0]['qtd'], 2)
        self.assertEqual(sales_win.carrinho[0]['preco'], 1.50)
        
        # 5. Simular a geração da fatura (checkout)
        initial_invoice_count = len(self.dm.load_data()['invoices'])
        sales_win.gerar_fatura()
        
        # 6. Verificar o resultado no JSON
        data_after = self.dm.load_data()
        self.assertEqual(len(data_after['invoices']), initial_invoice_count + 1)
        
        new_invoice = data_after['invoices'][-1]
        
        # Total: 2 * 1.50 = 3.00
        total_esperado = 3.00
        total_sem_iva_esperado = 3.00 / 1.23
        
        self.assertAlmostEqual(new_invoice['total'], total_esperado, places=2)
        self.assertAlmostEqual(new_invoice['total_sem_iva'], total_sem_iva_esperado, places=2)
        self.assertEqual(new_invoice['vendedor'], user_data['username'])
        self.assertEqual(len(new_invoice['itens']), 1)
        
        # 7. Verificar se o carrinho foi limpo
        self.assertEqual(len(sales_win.carrinho), 0)
        
        
if __name__ == '__main__':
    # É necessário inicializar a QApplication antes de JanelaRegisto/JanelaNovoProduto
    # devido a um bug no PyQt5/unittest no Windows.
    # Isto é apenas para garantir que as classes PyQt que o teste importa consigam ser criadas.
    try:
        from PyQt5.QtWidgets import QApplication
        app = QApplication(sys.argv)
    except:
        pass # Ignorar se já estiver inicializado em outro contexto
        
    unittest.main(argv=['first-arg-is-ignored'], exit=False)