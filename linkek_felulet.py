import ttkbootstrap as ttk
import uzenetablak as messagebox
import webbrowser
from root import mappa
from PIL import Image, ImageTk


def linkek_felulet(linkek_frame):
    def link_megnyitas(url):
        if not url:
            return
        try:
            if not webbrowser.open(url, new=2):
                raise Exception("Nem sikerült elindítani az alapértelmezett böngészőt.")
        except Exception as e:
            messagebox.showerror("Böngésző hiba", str(e))

    ttk.Label(linkek_frame, text="Linkek", font=("Space Grotesk", 18, "bold")).pack(pady=(25, 20))
    linkek = [
        ("", "visynet_gomb.png", "https://www.visynet.be/"),
        ("", "sini_gomb.png", "https://shop.aswo.com/aswoShop/startPage.faces?storeId=591"),
        ("", "excel_gomb.png", "https://excel.cloud.microsoft/open/onedrive/"),
        ("", "gmail.png", "https://mail.google.com/"),
        ("", "billingo.jpg", "https://www.billingo.hu/")
    ]
    logo_sav = ttk.Frame(linkek_frame)
    logo_sav.place(relx=0.5, rely=0.5, anchor="center")
    for nev, fajl, url in linkek:
        foto = None
        try:
            with Image.open(mappa / "assets" / "linkek" / fajl) as kep:
                kep.thumbnail((150, 95))
                foto = ImageTk.PhotoImage(kep)
        except OSError:
            pass
        logo = ttk.Label(logo_sav, image=foto, text=nev, compound="top",
                        cursor="hand2", borderwidth=0, wraplength=150)
        logo.image = foto
        logo.pack(side="left", anchor="n", padx=20)
        logo.bind("<Button-1>", lambda event, cim=url: link_megnyitas(cim))
