import requests

BASE = "https://api.xor.cl/red"

def proximos_buses(codigo_parada: str) -> dict:
    try:
        r = requests.get(f"{BASE}/bus-stop/{codigo_parada}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def saldo_bip(numero_tarjeta: str) -> dict:
    try:
        r = requests.get(f"{BASE}/balance/{numero_tarjeta}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}
