import requests
from src.config.env import config

class ApiRepository:
    def __init__(self):
        self.base_url = config.api.base_url
        self.token = None

    def set_token(self, token):
        self.token = token

    def _get_headers(self):
        return {"Authorization": f"Bearer {self.token}"} if self.token else {}

    def register_vehicle(self, payload: dict):
        url = f"{self.base_url}/vehicles"

        try:
            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()

            return response.json()
        
        except requests.HTTPError as e:
            try: 
                error_message = response.json().get("error") or str(e) 

            except ValueError: 
                error_message = str(e) 

            raise Exception(f"Erro no cadastro do veículo: {error_message}")

        except requests.RequestException as e:
            raise Exception(f"Erro de conexão ao cadastrar veículo: {str(e)}")

    def login(self, vin: str, secret: str):
        url = f"{self.base_url}/sessions/device"
        
        try:
            response = requests.post(url, json={"vin": vin, "secret": secret}, timeout=5)
            response.raise_for_status()

            return response.json().get("token")

        except requests.HTTPError as e:
            try: 
                error_message = response.json().get("error") or str(e) 

            except ValueError: 
                error_message = str(e) 

            raise Exception(f"Erro na autenticação do veículo: {error_message}")

        except requests.RequestException as e:
            raise Exception(f"Erro de conexão ao autenticar veículo: {str(e)}")

    def register_sensors(self, commands_list: list):
        url = f"{self.base_url}/sensors"

        try:
            response = requests.post(url, json={"supported_obd_commands": commands_list}, headers=self._get_headers(), timeout=10)
            
            if response.status_code == 409:
                return
            
            response.raise_for_status()

        except requests.HTTPError as e:
            try: 
                error_message = response.json().get("error") or str(e) 

            except ValueError: 
                error_message = str(e) 

            raise Exception(f"Erro no cadastro de sensores do veículo: {error_message}")

        except requests.RequestException as e:
            raise Exception(f"Erro de conexão ao cadastrar sensores do veículo: {str(e)}")

    def get_driving_configuration(self):
        url = f"{self.base_url}/driving-configurations/active"

        try:
            response = requests.get(url, headers=self._get_headers(), timeout=5)
            response.raise_for_status()

            return response.json()

        except requests.HTTPError as e:
            if response.status_code == 404:
                print("Solicite a um Gerente de Frotas o cadastro de uma configuração de sensores para este veículo.")

            try: 
                error_message = response.json().get("error") or str(e) 

            except ValueError: 
                error_message = str(e) 

            raise Exception(f"Erro na obtenção de configuração de sensores: {error_message}")

        except requests.RequestException as e:
            raise Exception(f"Erro de conexão ao obter configuração de sensores: {str(e)}")

    def send_sensors_data(self, data: dict):
        url = f"{self.base_url}/sensors-data"

        try:
            response = requests.post(url, json=data, headers=self._get_headers(), timeout=2)
            
            if response.status_code == 201 or response.status_code == 200:
                return True

            error_message = response.json().get("error")
            print(f"Erro no envio de dados coletados: {error_message}")
            
            if response.status_code == 400:
                raise ValueError("CONFIG_MISMATCH")

        except requests.RequestException as e:
            print(f"Erro de conexão durante o envio de dados coletados: {str(e)}")

        return False
