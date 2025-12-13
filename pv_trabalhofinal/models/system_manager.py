import random 
# Removidas as importações de smtplib e email.mime
from PyQt5.QtWidgets import QMessageBox
from data_manager import DataManager 


def generate_code():
    """
    Gera um código de recuperação aleatório de 6 dígitos.
    
    Returns:
        str: O código de 6 dígitos em formato string.
    """
    # Gera um código de recuperação aleatório de 6 dígitos
    return str(random.randint(100000, 999999))

# Função enviar_email_recuperacao foi removida.