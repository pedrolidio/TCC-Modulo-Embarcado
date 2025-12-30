import json
import os
from src.config.env import config

class LocalStorageRepository:
    def __init__(self):
        self.credentials_file = config.storage.credentials_file
        self.telemetry_file = config.storage.telemetry_log_file

    def load_credentials(self):
        if not os.path.exists(self.credentials_file):
            return None

        try:
            with open(self.credentials_file, 'r', encoding='utf-8') as f:
                return json.load(f)

        except (json.JSONDecodeError, IOError):
            return None

    def save_credentials(self, data: dict):
        try:
            with open(self.credentials_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)

        except IOError as e:
            print(f"Erro ao salvar arquivo local: {e}")

    def update_sensor_flag(self, status: bool):
        data = self.load_credentials() or {}
        data['sensors_registered'] = status
        self.save_credentials(data)

    def save_telemetry_data(self, data: dict):
        try:
            with open(self.telemetry_file, 'a', encoding='utf-8') as f:
                line = json.dumps(data, default=str)
                f.write(line + '\n')

        except IOError as e:
            print(f"Erro ao salvar dados coletados localmente: {e}")
