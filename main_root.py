import ttkbootstrap as ttk
from PIL import Image, ImageTk
from root import ablak, mappa
from szerviz_felulet import szerviz_felulet
from gepeladas_felulet import gepeladas_felulet
from nyers_gepek_felulet import nyers_gepek_felulet
from hitelek_felulet import hitelek_felulet
from linkek_felulet import linkek_felulet
from penzugy_felulet import penzugy_felulet
from matrica_nyomtatas import nyomtatas_felulet


def foablak():
    felso_sav = ttk.Frame(ablak)
    felso_sav.pack(fill="x", padx=10, pady=10)

    oldalsav = ttk.Frame(ablak, width=400)
    oldalsav.pack(side="left", fill="y")
    oldalsav.pack_propagate(False)

    fo_tartalom = ttk.Frame(ablak)
    fo_tartalom.pack(side="right", fill="both", expand=True)

    szerviz_frame = ttk.Frame(fo_tartalom)
    gepeladas_frame = ttk.Frame(fo_tartalom)
    nyers_frame = ttk.Frame(fo_tartalom)
    hitelek_frame = ttk.Frame(fo_tartalom)
    linkek_frame = ttk.Frame(fo_tartalom)
    nyomtatas_frame = ttk.Frame(fo_tartalom)
    penzugy_frame = ttk.Frame(fo_tartalom)

    def nezet_valtas(nezet_nev):
            if not hitel_valtas_ellenorzes():
                return
            szerviz_frame.pack_forget()
            gepeladas_frame.pack_forget()
            nyers_frame.pack_forget()
            hitelek_frame.pack_forget()
            linkek_frame.pack_forget()
            nyomtatas_frame.pack_forget()
            penzugy_frame.pack_forget()
            if nezet_nev == "szerviz":
                szerviz_frame.pack(fill="both", expand=True)
                tabla_frissites()
            elif nezet_nev == "gepeladas":
                gepeladas_frame.pack(fill="both", expand=True)
                gepeladas_frissites()
            elif nezet_nev == "nyers":
                nyers_frame.pack(fill="both", expand=True)
                nyers_frissites()
            elif nezet_nev == "hitelek":
                hitelek_frame.pack(fill="both", expand=True)
                hitel_frissites()
            elif nezet_nev == "linkek":
                linkek_frame.pack(fill="both", expand=True)
            elif nezet_nev == "nyomtatas":
                nyomtatas_frame.pack(fill="both", expand=True)
                nyomtatok_frissites()
            elif nezet_nev == "penzugy":
                penzugy_frame.pack(fill="both", expand=True)
                penzugy_frissites()

    sarok_logo = Image.open(mappa / "logo2.png")
    sarok_logo.thumbnail((300, 500))
    logo_photo = ImageTk.PhotoImage(sarok_logo)
    logo_label = ttk.Label(oldalsav, image=logo_photo)
    logo_label.image = logo_photo
    logo_label.pack(pady=(0, 10))

    menu_szerviz = ttk.Button(oldalsav, text="Szervizek", command=lambda: nezet_valtas("szerviz"))
    menu_szerviz.pack(fill="x", padx=10, pady=2)

    gepeladas_raktar = ttk.Button(oldalsav, text="Gépeladás", command=lambda: nezet_valtas("gepeladas"))
    gepeladas_raktar.pack(fill="x", padx=10, pady=2)

    menu_nyers = ttk.Button(oldalsav, text="Nyers gépek", command=lambda: nezet_valtas("nyers"))
    menu_nyers.pack(fill="x", padx=10, pady=2)

    menu_hitelek = ttk.Button(oldalsav, text="Hitelek", command=lambda: nezet_valtas("hitelek"))
    menu_hitelek.pack(fill="x", padx=10, pady=2)

    menu_linkek = ttk.Button(oldalsav, text="Linkek", command=lambda: nezet_valtas("linkek"))
    menu_linkek.pack(fill="x", padx=10, pady=2)

    menu_nyomtatas = ttk.Button(oldalsav, text="Nyomtatás", command=lambda: nezet_valtas("nyomtatas"))
    menu_nyomtatas.pack(fill="x", padx=10, pady=2)

    menu_penzugy = ttk.Button(oldalsav, text="Pénzügy", command=lambda: nezet_valtas("penzugy"))
    menu_penzugy.pack(fill="x", padx=10, pady=2)

    nyomtatok_frissites, matrica_elokeszites, automatikus_nyomtatas = nyomtatas_felulet(nyomtatas_frame)
    tabla_frissites = szerviz_felulet(szerviz_frame, matrica_elokeszites, automatikus_nyomtatas)
    gepeladas_frissites = gepeladas_felulet(gepeladas_frame, matrica_elokeszites, automatikus_nyomtatas)
    nyers_frissites = nyers_gepek_felulet(nyers_frame)
    hitel_frissites, hitel_valtas_ellenorzes = hitelek_felulet(hitelek_frame)
    linkek_felulet(linkek_frame)
    penzugy_frissites = penzugy_felulet(penzugy_frame)

    def bezaras():
        if hitel_valtas_ellenorzes():
            ablak.destroy()

    ablak.protocol("WM_DELETE_WINDOW", bezaras)
    nezet_valtas("szerviz")
