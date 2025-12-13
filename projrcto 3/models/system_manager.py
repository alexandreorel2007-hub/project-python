# models/system_manager.py
import random 
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from PyQt5.QtWidgets import QMessageBox
# Corrigido: Agora usa importação direta (data_manager)
from data_manager import DataManager 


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