from src.app.repositories.local_storage import LocalStorageRepository
from src.app.repositories.api_repository import ApiRepository
from src.app.providers.obd_provider import OBDProvider
from src.app.utils import validators

class VehicleService:
    def __init__(self):
        self.storage = LocalStorageRepository()
        self.api = ApiRepository()
        self.obd = OBDProvider()

    def get_local_credentials(self):
        return self.storage.load_credentials()

    def verify_vehicle_credentials(self):
        credentials = self.get_local_credentials()
        
        # Caso o veículo já tenha sido registrado, retorna suas credenciais de acesso
        if credentials and credentials.get('vin') and credentials.get('secret'):
            return credentials
        
        # Caso o veículo não esteja registrado, realiza o cadastro
        return self._register()

    def _register(self):
        print("\nCrendenciais de acesso do veículo não localizadas. Iniciando cadastro do veículo...")
        
        vin = self.obd.get_vin()
        if vin and validators.validate_vin(vin):
            print(f"VIN lido automaticamente: {vin}")

        else:
            while True:
                vin = input("Digite o VIN (numeração do chassi) do veículo: ").strip().upper()

                if validators.validate_vin(vin): 
                    break

                print("VIN inválido.")

        manufacturer = input("Fabricante: ").strip()
        model = input("Modelo: ").strip()
        
        year = None

        while not year:
            year = validators.validate_year(input("Ano: ").strip())
            
            if not year: 
                print("Ano inválido.")

        license_plate = ""

        while not validators.validate_license_plate(license_plate):
            license_plate = input("Placa: ").strip().upper()
            
            if not validators.validate_license_plate(license_plate): 
                print("Placa inválida.")

        register_payload = {
            "manufacturer": manufacturer,
            "model": model,
            "year": year,
            "license_plate": license_plate,
            "vin": vin
        }

        response_data = self.api.register_vehicle(register_payload)

        vehicle_data = response_data.get('vehicle', {})
        new_credentials = {
            "vin": vehicle_data.get('vin'),
            "secret": vehicle_data.get('secret'),
            "sensors_registered": False
        }
        
        self.storage.save_credentials(new_credentials)
        print("Veículo registrado e credenciais salvas localmente.")

        return new_credentials

    def authenticate(self, vin, secret):
        token = self.api.login(vin, secret)
        
        if token:
            self.api.set_token(token)
            return token

        return None

    def sync_sensors(self, credentials):
        if credentials.get('sensors_registered'):
            return

        print("Registrando sensores OBD do veículo...")
        commands = self.obd.get_supported_commands()
        
        if not commands:
            raise Exception("Erro: Nenhum comando OBD foi detectado.")

        self.api.register_sensors(commands)
        self.storage.update_sensor_flag(True)

        print("Sensores registrados com sucesso.")
        
    def get_driving_configuration(self):
        driving_configuration = self.api.get_driving_configuration()
        print("Configuração de sensores obtida a partir do servidor da aplicação.")

        return driving_configuration
