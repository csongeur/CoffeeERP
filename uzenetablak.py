from ttkbootstrap.dialogs import Messagebox
from root import ablak


def showerror(cim, uzenet):
    Messagebox.show_error(message=uzenet, title=cim, parent=ablak)
    return "ok"


def showwarning(cim, uzenet):
    Messagebox.show_warning(message=uzenet, title=cim, parent=ablak)
    return "ok"


def showinfo(cim, uzenet):
    Messagebox.show_info(message=uzenet, title=cim, parent=ablak)
    return "ok"


def askyesno(cim, uzenet):
    valasz = Messagebox.show_question(message=uzenet, title=cim, parent=ablak,
        buttons=["Igen:primary", "Nem:secondary"], default="Igen", localize=False)
    return valasz == "Igen"


def askyesnocancel(cim, uzenet):
    valasz = Messagebox.show_question(message=uzenet, title=cim, parent=ablak,
        buttons=["Igen:primary", "Nem:secondary", "Mégse:secondary"],
        default="Igen", localize=False)
    if valasz == "Igen":
        return True
    if valasz == "Nem":
        return False
    return None
