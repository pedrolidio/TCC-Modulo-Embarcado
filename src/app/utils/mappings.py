import obd

SENSOR_MAPPING = {
    "rpm": obd.commands.RPM,
    "speed_kmh": obd.commands.SPEED,
    "engine_load": obd.commands.ENGINE_LOAD,
    "coolant_temp_c": obd.commands.COOLANT_TEMP,
    "throttle_pos_pct": obd.commands.THROTTLE_POS,
    "intake_temp_c": obd.commands.INTAKE_TEMP,
    "map_kpa": obd.commands.INTAKE_PRESSURE,
    "maf_gps": obd.commands.MAF,
    "timing_advance_deg": obd.commands.TIMING_ADVANCE,
    "battery_voltage": obd.commands.ELM_VOLTAGE,
    "fuel_status": obd.commands.FUEL_STATUS,
    "dtcs": obd.commands.GET_DTC
}

FALLBACK_VALUES = {
    "fuel_status": [],
    "dtcs": []
}

def get_command_by_key(key: str):
    return SENSOR_MAPPING.get(key)

def get_fallback_value(key: str):
    return FALLBACK_VALUES.get(key, None)
