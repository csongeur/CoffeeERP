import ttkbootstrap as ttk
import uzenetablak as messagebox
from datetime import datetime
from root import ablak
from data_import import gepeladas, gepeladas_adatbazis_frissites
from api_config import gepeladas_uj, gepeladas_modosit, gepeladas_torol
from adat_seged import forint_szoveg, datum_mentes, ar_mentes, email_mentes


def gepeladas_felulet(gepeladas_frame, matrica_elokeszites, automatikus_nyomtatas):
    def gepeladas_tabla_frissites(keresett=""):
        gepeladas_tabla.delete(*gepeladas_tabla.get_children())
        sorszam = 0
        for sor in gepeladas:
            if keresett and not sor[1].lower().startswith(keresett):
                continue
            megjelenitett_sor = sor.copy()
            megjelenitett_sor[3] = forint_szoveg(sor[3])
            if sorszam % 2 == 0:
                szin = "paros"
            else:
                szin = "paratlan"
            gepeladas_tabla.insert("", "end", iid=sor[5], values=megjelenitett_sor, tags=(szin,))
            sorszam += 1

    def gepeladas_frissites():
        try:
            gepeladas_adatbazis_frissites()
            gepeladas_tabla_frissites(ge_kereso_mezo.get().strip().lower())
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", f"Nem sikerült frissíteni a gépeladásokat!\n\n{e}")

    def gepeladas_kereses():
        keresett = ge_kereso_mezo.get().strip().lower()
        gepeladas_tabla_frissites(keresett)

    def gepeladas_kezdolap():
        ge_kereso_mezo.delete(0, "end")
        gepeladas_frissites()

    def reszletek_frissitese(event=None):
        kijelolt = gepeladas_tabla.selection()
        megjegyzes_szoveg.config(state="normal")
        vevo_szoveg.config(state="normal")
        megjegyzes_szoveg.delete("1.0", "end")
        vevo_szoveg.delete("1.0", "end")

        if kijelolt:
            sor = gepeladas_tabla.set(kijelolt[0])
            megjegyzes_szoveg.insert("1.0", sor["megjegyzes"])
            if sor["nev"]:
                vevo_szoveg.insert("end", f"Név: {sor['nev']}\n")
            if sor["email"]:
                vevo_szoveg.insert("end", f"E-mail: {sor['email']}")

        megjegyzes_szoveg.config(state="disabled")
        vevo_szoveg.config(state="disabled")

    def kijeloles_torles(event):
        if gepeladas_tabla.identify("region", event.x, event.y) != "cell":
            gepeladas_tabla.selection_remove(gepeladas_tabla.selection())

    def gepeladas_adatlap(db_id=None):
        adatok = None
        if db_id is not None:
            for sor in gepeladas:
                if sor[5] == db_id:
                    adatok = sor
                    break
            if adatok is None:
                return

        gepeladas_ablak = ttk.Toplevel(master=ablak)
        gepeladas_ablak.title("Gépeladás módosítása" if adatok else "Gépeladás hozzáadása")
        gepeladas_ablak.geometry("600x750")

        ttk.Label(gepeladas_ablak, text="Dátum (ÉÉÉÉ-HH-NN)").pack()
        datum = ttk.Entry(gepeladas_ablak, width=40)
        datum.pack()
        datum.insert(0, adatok[0] if adatok else datetime.now().strftime("%Y-%m-%d"))

        legnagyobb = 0
        for sor in gepeladas:
            if sor[1].isdigit() and int(sor[1]) > legnagyobb:
                legnagyobb = int(sor[1])
        ttk.Label(gepeladas_ablak, text="Sorszám").pack()
        sorszam = ttk.Entry(gepeladas_ablak, width=40)
        sorszam.pack()
        sorszam.insert(0, adatok[1] if adatok else str(legnagyobb + 1))

        ttk.Label(gepeladas_ablak, text="Gép típusa").pack()
        tipus = ttk.Entry(gepeladas_ablak, width=40)
        tipus.pack()
        if adatok:
            tipus.insert(0, adatok[2])

        ttk.Label(gepeladas_ablak, text="Ár (Ft)").pack()
        ar = ttk.Entry(gepeladas_ablak, width=40)
        ar.pack()
        if adatok:
            ar.insert(0, forint_szoveg(adatok[3]))

        ttk.Label(gepeladas_ablak, text="Megjegyzés", font=("Space Grotesk", 13)).pack()
        megjegyzes = ttk.Text(gepeladas_ablak, width=40, height=6, font=("Space Grotesk", 11))
        megjegyzes.pack()
        if adatok:
            megjegyzes.insert("1.0", adatok[4])

        ttk.Label(gepeladas_ablak, text="E-mail").pack()
        email = ttk.Entry(gepeladas_ablak, width=40)
        email.pack()
        if adatok:
            email.insert(0, adatok[6])

        ttk.Label(gepeladas_ablak, text="Név").pack()
        nev = ttk.Entry(gepeladas_ablak, width=40)
        nev.pack()
        if adatok:
            nev.insert(0, adatok[7])

        utasitas_kuldes = ttk.BooleanVar(value=False)
        ttk.Checkbutton(gepeladas_ablak, text="Használati utasítás kiküldése",
                       variable=utasitas_kuldes).pack(pady=10)

        matrica_nyomtatas = ttk.BooleanVar(value=False)
        if db_id is None:
            ttk.Checkbutton(gepeladas_ablak, text="Matrica nyomtatása", variable=matrica_nyomtatas).pack(pady=5)

        def mentes():
            try:
                sorszam_ertek = sorszam.get().strip()
                if not sorszam_ertek.isascii() or not sorszam_ertek.isdigit() or len(sorszam_ertek) > 100 or int(sorszam_ertek) < 1:
                    raise ValueError("A sorszám pozitív egész szám legyen.")
                if not tipus.get().strip():
                    raise ValueError("Add meg az eladott termék nevét.")
                if not ar.get().strip():
                    raise ValueError("Add meg az árat.")
                adat = {
                    "datum": datum_mentes(datum.get()),
                    "sorszam": sorszam_ertek,
                    "tipus": tipus.get().strip(),
                    "ar": ar_mentes(ar.get()),
                    "megjegyzes": megjegyzes.get("1.0", "end-1c"),
                    "email": email_mentes(email.get(), utasitas_kuldes.get()),
                    "nev": nev.get().strip(),
                    "utasitas_kuldes": utasitas_kuldes.get()
                }
            except ValueError as e:
                messagebox.showerror("Hibás adat", str(e))
                return
            elokeszitett_matrica = None
            if db_id is None and matrica_nyomtatas.get():
                try:
                    elokeszitett_matrica = matrica_elokeszites(adat["sorszam"], "Gépeladás")
                except Exception as e:
                    messagebox.showwarning("Matrica nyomtatása", str(e))
                    return
            try:
                if db_id is None:
                    eredmeny = gepeladas_uj(adat)
                else:
                    adat["id"] = db_id
                    eredmeny = gepeladas_modosit(adat)
                if not eredmeny.get("ok"):
                    raise Exception("Az adatbázis nem fogadta el a mentést.")
            except Exception as e:
                messagebox.showerror("Adatbázis hiba", f"Nem sikerült menteni a gépeladást!\n\n{e}")
                return
            if elokeszitett_matrica is not None:
                automatikus_nyomtatas(elokeszitett_matrica)
            gepeladas_ablak.destroy()
            gepeladas_frissites()
            if adat["utasitas_kuldes"]:
                if eredmeny.get("email_allapot") == "atadva":
                    messagebox.showinfo("Mentés sikerült", "A gépeladás elmentve.\n\n"
                                        "A levelezőrendszer átvette a használati utasításról szóló levelet küldésre.\n\n"
                                        f"Címzett: {adat['email']}")
                else:
                    uzenet = eredmeny.get("email_uzenet") or "A szerver nem igazolta vissza a levél küldését."
                    messagebox.showwarning("A gépeladás elmentve", "A gépeladás mentése sikerült, de az e-mail küldése nem igazolt.\n\n"
                                           f"{uzenet}\n\n"
                                           "A Módosítás ablakban ismét kérhető a küldés.")

        gombok = ttk.Frame(gepeladas_ablak)
        gombok.pack(pady=10)
        ttk.Button(gombok, text="Mentés", command=mentes).pack(side="left", padx=10)
        ttk.Button(gombok, text="Mégse", command=gepeladas_ablak.destroy).pack(side="left", padx=10)

    def uj_gepeladas_ablak():
        gepeladas_adatlap()

    def gepeladas_modositas():
        kijelolt = gepeladas_tabla.selection()
        if kijelolt:
            gepeladas_adatlap(kijelolt[0])

    def gepeladas_torles():
        kijelolt = gepeladas_tabla.selection()
        if not kijelolt:
            return
        if not messagebox.askyesno("Törlés megerősítése", "Biztosan törölni szeretnéd a kijelölt gépeladást?\n\nEz a művelet nem vonható vissza."):
            return
        try:
            eredmeny = gepeladas_torol(kijelolt[0])
            if not eredmeny.get("ok"):
                raise Exception("Az adatbázis nem fogadta el a törlést.")
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", f"Nem sikerült törölni a gépeladást!\n\n{e}")
            return
        gepeladas_frissites()

    gepeladas_felso = ttk.Frame(gepeladas_frame)
    gepeladas_felso.pack(fill="x", padx=10, pady=10)

    ttk.Label(gepeladas_felso, text="Sorszám:").pack(side="left")
    ge_kereso_mezo = ttk.Entry(gepeladas_felso, width=12)
    ge_kereso_mezo.pack(side="left", padx=1)
    ge_kereso_mezo.bind("<Return>", lambda event: gepeladas_kereses())

    ge_kereses_gomb = ttk.Button(gepeladas_felso, text="🔍Keresés", command=gepeladas_kereses)
    ge_kereses_gomb.pack(side="left", padx=5)
    ge_kezdolap_gomb = ttk.Button(gepeladas_felso, text="🏠Kezdőlap", command=gepeladas_kezdolap)
    ge_kezdolap_gomb.pack(side="right", padx=0)
    ge_torles_gomb = ttk.Button(gepeladas_felso, text="❌Törlés", command=gepeladas_torles)
    ge_torles_gomb.pack(side="right", padx=5)
    ge_modositas_gomb = ttk.Button(gepeladas_felso, text="✏️Módosítás", command=gepeladas_modositas)
    ge_modositas_gomb.pack(side="right", padx=5)
    ge_uj_gomb = ttk.Button(gepeladas_felso, text="➕Hozzáadás", command=uj_gepeladas_ablak)
    ge_uj_gomb.pack(side="right", padx=5)

    gepeladas_tabla = ttk.Treeview(
        gepeladas_frame,
        columns=("datum", "sorszam", "tipus", "ar", "megjegyzes", "id", "email", "nev"),
        displaycolumns=("datum", "sorszam", "tipus", "nev", "ar"),
        show="headings", selectmode="browse")
    gepeladas_tabla.heading("datum", text="Dátum", anchor="w")
    gepeladas_tabla.heading("sorszam", text="Sorszám", anchor="w")
    gepeladas_tabla.heading("tipus", text="Típus", anchor="w")
    gepeladas_tabla.heading("nev", text="Név", anchor="w")
    gepeladas_tabla.heading("ar", text="Ár", anchor="w")
    gepeladas_tabla.column("datum", width=120)
    gepeladas_tabla.column("sorszam", width=80)
    gepeladas_tabla.column("tipus", width=170)
    gepeladas_tabla.column("nev", width=200)
    gepeladas_tabla.column("ar", width=120)
    gepeladas_tabla.tag_configure("paros", background="#c5c1c1")
    gepeladas_tabla.tag_configure("paratlan", background="#F1EDED")

    also_sav = ttk.Frame(gepeladas_frame)
    also_sav.pack(side="bottom", fill="x", padx=10, pady=10)
    also_sav.columnconfigure((0, 1), weight=1, uniform="doboz")

    megjegyzes_doboz = ttk.Frame(also_sav)
    megjegyzes_doboz.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    ttk.Label(megjegyzes_doboz, text="Megjegyzés:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    megjegyzes_szoveg = ttk.Text(megjegyzes_doboz, height=5, width=1, wrap="word", state="disabled", font=("Space Grotesk", 11))
    megjegyzes_szoveg.pack(fill="both", expand=True, pady=10)

    vevo_doboz = ttk.Frame(also_sav)
    vevo_doboz.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    ttk.Label(vevo_doboz, text="Vevő adatai:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    vevo_szoveg = ttk.Text(vevo_doboz, height=5, width=1, wrap="word", state="disabled", font=("Space Grotesk", 11))
    vevo_szoveg.pack(fill="both", expand=True, pady=10)

    ge_gorgeto = ttk.Scrollbar(gepeladas_frame, orient="vertical", command=gepeladas_tabla.yview)
    ge_gorgeto.pack(side="right", fill="y")
    gepeladas_tabla.configure(yscrollcommand=ge_gorgeto.set)
    gepeladas_tabla.pack(fill="both", expand=True, padx=10, pady=(0, 5))
    gepeladas_tabla.bind("<<TreeviewSelect>>", reszletek_frissitese)
    gepeladas_tabla.bind("<Button-1>", kijeloles_torles, add="+")
    gepeladas_tabla.bind("<Double-1>", lambda event: gepeladas_modositas())


    return gepeladas_frissites
