
import ttkbootstrap as ttk
from datetime import datetime
from decimal import Decimal
from data_import import (szerviz, gepeladas, nyers_gepek, adatbazis_frissites,
                         gepeladas_adatbazis_frissites, nyers_gep_adatbazis_frissites)
from adat_seged import ar_ertek, datum_mentes, forint_szoveg


def penzugy_osszesites(szervizek, eladasok, ev="Összes", nyers=(), honap="Összes"):
    eredmeny = {"elvitt": Decimal("0"), "bent": Decimal("0"), "gepeladas": Decimal("0"),
        "nyers": Decimal("0"), "nyers_db": 0,
        "elvitt_db": 0, "bent_db": 0, "gepeladas_db": 0,
        "hianyzo_ar": 0, "hibas_datum": 0}
    honapok = ["Összes", "Január", "Február", "Március", "Április",
        "Május", "Június", "Július", "Augusztus", "Szeptember",
        "Október", "November", "December"]
    for forras, sorok in (("szerviz", szervizek), ("gepeladas", eladasok), ("nyers", nyers)):
        for sor in sorok:
            try:
                datum = datum_mentes(sor[1] if forras == "nyers" else sor[0])
            except ValueError:
                eredmeny["hibas_datum"] += 1
                if ev != "Összes" or honap != "Összes":
                    continue
                datum = ""
            if ev != "Összes" and datum[:4] != str(ev):
                continue
            if honap != "Összes" and datum[5:7] != f"{honapok.index(honap):02d}":
                continue
            if forras == "szerviz":
                mezo = "elvitt" if sor[7] == "ELVITTEK" else "bent"
                ar = sor[5]
            elif forras == "gepeladas":
                mezo = "gepeladas"
                ar = sor[3]
            else:
                mezo = "nyers"
                ar = sor[2]
            eredmeny[mezo + "_db"] += 1
            try:
                eredmeny[mezo] += ar_ertek(ar)
            except ValueError:
                eredmeny["hianyzo_ar"] += 1
    return eredmeny


def penzugy_felulet(penzugy_frame):
    elerheto = {"szerviz": False, "gepeladas": False, "nyers": False}

    def megjelenites(event=None):
        adatok = penzugy_osszesites(szerviz if elerheto["szerviz"] else [],
            gepeladas if elerheto["gepeladas"] else [], ev_lista.get(),
            nyers_gepek if elerheto["nyers"] else [], honap_lista.get())
        for mezo, felirat, forras in (("elvitt", elvitt_osszeg, "szerviz"),
                ("bent", bent_osszeg, "szerviz"), ("gepeladas", gepeladas_osszeg, "gepeladas"),
                ("nyers", nyers_osszeg, "nyers")):
            if elerheto[forras]:
                felirat.config(text=f"{forint_szoveg(adatok[mezo])} ({adatok[mezo + '_db']} db)")
            else:
                felirat.config(text="Nem elérhető")
        if elerheto["szerviz"] and elerheto["gepeladas"]:
            teljes_osszeg.config(text=forint_szoveg(adatok["elvitt"] + adatok["gepeladas"]))
        else:
            teljes_osszeg.config(text="Hiányos adatok")
        szoveg = ""
        if adatok["hianyzo_ar"]:
            szoveg += f"{adatok['hianyzo_ar']} tételnél nincs számmal megadott ár. "
        if adatok["hibas_datum"]:
            szoveg += f"{adatok['hibas_datum']} hibás dátumú tétel az Összes nézetben szerepel. "
        allapot.config(text=szoveg)

    def ev_valtas(event=None):
        if ev_lista.get() == "Összes":
            honap_lista.set("Összes")
            honap_lista.config(state="disabled")
        else:
            honap_lista.config(state="readonly")
        megjelenites()

    def frissites():
        hibak = []
        for nev, frissito in (("szerviz", adatbazis_frissites),
                ("gepeladas", gepeladas_adatbazis_frissites), ("nyers", nyers_gep_adatbazis_frissites)):
            try:
                frissito()
                elerheto[nev] = True
            except Exception as e:
                elerheto[nev] = False
                hibak.append(f"{nev}: {e}")
        evek = {str(datetime.now().year)}
        for nev, sorok in (("szerviz", szerviz), ("gepeladas", gepeladas), ("nyers", nyers_gepek)):
            if not elerheto[nev]:
                continue
            for sor in sorok:
                try:
                    evek.add(datum_mentes(sor[1] if nev == "nyers" else sor[0])[:4])
                except ValueError:
                    pass
        ev_lista["values"] = ["Összes"] + sorted(evek, reverse=True)
        hiba_szoveg.config(text="\n".join(hibak))
        megjelenites()

    felso_sav = ttk.Frame(penzugy_frame)
    felso_sav.pack(fill="x", padx=10, pady=10)
    ttk.Label(felso_sav, text="Év:").pack(side="left")
    ev_lista = ttk.Combobox(felso_sav, width=15, state="readonly", values=("Összes",))
    ev_lista.pack(side="left", padx=5)
    ev_lista.set("Összes")
    ev_lista.bind("<<ComboboxSelected>>", ev_valtas)
    ttk.Label(felso_sav, text="Hónap:").pack(side="left", padx=(15, 0))
    honap_lista = ttk.Combobox(felso_sav, width=15, state="disabled",
        values=("Összes", "Január", "Február", "Március", "Április",
                "Május", "Június", "Július", "Augusztus", "Szeptember",
                "Október", "November", "December"))
    honap_lista.pack(side="left", padx=5)
    honap_lista.set("Összes")
    honap_lista.bind("<<ComboboxSelected>>", megjelenites)
    ttk.Button(felso_sav, text="🔄Frissítés", command=frissites).pack(side="right", padx=5)
    osszesito = ttk.Frame(penzugy_frame)
    osszesito.pack(anchor="w", padx=10, pady=10)
    feliratok = []
    for i, nev in enumerate(("Elvitt szervizek rögzített ára:", "Bent lévő gépek rögzített ára:",
            "Gépeladások értéke:", "Elvitt szervizek és gépeladások összesen:", "Nyers gépek rögzített ára:")):
        ttk.Label(osszesito, text=nev).grid(row=i, column=0, sticky="w", pady=5, padx=(0, 20))
        felirat = ttk.Label(osszesito, text="—")
        felirat.grid(row=i, column=1, sticky="w", pady=5)
        feliratok.append(felirat)
    elvitt_osszeg, bent_osszeg, gepeladas_osszeg, teljes_osszeg, nyers_osszeg = feliratok
    allapot = ttk.Label(penzugy_frame, text="", justify="left", wraplength=700)
    allapot.pack(anchor="w", padx=10, pady=5)
    hiba_szoveg = ttk.Label(penzugy_frame, text="", justify="left", wraplength=700)
    hiba_szoveg.pack(anchor="w", padx=10, pady=5)
    return frissites
