from decimal import Decimal, InvalidOperation
from datetime import datetime
import re


def szam_ertek(ertek):
    szoveg = str("" if ertek is None else ertek).strip().lower()
    if szoveg.endswith("ft"):
        szoveg = szoveg[:-2].strip()
    szoveg = "".join(szoveg.split()).replace(",", ".")
    if not szoveg:
        raise ValueError("Nincs megadva összeg vagy mennyiség.")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", szoveg) or len(szoveg) > 100:
        raise ValueError("Nulla vagy pozitív számot adj meg, például: 15000 vagy 2,5.")
    try:
        szam = Decimal(szoveg)
    except InvalidOperation:
        raise ValueError("Számot adj meg, például: 15000 vagy 2,5.")
    if not szam.is_finite() or szam < 0:
        raise ValueError("Nulla vagy pozitív számot adj meg.")
    return szam


def szam_mentes(ertek, tizedesek=2, egesz_jegyek=10):
    szam = szam_ertek(ertek)
    pontossag = Decimal("1").scaleb(-tizedesek)
    if szam >= Decimal(10) ** egesz_jegyek:
        raise ValueError("Túl nagy összeget vagy mennyiséget adtál meg.")
    if szam != szam.quantize(pontossag):
        raise ValueError(f"Legfeljebb {tizedesek} tizedesjegyet adj meg.")
    return format(szam, "f")


def datum_mentes(ertek):
    ertek = str(ertek).strip()
    try:
        datum = datetime.strptime(ertek, "%Y-%m-%d")
    except ValueError:
        raise ValueError("A dátum formátuma ÉÉÉÉ-HH-NN legyen, például: 2026-09-16.")
    if datum.year < 1000 or datum.strftime("%Y-%m-%d") != ertek:
        raise ValueError("A dátum formátuma ÉÉÉÉ-HH-NN legyen, például: 2026-09-16.")
    return ertek


def email_mentes(ertek, kotelezo=False):
    ertek = str(ertek).strip()
    if not ertek:
        if kotelezo:
            raise ValueError("A használati utasítás kiküldéséhez add meg az e-mail-címet.")
        return ""
    if len(ertek) > 254 or not re.fullmatch(r"[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+", ertek):
        raise ValueError("Érvényes e-mail-címet adj meg, például: nev@pelda.hu.")
    return ertek


def ar_ertek(ertek):
    szoveg = str("" if ertek is None else ertek).strip()
    szoveg = re.sub(r"\s*Ft$", "", szoveg, flags=re.IGNORECASE).strip()
    if re.fullmatch(r"[1-9][0-9]{0,2}(?:\.[0-9]{3})+(?:,[0-9]{1,2})?", szoveg):
        szoveg = szoveg.replace(".", "")
    return szam_ertek(szoveg)


def ar_mentes(ertek):
    if ertek is None or not str(ertek).strip():
        return ""
    return szam_mentes(ar_ertek(ertek))


def forint_szoveg(ertek):
    if ertek is None or not str(ertek).strip():
        return ""
    try:
        szam = ar_ertek(ertek)
    except ValueError:
        return str(ertek)
    if szam == szam.to_integral_value():
        return f"{int(szam):,}".replace(",", " ") + " Ft"
    return f"{szam:,.2f}".replace(",", " ").replace(".", ",") + " Ft"


def arak_mentes(szoveg):
    sorok = []
    for sorszam, sor in enumerate(str(szoveg).split("\n"), 1):
        try:
            sorok.append(ar_mentes(sor))
        except ValueError:
            raise ValueError(f"Az Ár mező {sorszam}. sorába csak összeget írj. A termékneveket és megjegyzéseket a Hitelezett termékek mezőben add meg.")
    return "\n".join(sorok)


def arak_szoveg(szoveg):
    return "\n".join(forint_szoveg(sor) for sor in str(szoveg).split("\n"))


def kilogramm_szoveg(ertek):
    szam = szam_ertek(ertek)
    szoveg = format(szam, "f")
    if "." in szoveg:
        szoveg = szoveg.rstrip("0").rstrip(".")
    return szoveg.replace(".", ",") + " kg"


def bent_levo_osszeg(szerviz):
    osszeg = Decimal("0")
    hianyzo = 0
    for sor in szerviz:
        if sor[7] != "ELVITTEK":
            try:
                osszeg += ar_ertek(sor[5])
            except ValueError:
                hianyzo += 1
    return osszeg, hianyzo
