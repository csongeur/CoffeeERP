import requests

API_URL = "https://example.org/api"

HEADERS = {"X-API-Key": ""}

def API_KULCS_BEALLITAS(kulcs_ertek):
    HEADERS["X-API-Key"] = kulcs_ertek

def szerviz_lekeres():
    valasz = requests.get(f"{API_URL}/szerviz_lista.php", headers=HEADERS, timeout=20)
    return api_valasz(valasz)

def szerviz_uj(adat):
    valasz = requests.post(f"{API_URL}/szerviz_uj.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)

def szerviz_modosit(adat):
    valasz = requests.post(f"{API_URL}/szerviz_modosit.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)

def szerviz_torol(rekord_id):
    valasz = requests.post(f"{API_URL}/szerviz_torol.php", headers=HEADERS, json={"id": rekord_id}, timeout=20)
    return api_valasz(valasz)


def api_valasz(valasz):
    if valasz.status_code == 401:
        from root import ablak
        from login import kulcs_bekeres
        ablak.after_idle(kulcs_bekeres)
    try:
        valasz.raise_for_status()
    except requests.HTTPError:
        try:
            hiba = valasz.json().get("error")
        except (ValueError, AttributeError):
            hiba = None
        if hiba:
            raise Exception(hiba)
        raise
    return valasz.json()


def kulcs_ellenorzes(kulcs):
    return requests.get(f"{API_URL}/api_kulcs.php", headers={"X-API-Key": kulcs}, timeout=20)


def gepeladas_lekeres():
    valasz = requests.get(f"{API_URL}/gepeladas_lista.php", headers=HEADERS, timeout=20)
    return api_valasz(valasz)


def gepeladas_uj(adat):
    valasz = requests.post(f"{API_URL}/gepeladas_uj.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)


def gepeladas_modosit(adat):
    valasz = requests.post(f"{API_URL}/gepeladas_modosit.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)


def gepeladas_torol(rekord_id):
    valasz = requests.post(f"{API_URL}/gepeladas_torol.php", headers=HEADERS, json={"id": rekord_id}, timeout=20)
    return api_valasz(valasz)


def nyers_gep_lekeres():
    valasz = requests.get(f"{API_URL}/nyers_gep_lista.php", headers=HEADERS, timeout=20)
    return api_valasz(valasz)


def nyers_gep_uj(adat):
    valasz = requests.post(f"{API_URL}/nyers_gep_uj.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)


def nyers_gep_modosit(adat):
    valasz = requests.post(f"{API_URL}/nyers_gep_modosit.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)


def nyers_gep_torol(rekord_id):
    valasz = requests.post(f"{API_URL}/nyers_gep_torol.php", headers=HEADERS, json={"id": rekord_id}, timeout=20)
    return api_valasz(valasz)


def hitel_torol(rekord_id):
    valasz = requests.post(f"{API_URL}/hitel_torol.php", headers=HEADERS, json={"id": rekord_id}, timeout=20)
    return api_valasz(valasz)


def hitel_reszletek_lekeres():
    valasz = requests.get(f"{API_URL}/hitel_reszletek.php", headers=HEADERS, timeout=20)
    return api_valasz(valasz)


def hitel_reszletek_mentes(adat):
    valasz = requests.post(f"{API_URL}/hitel_reszletek.php", headers=HEADERS, json=adat, timeout=20)
    return api_valasz(valasz)

