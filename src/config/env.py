import os
from dotenv import load_dotenv

load_dotenv()

_MISSING = object()

def get_env_var(key: str, default_value=_MISSING):
    value = os.getenv(key)

    if not value:
        if default_value is not _MISSING:
            return default_value
        
        raise ValueError(f"CRITICAL: A variável de ambiente obrigatória '{key}' não foi definida.")
    
    return value

class ApiConfig:
    def __init__(self):
        self.base_url = get_env_var("API_BASE_URL", "http://localhost:3000/api")

class ObdConfig:
    def __init__(self):
        self.port = get_env_var("OBD_PORT", None)

class GpsConfig:
    def __init__(self):
        self.port = get_env_var("GPS_PORT", "/dev/ttyAMA0")
        self.baudrate = int(get_env_var("GPS_BAUDRATE", 9600))


class StorageConfig:
    def __init__(self):
        self.credentials_file = get_env_var("CREDENTIALS_FILE", "vehicle_credentials.json")
        self.telemetry_log_file = get_env_var("TELEMETRY_LOG_FILE", "telemetry_data.jsonl")

class Config:
    def __init__(self):
        self.api = ApiConfig()
        self.obd = ObdConfig()
        self.gps = GpsConfig()
        self.storage = StorageConfig()

config = Config()
