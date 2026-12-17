import keyring
import requests
import ttkbootstrap as ttk
import uzenetablak as messagebox
from root import ablak
from main_root import foablak
from data_import import adatbazis_frissites
import api_config

kulcs_ablak = None


def kulcs_bekeres(inditas=False):
    global kulcs_ablak
    if kulcs_ablak is not None:
        kulcs_ablak.lift()
        return

    kulcs_ablak = ttk.Toplevel(master=ablak)
    kulcs_ablak.title("API-kulcs")
    kulcs_ablak.geometry("450x190")
    kulcs_ablak.transient(ablak)
    kulcs_ablak.grab_set()

    ttk.Label(kulcs_ablak, text="API-kulcs").pack(pady=(20, 5))
    kulcs = ttk.Entry(kulcs_ablak, width=40, show="*")
    kulcs.pack(pady=5)
    kulcs.focus_set()

    def bezaras():
        global kulcs_ablak
        kulcs_ablak.destroy()
        kulcs_ablak = None
        if inditas:
            ablak.destroy()

    def mentes():
        global kulcs_ablak
        ertek = kulcs.get().strip()
        try:
            valasz = api_config.kulcs_ellenorzes(ertek)
            if valasz.status_code == 401:
                messagebox.showerror("API-kulcs", "Érvénytelen API-kulcs.")
                return
            valasz.raise_for_status()
            if valasz.json().get("ok") is not True:
                return
        except requests.RequestException as e:
            messagebox.showerror("Kapcsolati hiba", str(e))
            return
        keyring.set_password("CoffeeERP_Denes", api_config.API_URL, ertek)
        api_config.API_KULCS_BEALLITAS(ertek)
        kulcs_ablak.destroy()
        kulcs_ablak = None
        if inditas:
            adatbazis_frissites()
            foablak()

    gombok = ttk.Frame(kulcs_ablak)
    gombok.pack(pady=15)
    ttk.Button(gombok, text="Mentés", command=mentes).pack(side="left", padx=10)
    ttk.Button(gombok, text="Mégse", command=bezaras).pack(side="left", padx=10)
    kulcs.bind("<Return>", lambda event: mentes())
    kulcs_ablak.protocol("WM_DELETE_WINDOW", bezaras)


def program_inditas():
    kulcs = keyring.get_password("CoffeeERP_Denes", api_config.API_URL)
    if not kulcs:
        kulcs_bekeres(True)
        return
    try:
        valasz = api_config.kulcs_ellenorzes(kulcs)
        if valasz.status_code == 401:
            kulcs_bekeres(True)
            return
        valasz.raise_for_status()
        if valasz.json().get("ok") is not True:
            return
    except requests.RequestException as e:
        messagebox.showerror("Kapcsolati hiba", str(e))
        ablak.destroy()
        return
    api_config.API_KULCS_BEALLITAS(kulcs)
    adatbazis_frissites()
    foablak()
