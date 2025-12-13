import json
import os

# DEFINIDO GLOBALMENTE (necessário para o patch funcionar)
DATA_FILE = 'data.json'

class DataManager:
    """Classe estática para gerir a leitura e escrita de dados no ficheiro 'data.json'."""

    @staticmethod 
    def load_data():
        """Carrega os dados do ficheiro JSON."""
        global DATA_FILE 
        if not os.path.exists(DATA_FILE):
            default_data = {
                # 3 Utilizadores Padrão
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
        """Guarda os dados no ficheiro JSON."""
        global DATA_FILE 
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)