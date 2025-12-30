import json
import os
from src.config.env import config

class LocalStorageRepository:
    def __init__(self):
        self.file_path = config.storage.credentials_file

    def load_credentials(self):
        if not os.path.exists(self.file_path):
            return None

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)

        except (json.JSONDecodeError, IOError):
            return None

    def save_credentials(self, data: dict):
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)

        except IOError as e:
            print(f"Erro ao salvar arquivo local: {e}")

    def update_sensor_flag(self, status: bool):
        data = self.load_credentials() or {}
        data['sensors_registered'] = status
        self.save_credentials(data)
