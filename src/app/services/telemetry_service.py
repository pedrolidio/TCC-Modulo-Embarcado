import time
import json
from datetime import datetime, timezone
from src.app.repositories.api_repository import ApiRepository
from src.app.providers.obd_provider import OBDProvider
from src.app.providers.gps_provider import GPSProvider
from src.app.utils.mappings import get_command_by_key, get_fallback_value

class TelemetryService:
    def __init__(self):
        self.api = ApiRepository()
        self.obd = OBDProvider()
        self.gps = GPSProvider()

    def start_telemetry_loop(self, driving_config: dict, token: str):
        print(f"\nIniciando coleta...")
        
        self.api.set_token(token)

        sensors_list = driving_config.get('sensors', [])
        interval = driving_config.get('sample_interval', 2)
        include_gps = driving_config.get('include_gps')

        active_commands = {}
        
        for sensor_key in sensors_list:
            command = get_command_by_key(sensor_key)

            if command:
                active_commands[sensor_key] = command

            else:
                print(f"Aviso: Sensor '{sensor_key}' não mapeado no sistema embarcado.")

        if not active_commands and not include_gps:
            raise Exception("Erro: Nenhum sensor selecionado para coleta de dados.")

        try:
            while True:
                start_time = time.time()
                
                payload = self._collect_data(active_commands)
               
                if include_gps:
                    latitude, longitude = self.gps.get_location()

                    payload['latitude'] = latitude
                    payload['longitude'] = longitude

                if payload:
                    now = datetime.now(timezone.utc)
                    payload['timestamp'] = now.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

                    print(f"\n[Dados Coletados]: {json.dumps(payload, default=str)}")
                    
                    sent = self.api.send_sensors_data(payload)
                    if sent:
                        print("[Dados Enviados]")
                
                elapsed = time.time() - start_time
                sleep_time = max(0, interval - elapsed)
                time.sleep(sleep_time)

        except KeyboardInterrupt:
            print("\nTelemetria interrompida pelo usuário.")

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
