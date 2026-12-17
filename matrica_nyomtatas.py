import ttkbootstrap as ttk
import uzenetablak as messagebox
from datetime import datetime
from queue import Queue
from threading import Thread
import re

try:
    import win32print
except ImportError:
    win32print = None


def matrica_keszites(azonosito, tipus):
    if not azonosito:
        raise ValueError("Írd be a nyomtatandó azonosítót!")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", azonosito):
        raise ValueError("Az azonosító betűt, számot, pontot, kötőjelet, perjelet és aláhúzást tartalmazhat.")
    if len(azonosito) > 9:
        raise ValueError("Erre a 42 mm-es címkére legfeljebb 9 karakteres azonosító fér el.")

    if tipus == "Szerviz":
        fejlec = "Kávégép Bolt és Szerviz Tapolca"
        fejlec_betu = "1,1,2"
    elif tipus == "Gépeladás":
        fejlec = datetime.now().strftime("%Y.%m.%d")
        fejlec_betu = "3,1,1"
    elif tipus == "Mészáros László":
        fejlec = "Mészáros László (Keszthely)"
        fejlec_betu = "1,1,2"
    else:
        raise ValueError("Válassz a három matricatípus közül!")

    modulok = 11 * (len(azonosito) + 2) + 13 + 20
    vonal = min(3, 312 // modulok)
    kezdet = 12 + 10 * vonal

    parancs = (
        "\nR0,0\nq336\nZT\nI8,2,001\nN\n"
        f'A12,10,0,{fejlec_betu},N,"{fejlec}"\n'
        'LO12,42,312,2\n'
        f'B{kezdet},52,0,1B,{vonal},{vonal},68,N,"{azonosito}"\n'
        f'A{kezdet},130,0,4,1,1,N,"{azonosito}"\n'
        "P1\n"
    )
    return parancs.encode("cp852")


def nyomtatok_lekerese():
    jelzok = win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
    nyomtatok = win32print.EnumPrinters(jelzok, None, 4)
    return sorted({nyomtato["pPrinterName"] for nyomtato in nyomtatok}, key=str.casefold)


def matrica_kuldes(nyomtato_nev, parancs):
    nyomtato = win32print.OpenPrinter(nyomtato_nev)
    elindult = False
    try:
        win32print.StartDocPrinter(nyomtato, 1, ("CoffeeERP – matrica", None, "RAW"))
        elindult = True
        win32print.StartPagePrinter(nyomtato)
        elkuldott = win32print.WritePrinter(nyomtato, parancs)
        if elkuldott != len(parancs):
            raise RuntimeError("Nem sikerült a teljes címkét átadni a nyomtatónak.")
        win32print.EndPagePrinter(nyomtato)
        win32print.EndDocPrinter(nyomtato)
        elindult = False
    except Exception:
        if elindult:
            try:
                win32print.AbortPrinter(nyomtato)
            except Exception:
                pass
        raise
    finally:
        win32print.ClosePrinter(nyomtato)


def nyomtatas_felulet(nyomtatas_frame):
    eredmenyek = Queue()
    folyamatban = False

    def nyomtatok_frissites():
        try:
            nevek = nyomtatok_lekerese()
        except Exception as e:
            nyomtato_lista["values"] = []
            nyomtato_lista.set("")
            allapot.config(text=str(e))
            return

        elozo = nyomtato_lista.get()
        nyomtato_lista["values"] = nevek
        if elozo not in nevek:
            zebrak = [nev for nev in nevek if "2844" in nev and "2844Z" not in nev.upper().replace("-", "").replace(" ", "")]
            nyomtato_lista.set(zebrak[0] if len(zebrak) == 1 else "")
        if not folyamatban:
            allapot.config(text="Válaszd ki a Zebra TLP2844 nyomtatót!" if nevek else "Nincs telepített nyomtató. Csatlakoztasd és telepítsd a Zebrát!")

    def kuldes_hatterben(nyomtato_nev, parancs):
        try:
            matrica_kuldes(nyomtato_nev, parancs)
            eredmenyek.put(None)
        except Exception as e:
            eredmenyek.put(str(e))

    def eredmeny_ellenorzes():
        nonlocal folyamatban
        if eredmenyek.empty():
            nyomtatas_frame.after(100, eredmeny_ellenorzes)
            return
        hiba = eredmenyek.get()
        folyamatban = False
        nyomtatas_gomb.config(state="normal")
        if hiba is not None:
            allapot.config(text="A nyomtatás átadása nem sikerült.")
            messagebox.showerror("Nyomtatási hiba", f"{hiba}\n\nÚjrapróbálás előtt ellenőrizd a Windows nyomtatási sorát!")
        else:
            allapot.config(text="1 matrica átadva a Windows nyomtatási sorának.")

    def nyomtatas():
        nonlocal folyamatban
        if folyamatban:
            return
        nyomtato_nev = nyomtato_lista.get()
        if not nyomtato_nev:
            messagebox.showwarning("Nyomtató", "Válassz nyomtatót a felső listából!")
            return
        try:
            parancs = matrica_keszites(azonosito_mezo.get(), tipus.get())
        except ValueError as e:
            messagebox.showwarning("Azonosító", str(e))
            return

        folyamatban = True
        nyomtatas_gomb.config(state="disabled")
        allapot.config(text="Matrica átadása a nyomtatónak…")
        try:
            Thread(target=kuldes_hatterben, args=(nyomtato_nev, parancs), daemon=True).start()
        except Exception as e:
            eredmenyek.put(str(e))
        nyomtatas_frame.after(100, eredmeny_ellenorzes)

    def matrica_elokeszites(azonosito, tipus):
        if folyamatban:
            raise ValueError("Egy matrica nyomtatása már folyamatban van. Várd meg, amíg befejeződik.")
        nyomtatok_frissites()
        nyomtato_nev = nyomtato_lista.get()
        if not nyomtato_nev:
            raise ValueError("Válassz nyomtatót a Nyomtatás menüben, vagy kapcsold ki a Matrica nyomtatása jelölést.")
        return nyomtato_nev, matrica_keszites(azonosito, tipus)

    def automatikus_nyomtatas(elokeszitett_matrica):
        nonlocal folyamatban
        nyomtato_nev, parancs = elokeszitett_matrica
        folyamatban = True
        nyomtatas_gomb.config(state="disabled")
        allapot.config(text="Matrica átadása a nyomtatónak…")
        try:
            Thread(target=kuldes_hatterben, args=(nyomtato_nev, parancs), daemon=True).start()
        except Exception as e:
            eredmenyek.put(str(e))
        nyomtatas_frame.after(100, eredmeny_ellenorzes)

    felso_sav = ttk.Frame(nyomtatas_frame)
    felso_sav.pack(fill="x", padx=20, pady=20)
    ttk.Label(felso_sav, text="Nyomtató:").pack(side="left", padx=(0, 10))
    nyomtato_lista = ttk.Combobox(felso_sav, state="readonly", width=50, postcommand=nyomtatok_frissites)
    nyomtato_lista.pack(side="left", fill="x", expand=True)

    ttk.Label(nyomtatas_frame, text="Matrica nyomtatása", font=("Space Grotesk", 22, "bold")).pack(pady=(35, 5))
    ttk.Label(nyomtatas_frame, text="Azonosító / sorszám:").pack(pady=(0, 8))
    azonosito_mezo = ttk.Entry(nyomtatas_frame, font=("Space Grotesk", 30), width=18, justify="center")
    azonosito_mezo.pack(padx=20, ipady=10)

    tipus = ttk.StringVar()
    tipus.set("Szerviz")
    tipus_sav = ttk.Frame(nyomtatas_frame)
    tipus_sav.pack(pady=10)
    ttk.Radiobutton(tipus_sav, text="Szerviz", variable=tipus, value="Szerviz", style="Nyomtatas.TRadiobutton").pack(side="left", padx=15)
    ttk.Radiobutton(tipus_sav, text="Gépeladás", variable=tipus, value="Gépeladás", style="Nyomtatas.TRadiobutton").pack(side="left", padx=15)
    ttk.Radiobutton(tipus_sav, text="Mészáros László", variable=tipus, value="Mészáros László", style="Nyomtatas.TRadiobutton").pack(side="left", padx=15)

    nyomtatas_gomb = ttk.Button(nyomtatas_frame, text="Nyomtatás", style="Nyomtatas.TButton", width=20, command=nyomtatas)
    nyomtatas_gomb.pack(pady=10, ipady=8)
    allapot = ttk.Label(nyomtatas_frame, text="", wraplength=550, justify="center")
    allapot.pack(padx=20, pady=15)

    return nyomtatok_frissites, matrica_elokeszites, automatikus_nyomtatas
