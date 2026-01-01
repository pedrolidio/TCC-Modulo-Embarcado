import time
import json
from datetime import datetime, timezone
from src.app.repositories.api_repository import ApiRepository
from src.app.repositories.local_storage import LocalStorageRepository
from src.app.providers.obd_provider import OBDProvider
from src.app.providers.gps_provider import GPSProvider
from src.app.utils.mappings import get_command_by_key, get_fallback_value

class TelemetryService:
    def __init__(self):
        self.api = ApiRepository()
        self.storage = LocalStorageRepository()
        self.obd = OBDProvider()
        self.gps = GPSProvider()
        self.active_commands = {}
        self.include_gps = False
        self.interval = 5

    def _apply_configuration(self, driving_config: dict):
        sensors_list = driving_config.get('sensors', [])
        self.interval = driving_config.get('sample_interval', 5)
        self.include_gps = driving_config.get('include_gps', False)

        self.active_commands = {}
        for sensor_key in sensors_list:
            command = get_command_by_key(sensor_key)
            if command:
                self.active_commands[sensor_key] = command
            else:
                print(f"Aviso: Sensor '{sensor_key}' não mapeado.")

        if not self.active_commands and not self.include_gps:
            raise Exception("Erro: Nenhum sensor válido na nova configuração.")

    def start_telemetry_loop(self, driving_config: dict, token: str):
        print(f"\nIniciando coleta...")

        self.api.set_token(token)
        self._apply_configuration(driving_config)

        consecutive_failures = 0
        MAX_FAILURES = 3

        try:
            while True:
                start_time = time.time()
                
                payload = self._collect_data(self.active_commands)

                if payload:
                    non_ecu_keys = ['battery_voltage'] # É lido diretamente pelo adaptador, sem precisar da conexão com ECU

                    is_valid_ecu_read = any(
                        payload[k] is not None and payload[k] != get_fallback_value(k) 
                        for k in payload.keys() if k not in non_ecu_keys
                    )

                    if not is_valid_ecu_read:
                        consecutive_failures += 1
                        print(f"[{time.strftime('%H:%M:%S')}] Aviso: Conexão com ECU falhou ({consecutive_failures}/{MAX_FAILURES})")

                        if consecutive_failures >= MAX_FAILURES:
                            print("Instabilidade detectada na ignição ou ECU. Reiniciando conexão com interface OBD...")
                            self.obd.disconnect()
                            time.sleep(2)
                            consecutive_failures = 0
                        
                        continue
                
                consecutive_failures = 0
               
                if self.include_gps:
                    latitude, longitude = self.gps.get_location()

                    payload['latitude'] = latitude
                    payload['longitude'] = longitude

                if payload:
                    now = datetime.now(timezone.utc)
                    payload['timestamp'] = now.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
                    self.storage.save_telemetry_data(payload)

                    print(f"\n[Dados Coletados]: {json.dumps(payload, default=str)}")
                    
                    try:
                        sent = self.api.send_sensors_data(payload)
                        if sent:
                            print("[Dados Enviados]")

                    except ValueError as e:
                        if str(e) == "CONFIG_MISMATCH":
                            print("Buscando atualização de configuração no servidor...")
                            new_config = self.api.get_driving_configuration()
                            self._apply_configuration(new_config)
                            print("Configuração atualizada com sucesso. Retomando coleta.")
                
                elapsed = time.time() - start_time
                sleep_time = max(0, self.interval - elapsed)
                time.sleep(sleep_time)

        except KeyboardInterrupt:
            print("\nColeta de dados interrompida pelo usuário.")

    def _collect_data(self, commands_map: dict):
        reading = {}
        
        for key, command in commands_map.items():
            try: 
                value = self.obd.query(command)

                if value is None:
                    value = get_fallback_value(key)

                reading[key] = value
            
            except Exception as e:
                print(f"Erro ao ler sensor {key}: {e}")
                reading[key] = get_fallback_value(key)
        
        return reading
