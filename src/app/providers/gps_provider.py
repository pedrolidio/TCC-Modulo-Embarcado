import serial
import pynmea2
from src.config.env import config

class GPSProvider:
    def __init__(self):
        self.port = config.gps.port
        self.baudrate = config.gps.baudrate
        self.serial_connection = None

    def connect(self):
        if self.serial_connection and self.serial_connection.is_open:
            return self.serial_connection
        
        try:
            print(f"Iniciando conexão com sistema de GPS...")

            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )

            return self.serial_connection
        except Exception as e:
            print(f"Erro de conexão ao sistema de GPS: {e}")

        return None

    def get_location(self):
        connection = self.connect()

        if not connection:
            return None, None

        latitude = None
        longitude = None

        try:
            connection.reset_input_buffer()

            for _ in range(20):
                try:
                    line_bytes = connection.readline()
                    
                    if not line_bytes:
                        continue

                    msg_str = line_bytes.decode('ascii', errors='replace').strip()
                    
                    if msg_str.startswith('$GPGGA') or msg_str.startswith('$GNGGA') or msg_str.startswith('$GPRMC'):
                        msg = pynmea2.parse(msg_str)
                        
                        is_valid = False

                        if hasattr(msg, 'gps_qual') and msg.gps_qual > 0:
                            is_valid = True

                        elif hasattr(msg, 'status') and msg.status == 'A':
                            is_valid = True
                        
                        if is_valid:
                            return msg.latitude, msg.longitude
                            
                except pynmea2.ParseError:
                    continue

                except UnicodeError:
                    continue

        except Exception as e:
            print(f"Erro leitura GPS: {e}")

            try:
                self.serial_connection.close()

            except:
                pass

            self.serial_connection = None

        return None, None
