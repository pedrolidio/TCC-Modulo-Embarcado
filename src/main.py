import sys
from src.app.services.vehicle_service import VehicleService
from src.app.services.telemetry_service import TelemetryService

def main():
    print("Inicializando sistema de coleta de dados veiculares...")
    
    try:
        vehicle_service = VehicleService()
        telemetry_service = TelemetryService()

        credentials = vehicle_service.verify_vehicle_credentials()
        vin = credentials['vin']
        secret = credentials['secret']

        token = vehicle_service.authenticate(vin, secret)

        vehicle_service.sync_sensors(credentials)

        driving_configuration = vehicle_service.get_driving_configuration()
        
        telemetry_service.start_telemetry_loop(driving_configuration, token)
    
    except Exception as e:
        print(f"\n{e}")

if __name__ == "__main__":
    main()
