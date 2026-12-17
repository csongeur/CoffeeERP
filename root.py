from pathlib import Path
import sys
import ttkbootstrap as ttk

mappa = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent

ablak = ttk.Window(themename="simplex", iconphoto=None)
ablak.iconbitmap(default=str(mappa / "logo.ico"))

ablak.tk.call("font", "configure", "TkDefaultFont",
              "-family", "Space Grotesk", "-size", 13)
ablak.style.configure("Nyomtatas.TRadiobutton", font=("Space Grotesk", 14))
ablak.style.configure("Nyomtatas.TButton", font=("Space Grotesk", 16))
ablak.style.configure("Statusz.TRadiobutton", font=("Space Grotesk", 9))

ablak.title("CoffeeERP – DR. KÁVÉGÉP")
ablak.state("zoomed")
