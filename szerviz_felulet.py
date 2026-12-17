import ttkbootstrap as ttk
import uzenetablak as messagebox
from datetime import datetime
from root import ablak
from data_import import szerviz, adatbazis_frissites
from api_config import szerviz_uj, szerviz_modosit, szerviz_torol
from adat_seged import bent_levo_osszeg, forint_szoveg, ar_mentes


def szerviz_felulet(szerviz_frame, matrica_elokeszites, automatikus_nyomtatas):
    kezdolap_aktiv=True
    OSSZES_POLC = ["1","2","3","4","5","6","7","8","9","10","11","12","13","14","15","16","17","18","19","20","21","22","23","24","25","26","27","28","29","30","R1","R2","R3","R4","R5","R6","R7","R8","R9","Pult1", "Pult2", "Pult3","Hátul1", "Hátul2", "Hátul3"]

    def bent_levo_osszeg_frissites():
        osszeg, hianyzo = bent_levo_osszeg(szerviz)
        felirat = f"Bent lévő gépek összértéke: {forint_szoveg(osszeg)}"
        if hianyzo:
            felirat += f"  ({hianyzo} gépnél nincs számmal megadott ár)"
        osszeg_felirat.config(text=felirat)

    def szabad_polcok(kihagy_index=None):
        foglalt = []
        for i, sor in enumerate(szerviz):
            if i != kihagy_index and sor[6] != "":
                foglalt.append(sor[6])
        return [hely for hely in OSSZES_POLC if hely not in foglalt]

    def kereses():
            nonlocal kezdolap_aktiv
            kezdolap_aktiv = False
            keresett = kereso_mezo.get().strip().lower()
            tablazat.delete(*tablazat.get_children())
            if not keresett:
                return
            kimenet = []
            for sor in szerviz:
                azonosito = str(sor[1] or "").lower()
                nev = str(sor[3] or "").lower()
                telefon = str(sor[4] or "").lower()
                if azonosito.startswith(keresett) or nev.startswith(keresett) or telefon.startswith(keresett):
                    kimenet.append(sor)
            sorszam = 0
            for sor in kimenet:
                if sorszam % 2 == 0:
                    szin = "paros"
                else:
                    szin = "paratlan"
                megjelenitett_sor = sor.copy()
                megjelenitett_sor[5] = forint_szoveg(sor[5])
                tablazat.insert("", "end", iid=sor[11], values=megjelenitett_sor, tags=(szin,))
                sorszam += 1

    def tabla_frissites():
        nonlocal kezdolap_aktiv
        kezdolap_aktiv=True
        tablazat.delete(*tablazat.get_children())
        sorszam = 0
        for sor in szerviz:
            if sor[7] != "ELVITTEK":
                megjelenitett_sor = sor.copy()
                megjelenitett_sor[5] = forint_szoveg(sor[5])
                if sorszam % 2 == 0:
                    szin = "paros"
                else:
                    szin = "paratlan"
                tablazat.insert("", "end", iid=sor[11], values=megjelenitett_sor, tags=(szin,))
                sorszam += 1
        bent_levo_osszeg_frissites()

    def automatikus_frissites():
        if kezdolap_aktiv:
            try:
                adatbazis_frissites()
                tabla_frissites()
            except Exception as e:
                print("Automatikus adatbázis-frissítés sikertelen:", e)
        ablak.after(45000, automatikus_frissites)

    def kijeloles_torles(event):
        if tablazat.identify("region", event.x, event.y) != "cell":
            tablazat.selection_remove(tablazat.selection())

    def torles():
        kijelolt = tablazat.selection()
        if not kijelolt:
            return
        valasz = messagebox.askyesno(
            "Törlés megerősítése",
            "Biztosan törölni szeretnéd a kijelölt szervizt?\n\n"
            "Ez a művelet nem vonható vissza.")
        if not valasz:
            return
        db_id = kijelolt[0]
        try:
            eredmeny = szerviz_torol(db_id)
            if not eredmeny.get("ok"):
                raise Exception("Az adatbázis nem fogadta el a törlést.")
            adatbazis_frissites()
        except Exception as e:
            messagebox.showerror(
                "Adatbázis hiba", f"Nem sikerült törölni a szervizt!\n\n{e}")
            return
        tabla_frissites()

    def uj_szerviz():
        uj_szerviz_ablak = ttk.Toplevel(master=ablak)
        uj_szerviz_ablak.title("Szerviz hozzáadása")
        uj_szerviz_ablak.geometry("600x1000")
        datum = datetime.now().strftime("%Y-%m-%d")
        kijelolt = tablazat.selection()
        adatok = None
        index = None
        if kijelolt:
            for i, sor in enumerate(szerviz):
                if sor[11] == kijelolt[0]:
                    adatok = sor.copy()
                    index = i
                    break

        ttk.Label(uj_szerviz_ablak, text=f"Dátum: {datum}").pack()
        legnagyobb = 0
        for sor in szerviz:
            if sor[1].isdigit():
                if int(sor[1]) > legnagyobb:
                    legnagyobb = int(sor[1])
        uj_azonosito = str(legnagyobb + 1)

        ttk.Label(uj_szerviz_ablak, text="Szervizazonosító (automatikus):").pack()
        azonosito=ttk.Entry(uj_szerviz_ablak, width=40)
        azonosito.pack()
        if adatok:
            azonosito.insert(0, adatok[1])
        else:
            azonosito.insert(0, uj_azonosito)

        ttk.Label(uj_szerviz_ablak, text="Gép típusa").pack()
        tipus = ttk.Entry(uj_szerviz_ablak, width=40)
        tipus.pack()
        if adatok:
            tipus.insert(0, adatok[2])

        ttk.Label(uj_szerviz_ablak, text="Név").pack()
        nev = ttk.Entry(uj_szerviz_ablak, width=40)
        nev.pack()
        if adatok:
            nev.insert(0, adatok[3])

        ttk.Label(uj_szerviz_ablak, text="Telefon").pack()
        telefon = ttk.Entry(uj_szerviz_ablak, width=40)
        telefon.pack()
        if adatok:
            telefon.insert(0, adatok[4])

        ttk.Label(uj_szerviz_ablak, text="E-mail").pack()
        email = ttk.Entry(uj_szerviz_ablak, width=40)
        email.pack()

        ttk.Label(uj_szerviz_ablak, text="Ár").pack()
        ar = ttk.Entry(uj_szerviz_ablak, width=40)
        ar.pack()

        ttk.Label(uj_szerviz_ablak, text="Polchely").pack()
        polc = ttk.Combobox(uj_szerviz_ablak, width=37)
        polc["values"] = szabad_polcok(index)
        polc.pack()

        ttk.Label(uj_szerviz_ablak, text="Megjegyzés", font=("Space Grotesk", 13)).pack()
        megjegyzes = ttk.Text(uj_szerviz_ablak, width=30, height=5, font=("Space Grotesk", 11))
        megjegyzes.pack()

        ttk.Label(uj_szerviz_ablak, text="Információ", font=("Space Grotesk", 13)).pack()
        informacio = ttk.Text(uj_szerviz_ablak, width=30, height=5, font=("Space Grotesk", 11))
        informacio.pack()

        matrica_nyomtatas = ttk.BooleanVar(value=False)
        ttk.Checkbutton(uj_szerviz_ablak, text="Matrica nyomtatása", variable=matrica_nyomtatas).pack(pady=5)

        statusz='FOLYAMATBAN'

        def uj_mentes():
            try:
                ar_ertek = ar_mentes(ar.get())
            except ValueError as e:
                messagebox.showerror("Hibás ár", str(e))
                return
            azonosito_ertek = azonosito.get().strip()
            if azonosito_ertek == "köv":
                azonosito_ertek = uj_azonosito

            adat = {
                "datum": datum,
                "azonosito": azonosito_ertek,
                "tipus": tipus.get(),
                "nev": nev.get(),
                "telefon": telefon.get(),
                "ar": ar_ertek,
                "polchely": polc.get(),
                "statusz": statusz,
                "megjegyzes": megjegyzes.get("1.0", "end-1c"),
                "megjegyzes2": informacio.get("1.0", "end-1c"),
                "email": email.get().strip()
            }

            elokeszitett_matrica = None
            if matrica_nyomtatas.get():
                try:
                    elokeszitett_matrica = matrica_elokeszites(adat["azonosito"], "Szerviz")
                except Exception as e:
                    messagebox.showwarning("Matrica nyomtatása", str(e))
                    return

            try:
                eredmeny = szerviz_uj(adat)
                if not eredmeny.get("ok"):
                    raise Exception("Az adatbázis nem fogadta el az új szervizt.")
            except Exception as e:
                messagebox.showerror(
                    "Adatbázis hiba", f"Nem sikerült létrehozni a szervizt!\n\n{e}")
                return

            if elokeszitett_matrica is not None:
                automatikus_nyomtatas(elokeszitett_matrica)
            adatbazis_frissites()
            tabla_frissites()
            uj_szerviz_ablak.destroy()

        gombok = ttk.Frame(uj_szerviz_ablak)
        gombok.pack(pady=10)

        mentes_gomb = ttk.Button(gombok, text="Mentés", command=uj_mentes)
        mentes_gomb.pack(side="left", padx=10)

        megse_gomb = ttk.Button(gombok, text="Mégse", command=uj_szerviz_ablak.destroy)
        megse_gomb.pack(side="left", padx=10)

    def modositas():
        kijelolt = tablazat.selection()
        if not kijelolt:
            return
        db_id = kijelolt[0]
        adatok = None
        index = None
        for i, sor in enumerate(szerviz):
            if sor[11] == db_id:
                adatok = sor.copy()
                index = i
                break
        if adatok is None:
            return

        modositas_ablak = ttk.Toplevel(master=ablak)
        modositas_ablak.title("Szerviz módosítása")
        modositas_ablak.geometry("600x1000")

        ttk.Label(modositas_ablak, text=f"Dátum: {adatok[0]}").pack()
        ttk.Label(modositas_ablak, text=f"Azonosító: {adatok[1]}").pack()

        ttk.Label(modositas_ablak, text="Gép típusa").pack()
        tipus = ttk.Entry(modositas_ablak, width=40)
        tipus.pack()
        tipus.insert(0, adatok[2])

        ttk.Label(modositas_ablak, text="Név").pack()
        nev = ttk.Entry(modositas_ablak, width=40)
        nev.pack()
        nev.insert(0, adatok[3])

        ttk.Label(modositas_ablak, text="Telefon").pack()
        telefon = ttk.Entry(modositas_ablak, width=40)
        telefon.pack()
        telefon.insert(0, adatok[4])

        ttk.Label(modositas_ablak, text="E-mail").pack()
        email = ttk.Entry(modositas_ablak, width=40)
        email.pack()
        email.insert(0, adatok[10])

        ttk.Label(modositas_ablak, text="Ár").pack()
        ar = ttk.Entry(modositas_ablak, width=40)
        ar.pack()
        ar.insert(0, forint_szoveg(adatok[5]))

        ttk.Label(modositas_ablak, text="Polchely").pack()
        polc = ttk.Combobox(modositas_ablak, width=37)
        polc["values"] = szabad_polcok(index)
        polc.pack()
        polc.set(adatok[6])

        ttk.Label(modositas_ablak, text="Megjegyzés", font=("Space Grotesk", 13)).pack()
        megjegyzes = ttk.Text(modositas_ablak, width=30, height=5, font=("Space Grotesk", 11))
        megjegyzes.pack()
        megjegyzes.insert(1.0, adatok[8])

        ttk.Label(modositas_ablak, text="Információ", font=("Space Grotesk", 13)).pack()
        informacio = ttk.Text(modositas_ablak, width=30, height=5, font=("Space Grotesk", 11))
        informacio.pack()
        informacio.insert(1.0, adatok[9])

        statusz = ttk.StringVar(value=adatok[7])
        ttk.Label(modositas_ablak, text="Státusz", font=("Space Grotesk", 13)).pack()
        ttk.Radiobutton(modositas_ablak, text="FOLYAMATBAN", variable=statusz, value="FOLYAMATBAN", style="Statusz.TRadiobutton").pack()
        ttk.Radiobutton(modositas_ablak, text="KESZ", variable=statusz, value="KESZ", style="Statusz.TRadiobutton").pack()
        ttk.Radiobutton(modositas_ablak, text="ELVITTEK", variable=statusz, value="ELVITTEK", style="Statusz.TRadiobutton").pack()
        ttk.Radiobutton(modositas_ablak, text="IDŐPONT", variable=statusz, value="IDŐPONT", style="Statusz.TRadiobutton").pack()

        matrica_nyomtatas = ttk.BooleanVar(value=False)
        ttk.Checkbutton(modositas_ablak, text="Matrica nyomtatása", variable=matrica_nyomtatas).pack(pady=5)

        def mentes():
            try:
                ar_ertek = ar_mentes(ar.get())
            except ValueError as e:
                messagebox.showerror("Hibás ár", str(e))
                return
            elokeszitett_matrica = None
            if matrica_nyomtatas.get():
                try:
                    elokeszitett_matrica = matrica_elokeszites(adatok[1], "Szerviz")
                except Exception as e:
                    messagebox.showwarning("Matrica nyomtatása", str(e))
                    return
            uj_polc = polc.get()
            if statusz.get() == "ELVITTEK":
                uj_polc = "nincs"
            adat = {
                "id": db_id,
                "tipus": tipus.get(),
                "nev": nev.get(),
                "telefon": telefon.get(),
                "ar": ar_ertek,
                "polchely": uj_polc,
                "statusz": statusz.get(),
                "megjegyzes": megjegyzes.get("1.0", "end-1c"),
                "megjegyzes2": informacio.get("1.0", "end-1c"),
                "email": email.get().strip()
            }
            try:
                eredmeny = szerviz_modosit(adat)
                if not eredmeny.get("ok"):
                    raise Exception("Az adatbázis nem fogadta el a módosítást.")
                if elokeszitett_matrica is not None:
                    automatikus_nyomtatas(elokeszitett_matrica)
                adatbazis_frissites()
            except Exception as e:
                messagebox.showerror("Adatbázis hiba", f"Nem sikerült módosítani a szervizt!\n\n{e}")
                return
            tabla_frissites()
            modositas_ablak.destroy()

        gombok = ttk.Frame(modositas_ablak)
        gombok.pack(pady=10)
        mentes_gomb = ttk.Button(gombok, text="Mentés", command=mentes)
        mentes_gomb.pack(side="left", padx=10)

        megse_gomb = ttk.Button(gombok, text="Mégse", command=modositas_ablak.destroy)
        megse_gomb.pack(side="left", padx=10)
    felso_sav = ttk.Frame(szerviz_frame)
    felso_sav.pack(fill="x", padx=10, pady=10)

    ttk.Label(felso_sav, text="Keresés:").pack(side="left")
    kereso_mezo = ttk.Entry(felso_sav, width=30)
    kereso_mezo.pack(side="left", padx=1)
    kereso_mezo.bind("<Return>", lambda event: kereses())

    kezdolap_gomb = ttk.Button(felso_sav, text="🏠Kezdőlap", command=tabla_frissites)
    kezdolap_gomb.pack(side="right", padx=0)

    kereses_gomb = ttk.Button(felso_sav, text="🔍Keresés", command=kereses)
    kereses_gomb.pack(side="left", padx=5)

    torles_gomb = ttk.Button(felso_sav, text="❌Törlés", command=torles)
    torles_gomb.pack(side="right", padx=5)

    modositas_gomb = ttk.Button(felso_sav, text="✏️Módosítás", command=modositas)
    modositas_gomb.pack(side="right", padx=5)

    ujszerviz_gomb = ttk.Button(felso_sav, text="➕Hozzáadás", command=uj_szerviz)
    ujszerviz_gomb.pack(side="right", padx=5)

    osszeg_felirat = ttk.Label(szerviz_frame, text="", font=("Space Grotesk", 13, "bold"))
    osszeg_felirat.pack(anchor="w", padx=10, pady=(0, 5))

    tablazat = ttk.Treeview(
        szerviz_frame,
        columns=("datum", "azonosito", "tipus", "nev", "telefon", "ar", "polchely", "statusz", "megjegyzes", "megjegyzes2", "email", "id"),
        displaycolumns=("datum", "azonosito", "tipus", "nev", "telefon", "ar", "polchely", "statusz"),
        show="headings")

    style = ttk.Style()
    style.map("Treeview",
              background=[("selected", "#d8220e")],
              foreground=[("selected", "white")])   

    tablazat.tag_configure("paros", background="#c5c1c1")
    tablazat.tag_configure("paratlan", background="#F1EDED")

    tablazat.heading("datum", text="Dátum", anchor="w")
    tablazat.heading("azonosito", text="Azonosító", anchor="w")
    tablazat.heading("tipus", text="Típus", anchor="w")
    tablazat.heading("nev", text="Név", anchor="w")
    tablazat.heading("telefon", text="Telefon", anchor="w")
    tablazat.heading("ar", text="Ár", anchor="w")
    tablazat.heading("polchely", text="Polchely", anchor="w")
    tablazat.heading("statusz", text="Státusz", anchor="w")

    tablazat.column("datum", width=120)
    tablazat.column("azonosito", width=60)
    tablazat.column("tipus", width=120)
    tablazat.column("nev", width=180)
    tablazat.column("telefon", width=110)
    tablazat.column("ar", width=80)
    tablazat.column("polchely", width=60)
    tablazat.column("statusz", width=110)

    also_sav = ttk.Frame(szerviz_frame)
    also_sav.pack(side="bottom", fill="x", padx=10, pady=10)

    megjegyzes_doboz = ttk.Frame(also_sav)
    megjegyzes_doboz.pack(side="left", fill="both", expand=True, padx=(0, 5))
    ttk.Label(megjegyzes_doboz, text="Megjegyzés:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    megjegyzes_szoveg = ttk.Text(megjegyzes_doboz, height=5, width=50, font=("Space Grotesk", 11))
    megjegyzes_szoveg.pack(fill="both", expand=True, pady=10)

    informacio_doboz = ttk.Frame(also_sav)
    informacio_doboz.pack(side="right", fill="both", expand=True, padx=(5, 0))
    ttk.Label(informacio_doboz, text="Információ:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    informacio_szoveg = ttk.Text(informacio_doboz, height=5, width=50, font=("Space Grotesk", 11))
    informacio_szoveg.pack(fill="both", expand=True, pady=10)

    tablazat.pack(fill="both", expand=True, padx=10, pady=(0, 5))

    def megjegyzések_frissitese(event=None):
        kijelolt = tablazat.selection()

        megjegyzes_szoveg.config(state="normal")
        informacio_szoveg.config(state="normal")

        megjegyzes_szoveg.delete("1.0", "end")
        informacio_szoveg.delete("1.0", "end")

        if kijelolt:
            values = tablazat.item(kijelolt[0])["values"]
            if len(values) >= 10:
                m_szoveg = str(values[8]) if values[8] is not None else ""
                i_szoveg = str(values[9]) if values[9] is not None else ""

                megjegyzes_szoveg.insert("1.0", m_szoveg)
                informacio_szoveg.insert("1.0", i_szoveg)

        megjegyzes_szoveg.config(state="disabled")
        informacio_szoveg.config(state="disabled")

    def modositott_kijeloles_torles(event):
        kijeloles_torles(event)
        megjegyzések_frissitese()

    tablazat.bind("<<TreeviewSelect>>", megjegyzések_frissitese)
    tablazat.bind("<Button-1>", modositott_kijeloles_torles, add="+")
    tablazat.bind("<Double-1>", lambda event: modositas())

    ablak.after(45000, automatikus_frissites)
    return tabla_frissites
