# data_manager.py
import json
import os

DATA_FILE = 'data.json'

class DataManager:

    @staticmethod # <--- ADICIONAR DECORADOR
    def load_data():
        if not os.path.exists(DATA_FILE):
            default_data = {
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

    @staticmethod # <--- ADICIONAR DECORADOR
    def save_data(data):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)