import ttkbootstrap as ttk
import uzenetablak as messagebox
from datetime import datetime
from root import ablak
from data_import import nyers_gepek, nyers_gep_adatbazis_frissites
from api_config import nyers_gep_uj, nyers_gep_modosit, nyers_gep_torol
from adat_seged import datum_mentes, ar_mentes, forint_szoveg


def nyers_gepek_felulet(nyers_frame):
    def frissites():
        try:
            nyers_gep_adatbazis_frissites()
            tabla.delete(*tabla.get_children())
            for i, sor in enumerate(nyers_gepek):
                ertekek = sor[:4]
                ertekek[2] = forint_szoveg(sor[2])
                szin = "paros" if i % 2 == 0 else "paratlan"
                tabla.insert("", "end", iid=sor[4], values=ertekek, tags=(szin,))
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", str(e))

    def adatlap(db_id=None):
        adatok = None
        if db_id is not None:
            for sor in nyers_gepek:
                if sor[4] == db_id:
                    adatok = sor
                    break

        adat_ablak = ttk.Toplevel(master=ablak)
        adat_ablak.title("Nyers gép módosítása" if adatok else "Nyers gép hozzáadása")
        adat_ablak.geometry("600x550")

        ttk.Label(adat_ablak, text="Gép típusa").pack(pady=(10, 0))
        tipus = ttk.Entry(adat_ablak, width=40)
        tipus.pack()
        ttk.Label(adat_ablak, text="Dátum (ÉÉÉÉ-HH-NN)").pack()
        datum = ttk.Entry(adat_ablak, width=40)
        datum.pack()
        datum.insert(0, adatok[1] if adatok else datetime.now().strftime("%Y-%m-%d"))
        ttk.Label(adat_ablak, text="Ár (Ft)").pack()
        ar = ttk.Entry(adat_ablak, width=40)
        ar.pack()
        ttk.Label(adat_ablak, text="Megjegyzés").pack()
        megjegyzes = ttk.Text(adat_ablak, width=40, height=6, font=("Space Grotesk", 11))
        megjegyzes.pack()
        if adatok:
            tipus.insert(0, adatok[0])
            ar.insert(0, forint_szoveg(adatok[2]))
            megjegyzes.insert("1.0", adatok[3])

        def mentes():
            try:
                if not tipus.get().strip():
                    raise ValueError("Add meg a gép típusát.")
                if not ar.get().strip():
                    raise ValueError("Add meg az árat.")
                adat = {
                    "tipus": tipus.get().strip(),
                    "datum": datum_mentes(datum.get()),
                    "ar": ar_mentes(ar.get()),
                    "megjegyzes": megjegyzes.get("1.0", "end-1c")
                }
                if db_id is None:
                    nyers_gep_uj(adat)
                else:
                    adat["id"] = db_id
                    nyers_gep_modosit(adat)
            except Exception as e:
                messagebox.showerror("Mentési hiba", str(e))
                return
            adat_ablak.destroy()
            frissites()

        gombok = ttk.Frame(adat_ablak)
        gombok.pack(pady=20)
        ttk.Button(gombok, text="Mentés", command=mentes).pack(side="left", padx=10)
        ttk.Button(gombok, text="Mégse", command=adat_ablak.destroy).pack(side="left", padx=10)

    def modositas():
        kijelolt = tabla.selection()
        if kijelolt:
            adatlap(kijelolt[0])

    def torles():
        kijelolt = tabla.selection()
        if not kijelolt:
            return
        if not messagebox.askyesno("Törlés", "Biztosan törlöd a kijelölt nyers gépet?"):
            return
        try:
            nyers_gep_torol(kijelolt[0])
        except Exception as e:
            messagebox.showerror("Adatbázis hiba", str(e))
            return
        frissites()

    felso_sav = ttk.Frame(nyers_frame)
    felso_sav.pack(fill="x", padx=10, pady=10)
    ttk.Label(felso_sav, text="Nyers gépek", font=("Space Grotesk", 14, "bold")).pack(side="left")
    ttk.Button(felso_sav, text="🔄Frissítés", command=frissites).pack(side="right", padx=5)
    ttk.Button(felso_sav, text="❌Törlés", command=torles).pack(side="right", padx=5)
    ttk.Button(felso_sav, text="✏️Módosítás", command=modositas).pack(side="right", padx=5)
    ttk.Button(felso_sav, text="➕Hozzáadás", command=adatlap).pack(side="right", padx=5)

    tabla = ttk.Treeview(nyers_frame, columns=("tipus", "datum", "ar", "megjegyzes"),
        show="headings", selectmode="browse")
    tabla.heading("tipus", text="Gép típusa")
    tabla.heading("datum", text="Dátum")
    tabla.heading("ar", text="Ár")
    tabla.heading("megjegyzes", text="Megjegyzés")
    tabla.column("tipus", width=250)
    tabla.column("datum", width=120)
    tabla.column("ar", width=120)
    tabla.column("megjegyzes", width=400)
    tabla.tag_configure("paros", background="#c5c1c1")
    tabla.tag_configure("paratlan", background="#F1EDED")
    gorgeto = ttk.Scrollbar(nyers_frame, orient="vertical", command=tabla.yview)
    gorgeto.pack(side="right", fill="y")
    tabla.configure(yscrollcommand=gorgeto.set)
    tabla.pack(fill="both", expand=True, padx=10, pady=10)
    tabla.bind("<Double-1>", lambda event: modositas())
    return frissites
