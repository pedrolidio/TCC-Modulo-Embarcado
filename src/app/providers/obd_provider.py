import obd
from src.config.env import config

class OBDProvider:
    def __init__(self):
        self.connection = None
        self.port = config.obd.port

    def connect(self):
        if self.connection and self.connection.is_connected():
            return self.connection
        
        try:
            print("Iniciando conexão com interface OBD...")

            if self.port:
                self.connection = obd.OBD(self.port)

            else:
                self.connection = obd.OBD()

            if self.connection.is_connected():
                return self.connection

        except Exception as e:
            print(f"Erro de conexão à interface OBD: {e}")
        
        return None
    
    def disconnect(self):
        if self.connection:
            try:
                print("Encerrando conexão com interface OBD...")
                self.connection.close()
            except Exception as e:
                print(f"Erro ao fechar conexão com interface OBD: {e}")
            finally:
                self.connection = None

    def get_vin(self):
        connection = self.connect()

        if not connection: 
            return None
        
        cmd = obd.commands.VIN
        response = connection.query(cmd)

        if not response.is_null():
            value = response.value

            if isinstance(value, (bytearray, bytes)):
                vin_decoded = value.decode('ascii', errors='ignore')
                return vin_decoded.replace(" ", "").strip()

            return str(value).replace(" ", "").replace("\t", "").strip()

        return None

    def get_supported_commands(self):
        connection = self.connect()

        if not connection:
            raise Exception("Erro: Não há conexão com dispositivo OBD ativa!")

        return [cmd.name for cmd in connection.supported_commands]

    def query(self, command):
        connection = self.connect()

        if not connection:
            return None

        response = connection.query(command)

        if response.is_null():
            return None

        value = response.value

        if command == obd.commands.GET_DTC and isinstance(value, list):
            return [dtc[0] if isinstance(dtc, (list, tuple)) else str(dtc) for dtc in value]

        if hasattr(value, 'magnitude'):
            return value.magnitude

        return value
