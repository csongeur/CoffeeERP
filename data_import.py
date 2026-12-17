from api_config import (szerviz_lekeres, gepeladas_lekeres,
                        hitel_reszletek_lekeres, nyers_gep_lekeres)

szerviz = []

def adatbazis_frissites():
    adatok = szerviz_lekeres()
    szerviz.clear()
    for sor in adatok:
        szerviz.append([
            str(sor["datum"] or ""),
            str(sor["azonosito"] or ""),
            str(sor["tipus"] or ""),
            str(sor["nev"] or ""),
            str(sor["telefon"] or ""),
            str(sor["ar"] if sor["ar"] is not None else ""),
            str(sor["polchely"] or ""),
            str(sor["statusz"] or ""),
            str(sor["megjegyzes"] or ""),
            str(sor["megjegyzes2"] or ""),
            str(sor["email"] or ""),
            str(sor["id"])
        ])
if __name__ == "__main__":
    adatbazis_frissites()


gepeladas = []
hitelek = []
nyers_gepek = []


def gepeladas_adatbazis_frissites():
    adatok = gepeladas_lekeres()
    uj_lista = []
    for sor in adatok:
        uj_lista.append([
            str(sor["datum"] or ""),
            str(sor["sorszam"] or ""),
            str(sor["tipus"] or ""),
            str(sor["ar"] if sor["ar"] is not None else ""),
            str(sor["megjegyzes"] or ""),
            str(sor["id"]),
            str(sor.get("email") or ""),
            str(sor.get("nev") or "")
        ])
    gepeladas.clear()
    gepeladas.extend(uj_lista)


def hitel_adatbazis_frissites():
    adatok = hitel_reszletek_lekeres()
    uj_lista = []

    for sor in adatok:
        uj_lista.append([
            str(sor["partner"] or ""),
            str(sor["osszeg"] if sor["osszeg"] is not None else ""),
            str(sor["id"]),
            str(sor.get("aru") or ""),
            str(sor.get("email") or ""),
            str(sor.get("adoszam") or ""),
            str(sor["arak"] if sor.get("arak") is not None else (sor["osszeg"] if sor.get("osszeg") is not None else "")),
            str(sor["hitelezett_termekek"] if sor.get("hitelezett_termekek") is not None else (sor.get("aru") or "")),
            int(sor.get("verzio") or 1)
        ])
    hitelek.clear()
    hitelek.extend(uj_lista)


def nyers_gep_adatbazis_frissites():
    adatok = nyers_gep_lekeres()
    uj_lista = []
    for sor in adatok:
        uj_lista.append([
            str(sor["tipus"] or ""),
            str(sor["datum"] or ""),
            str(sor["ar"] if sor["ar"] is not None else ""),
            str(sor["megjegyzes"] or ""),
            str(sor["id"])
        ])
    nyers_gepek.clear()
    nyers_gepek.extend(uj_lista)

