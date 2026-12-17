import ttkbootstrap as ttk
import uzenetablak as messagebox
from root import ablak
from data_import import hitelek, hitel_adatbazis_frissites
from api_config import hitel_reszletek_mentes, hitel_torol
from adat_seged import email_mentes, arak_mentes, arak_szoveg


def hitelek_felulet(hitelek_frame):
    kijelolt_id = ""
    eredeti_arak = ""
    eredeti_termekek = ""

    def kijelolt_sor():
        for sor in hitelek:
            if sor[2] == kijelolt_id:
                return sor

    def van_valtozas():
        return bool(kijelolt_id) and (
            arak_doboz_szoveg.get("1.0", "end-1c") != eredeti_arak or
            termekek_szoveg.get("1.0", "end-1c") != eredeti_termekek)

    def szovegek_mentes():
        nonlocal eredeti_arak, eredeti_termekek
        sor = kijelolt_sor()
        if sor is None:
            return False
        try:
            arak = arak_mentes(arak_doboz_szoveg.get("1.0", "end-1c"))
        except ValueError as e:
            messagebox.showerror("Hibás ár", str(e))
            return False
        termekek = termekek_szoveg.get("1.0", "end-1c")
        if len(arak.encode("utf-8")) > 65535 or len(termekek.encode("utf-8")) > 65535:
            messagebox.showerror("Mentési hiba", "Túl hosszú a szöveg. Rövidítsd le az árakat vagy a termékek leírását.")
            return False
        try:
            valasz = hitel_reszletek_mentes({"id": sor[2], "arak": arak,
                "hitelezett_termekek": termekek, "eredeti_verzio": sor[8]})
            if not isinstance(valasz, dict) or valasz.get("ok") is not True:
                raise Exception("A szerver nem igazolta a mentést.")
            verzio = int(valasz["verzio"])
        except Exception as e:
            messagebox.showerror("Mentési hiba", f"Nem sikerült menteni! A beírt szöveg megmaradt.\n\n{e}")
            return False
        sor[6] = arak
        sor[7] = termekek
        sor[8] = verzio
        eredeti_arak = arak_szoveg(arak)
        eredeti_termekek = termekek
        arak_doboz_szoveg.delete("1.0", "end")
        arak_doboz_szoveg.insert("1.0", eredeti_arak)
        mentes_allapot.config(text="Árak és hitelezett termékek elmentve.")
        return True

    def valtas_ellenorzes():
        if not van_valtozas():
            return True
        valasz = messagebox.askyesnocancel("Hitelek mentése", "Elmented a módosított árakat és hitelezett termékeket?\n\nIgen: mentés, Nem: elvetés, Mégse: vissza a szerkesztéshez.")
        if valasz is None:
            return False
        if valasz:
            return szovegek_mentes()
        szovegek_betoltese(kijelolt_id)
        return True

    def szovegek_betoltese(azonosito):
        nonlocal kijelolt_id, eredeti_arak, eredeti_termekek
        kijelolt_id = azonosito
        eredeti_arak = ""
        eredeti_termekek = ""
        arak_doboz_szoveg.config(state="normal")
        termekek_szoveg.config(state="normal")
        arak_doboz_szoveg.delete("1.0", "end")
        termekek_szoveg.delete("1.0", "end")
        sor = kijelolt_sor()
        if sor is not None:
            eredeti_arak = arak_szoveg(sor[6])
            eredeti_termekek = sor[7]
            arak_doboz_szoveg.insert("1.0", eredeti_arak)
            termekek_szoveg.insert("1.0", eredeti_termekek)
            mentes_gomb.config(state="normal")
            mentes_allapot.config(text=f"Kijelölt partner: {sor[0]}")
        else:
            arak_doboz_szoveg.config(state="disabled")
            termekek_szoveg.config(state="disabled")
            mentes_gomb.config(state="disabled")
            mentes_allapot.config(text="Válassz ki egy partnert a táblázatban.")

    def kijeloles_valtozas(event=None):
        kijeloles = hitel_tabla.selection()
        uj_id = kijeloles[0] if kijeloles else ""
        if uj_id == kijelolt_id:
            return
        if not valtas_ellenorzes():
            if kijelolt_id in hitel_tabla.get_children():
                hitel_tabla.selection_set(kijelolt_id)
            return
        szovegek_betoltese(uj_id)

    def hitel_tabla_frissites():
        hitel_tabla.delete(*hitel_tabla.get_children())
        sorszam = 0
        for sor in hitelek:
            if sorszam % 2 == 0:
                szin = "paros"
            else:
                szin = "paratlan"
            hitel_tabla.insert("", "end", iid=sor[2], values=(sor[0], sor[4], sor[5]), tags=(szin,))
            sorszam += 1
        szovegek_betoltese("")

    def hitel_frissites():
        if not valtas_ellenorzes():
            return
        try:
            hitel_adatbazis_frissites()
            hitel_tabla_frissites()
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", f"Nem sikerült frissíteni a hiteleket!\n\n{e}")

    def hitel_adatlap(db_id=None):
        if not valtas_ellenorzes():
            return
        adatok = None
        if db_id is not None:
            for sor in hitelek:
                if sor[2] == db_id:
                    adatok = list(sor)
                    break
            if adatok is None:
                return
        hitel_ablak = ttk.Toplevel(master=ablak)
        hitel_ablak.title("Hitel módosítása" if adatok else "Hitel hozzáadása")
        hitel_ablak.geometry("500x600")
        ttk.Label(hitel_ablak, text="Partner").pack()
        partner = ttk.Entry(hitel_ablak, width=40)
        partner.pack()
        ttk.Label(hitel_ablak, text="E-mail cím").pack()
        email = ttk.Entry(hitel_ablak, width=40)
        email.pack()
        ttk.Label(hitel_ablak, text="Adószám").pack()
        adoszam = ttk.Entry(hitel_ablak, width=40)
        adoszam.pack()
        ttk.Label(hitel_ablak, text="Ár").pack()
        arak = ttk.Text(hitel_ablak, height=3, width=40)
        arak.pack()
        ttk.Label(hitel_ablak, text="Hitelezett termékek").pack()
        termekek = ttk.Text(hitel_ablak, height=3, width=40)
        termekek.pack()
        if adatok:
            partner.insert(0, adatok[0])
            email.insert(0, adatok[4])
            adoszam.insert(0, adatok[5])
            arak.insert("1.0", arak_szoveg(adatok[6]))
            termekek.insert("1.0", adatok[7])

        def mentes():
            try:
                if not partner.get().strip():
                    raise ValueError("Add meg a partner nevét.")
                if len(partner.get().strip()) > 255 or len(adoszam.get().strip()) > 50:
                    raise ValueError("A partner neve legfeljebb 255, az adószám legfeljebb 50 karakter lehet.")
                adat = {"partner": partner.get().strip(), "email": email_mentes(email.get()),
                    "adoszam": adoszam.get().strip(),
                    "arak": arak_mentes(arak.get("1.0", "end-1c")),
                    "hitelezett_termekek": termekek.get("1.0", "end-1c")}
                if len(adat["arak"].encode("utf-8")) > 65535 or len(adat["hitelezett_termekek"].encode("utf-8")) > 65535:
                    raise ValueError("Túl hosszú a szöveg. Rövidítsd le az árakat vagy a termékek leírását.")
                if adatok:
                    adat["id"] = db_id
                    adat["eredeti_verzio"] = adatok[8]
            except ValueError as e:
                messagebox.showerror("Hibás adat", str(e))
                return
            try:
                eredmeny = hitel_reszletek_mentes(adat)
                if not isinstance(eredmeny, dict) or eredmeny.get("ok") is not True:
                    raise Exception("Az adatbázis nem fogadta el a mentést.")
            except Exception as e:
                messagebox.showerror("Adatbázis hiba", f"Nem sikerült menteni a hitelt!\n\n{e}")
                return
            hitel_ablak.destroy()
            hitel_frissites()

        gombok = ttk.Frame(hitel_ablak)
        gombok.pack(pady=20)
        ttk.Button(gombok, text="Mentés", command=mentes).pack(side="left", padx=10)
        ttk.Button(gombok, text="Mégse", command=hitel_ablak.destroy).pack(side="left", padx=10)

    def uj_hitel_ablak():
        hitel_adatlap()

    def hitel_modositas():
        kijelolt = hitel_tabla.selection()
        if kijelolt:
            hitel_adatlap(kijelolt[0])

    def hitel_torles():
        kijelolt = hitel_tabla.selection()
        if not kijelolt:
            return
        if not valtas_ellenorzes():
            return
        if not messagebox.askyesno("Törlés megerősítése", "Biztosan törölni szeretnéd a kijelölt hitelt?\n\nA bejegyzés az adatbázisból is végleg törlődik."):
            return
        try:
            eredmeny = hitel_torol(kijelolt[0])
            if not eredmeny.get("ok"):
                raise Exception("Az adatbázis nem fogadta el a törlést.")
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", f"Nem sikerült törölni a hitelt!\n\n{e}")
            return
        szovegek_betoltese("")
        hitel_frissites()

    hitel_felso = ttk.Frame(hitelek_frame)
    hitel_felso.pack(fill="x", padx=10, pady=10)
    ttk.Label(hitel_felso, text="Partneri tartozások", font=("Space Grotesk", 14, "bold")).pack(side="left")
    ttk.Button(hitel_felso, text="🔄Frissítés", command=hitel_frissites).pack(side="right", padx=5)
    ttk.Button(hitel_felso, text="❌Törlés", command=hitel_torles).pack(side="right", padx=5)
    ttk.Button(hitel_felso, text="✏️Módosítás", command=hitel_modositas).pack(side="right", padx=5)
    ttk.Button(hitel_felso, text="➕Hozzáadás", command=uj_hitel_ablak).pack(side="right", padx=5)

    also_sav = ttk.Frame(hitelek_frame)
    also_sav.pack(side="bottom", fill="x", padx=10, pady=10)
    gomb_sav = ttk.Frame(also_sav)
    gomb_sav.pack(side="bottom", fill="x")
    mentes_allapot = ttk.Label(gomb_sav, text="Válassz ki egy partnert a táblázatban.")
    mentes_allapot.pack(side="left")
    mentes_gomb = ttk.Button(gomb_sav, text="Mentés", command=szovegek_mentes, state="disabled")
    mentes_gomb.pack(side="right")
    arak_doboz = ttk.Frame(also_sav)
    arak_doboz.pack(side="left", fill="both", expand=True, padx=(0, 5))
    ttk.Label(arak_doboz, text="Árak:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    arak_doboz_szoveg = ttk.Text(arak_doboz, height=5, width=50, font=("Space Grotesk", 11), state="disabled")
    arak_doboz_szoveg.pack(fill="both", expand=True, pady=10)
    termekek_doboz = ttk.Frame(also_sav)
    termekek_doboz.pack(side="right", fill="both", expand=True, padx=(5, 0))
    ttk.Label(termekek_doboz, text="Hitelezett termékek:", font=("Space Grotesk", 12, "bold")).pack(anchor="w")
    termekek_szoveg = ttk.Text(termekek_doboz, height=5, width=50, font=("Space Grotesk", 11), state="disabled")
    termekek_szoveg.pack(fill="both", expand=True, pady=10)

    hitel_tabla = ttk.Treeview(hitelek_frame, columns=("partner", "email", "adoszam"), show="headings", selectmode="browse")
    hitel_tabla.heading("partner", text="Partner")
    hitel_tabla.heading("email", text="E-mail cím")
    hitel_tabla.heading("adoszam", text="Adószám")
    hitel_tabla.column("partner", width=300)
    hitel_tabla.column("email", width=400)
    hitel_tabla.column("adoszam", width=200)
    hitel_tabla.tag_configure("paros", background="#c5c1c1")
    hitel_tabla.tag_configure("paratlan", background="#F1EDED")
    hitel_gorgeto = ttk.Scrollbar(hitelek_frame, orient="vertical", command=hitel_tabla.yview)
    hitel_gorgeto.pack(side="right", fill="y")
    hitel_tabla.configure(yscrollcommand=hitel_gorgeto.set)
    hitel_tabla.pack(fill="both", expand=True, padx=10, pady=10)
    hitel_tabla.bind("<<TreeviewSelect>>", kijeloles_valtozas)
    hitel_tabla.bind("<Double-1>", lambda event: hitel_modositas())
    return hitel_frissites, valtas_ellenorzes
