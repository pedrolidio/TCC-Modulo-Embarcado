import re
from datetime import date

def validate_vin(vin: str) -> bool:
    if not vin: 
        return False

    return re.match(r'^[A-HJ-NPR-Z0-9]{17}$', vin) is not None

def validate_license_plate(license_plate: str) -> bool:
    return re.match(r'^[A-Z]{3}\d{4}$|^[A-Z]{3}\d[A-Z]\d{2}$', license_plate) is not None

def validate_year(year_str: str) -> int:
    if not year_str.isdigit(): 
        return None

    year = int(year_str)
    current = date.today().year

    if (1900 <= year and year <= (current + 1)):
        return year

    return None
