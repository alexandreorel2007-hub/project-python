import unittest
import os
import json
from unittest.mock import patch, MagicMock
from datetime import datetime

TEST_DATA_FILE = 'test_data.json'

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Módulos do seu projeto
from data_manager import DataManager 
# CORRIGIDO: Apenas importar generate_code (resolve o ImportError)
from models.system_manager import generate_code 
from pages.register_page import JanelaRegisto 
from pages.recover_password_page import JanelaRecuperacao 

# PATCH SIMPLES na variável DATA_FILE (resolve AttributeError/TypeError)
@patch('data_manager.DATA_FILE', TEST_DATA_FILE)
class TestSystemLogic(unittest.TestCase):
    """Testa a lógica de negócio principal do sistema (não-GUI)."""
    
    # CORRIGIDO: Método sem argumentos (resolve o TypeError: missing required positional arguments)
    def setUp(self):
        """Configura o ambiente de teste: garante um ficheiro JSON limpo."""
        if os.path.exists(TEST_DATA_FILE):
            os.remove(TEST_DATA_FILE)
            
        # Carrega o estado inicial (3 utilizadores) no ficheiro de teste
        self.initial_data = DataManager.load_data()
        self.dm = DataManager 

    def tearDown(self):
        """Limpa o ficheiro de teste após cada teste."""
        if os.path.exists(TEST_DATA_FILE):
            os.remove(TEST_DATA_FILE)

    # --- 1. Testar Registo e Login ---

    @patch('pages.register_page.QMessageBox')
    def test_a_register_new_user(self, mock_msg):
        """Testar o registo de um novo utilizador ('vendor')."""
        initial_count = len(self.initial_data['users'])
        
        janela_reg = JanelaRegisto()
        janela_reg.input_user.setText("novo_vendedor")
        janela_reg.input_email.setText("novo@vend.com")
        janela_reg.input_pass.setText("secure123")
        janela_reg.input_confirm_pass.setText("secure123")
        janela_reg.combo_role.setCurrentIndex(0) 
        
        janela_reg.save()
        
        data_after = self.dm.load_data()
        # ASSERÇÃO CORRIGIDA: Se initial_count é 3, o resultado deve ser 4.
        self.assertEqual(len(data_after['users']), initial_count + 1)
        
    def test_b_user_login(self):
        """Testar a lógica de login (busca no DataManager)."""
        data = self.dm.load_data()
        def check_login(user_in, pass_in):
            return next((u for u in data['users'] if u['username'] == user_in and u['password'] == pass_in), None)

        admin_user = check_login("admin", "123")
        self.assertIsNotNone(admin_user)
        
    # --- 2. Testar Recuperação de Senha (Lógica) ---
    
    def test_c_generate_code(self):
        """Testar a geração de um código aleatório de 6 dígitos."""
        self.assertEqual(len(generate_code()), 6)
        
    @patch('pages.recover_password_page.QMessageBox')
    @patch('pages.recover_password_page.JanelaMostrarCodigo.exec_')
    @patch('pages.recover_password_page.JanelaResetPassword.exec_')
    def test_d_recovery_password_flow(self, mock_reset_exec, mock_show_exec, mock_msg):
        """Testa o fluxo completo de recuperação de senha."""
        janela_recup = JanelaRecuperacao()
        janela_recup.email.setText("admin@istec.pt")
        janela_recup.show_code()
        
        admin_data = next(u for u in self.dm.load_data()['users'] if u['username'] == 'admin')
        saved_code = admin_data.get('recovery_code')
        
        from pages.recover_password_page import JanelaResetPassword
        reset_win = JanelaResetPassword(admin_data)
        
        reset_win.input_code.setText(saved_code)
        reset_win.input_new_pass.setText("nova_senha_segura")
        reset_win.reset_password()
        
        admin_final = next(u for u in self.dm.load_data()['users'] if u['username'] == 'admin')
        self.assertEqual(admin_final['password'], "nova_senha_segura")
        self.assertNotIn('recovery_code', admin_final)

        
    # --- 3. Testar Adição de Produtos ---

    @patch('pages.management_page.QDialog.exec_') 
    def test_e_add_product(self, mock_exec):
        """Testar a adição de um novo produto e sua edição."""
        initial_prod_count = len(self.dm.load_data()['products'])
        from pages.management_page import JanelaNovoProduto
        janela_prod = JanelaNovoProduto()
        
        janela_prod.input_cod.setText("PROD001")
        janela_prod.input_nome.setText("Café Expresso")
        janela_prod.input_preco.setValue(0.75)
        janela_prod.guardar()
        
        data_after = self.dm.load_data()
        self.assertEqual(len(data_after['products']), initial_prod_count + 1)
        
        janela_edit = JanelaNovoProduto(product_index=0) 
        janela_edit.load_existing_data() 
        janela_edit.input_preco.setValue(0.80) 
        janela_edit.guardar()

        edited_prod = self.dm.load_data()['products'][0]
        self.assertEqual(edited_prod['preco'], 0.80)


    # --- 4. Testar Criação de Faturas ---
    
    @patch('pages.sales_page.JanelaRecibo.exec_')
    def test_f_create_invoice_and_checkout(self, mock_recibo_exec):
        """Testar a adição ao carrinho e a geração da fatura/invoice."""
        
        prod_data = {"codigo": "REF002", "nome": "Sumo Laranja", "preco": 1.50, "categoria": "Bebidas", "imagem": "N/A"}
        data = self.dm.load_data(); data['products'].append(prod_data); self.dm.save_data(data)
        
        initial_invoice_count = len(self.dm.load_data()['invoices'])
        
        from pages.sales_page import SalesWindow
        user_data = next(u for u in self.initial_data['users'] if u['username'] == 'comprador')
        sales_win = SalesWindow(user_data)
        
        sales_win.add_cart(prod_data) 
        sales_win.add_cart(prod_data) 
        
        sales_win.gerar_fatura()
        
        self.assertEqual(len(self.dm.load_data()['invoices']), initial_invoice_count + 1)
        new_invoice = self.dm.load_data()['invoices'][-1]
        
        total_esperado = 3.00
        self.assertAlmostEqual(new_invoice['total'], total_esperado, places=2)
        self.assertEqual(len(sales_win.carrinho), 0)


if __name__ == '__main__':
    try:
        from PyQt5.QtWidgets import QApplication
        app = QApplication(sys.argv)
    except:
        pass 
        
    unittest.main(argv=['first-arg-is-ignored'], exit=False)