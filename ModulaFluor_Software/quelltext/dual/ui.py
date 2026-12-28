# Anzeige, Tasten, Menues, Zahleneingabe (gleiche Bedienung wie MF1)
import time
import board
import displayio
import terminalio
from adafruit_pybadger import pybadger
from adafruit_display_text import label

SPALTEN, ZEILEN = 26, 7
_gruppe = displayio.Group()
_zeilen = []
for _i in range(ZEILEN):
    _l = label.Label(terminalio.FONT, text="", color=0xFFFFFF, x=3, y=8 + _i * 17)
    _gruppe.append(_l)
    _zeilen.append(_l)
board.DISPLAY.root_group = _gruppe


def zeige(*texte):
    for i in range(ZEILEN):
        _zeilen[i].text = str(texte[i])[:SPALTEN] if i < len(texte) else ""


def taste(namen=("a", "b", "up", "down", "left", "right")):
    while True:
        for n in namen:
            if getattr(pybadger.button, n):
                while getattr(pybadger.button, n):
                    time.sleep(0.02)
                time.sleep(0.08)
                return n
        time.sleep(0.02)


def meldung(*texte):
    zeige(*texte)
    return taste(("a", "b"))


def menue(titel, eintraege, wahl=0, links_rechts=False):
    """Gibt (Index, Taste) zurueck; Index None bei B."""
    while True:
        erste = max(0, min(wahl - 2, len(eintraege) - 5))
        z = [titel]
        for i in range(erste, min(erste + 5, len(eintraege))):
            z.append((">" if i == wahl else " ") + " " + eintraege[i])
        while len(z) < 6:
            z.append("")
        z.append("O/U Navi  A waehlen B zur.")
        zeige(*z)
        t = taste()
        if t == "up":
            wahl = (wahl - 1) % len(eintraege)
        elif t == "down":
            wahl = (wahl + 1) % len(eintraege)
        elif t == "b":
            return None, t
        elif t == "a" or links_rechts:
            return wahl, t


def zahl(titel, wert, stellen, kleinst, groesst, einheit=""):
    """Hoch/Runter aendert den Wert, Links/Rechts die Schrittweite. None bei B."""
    schritte = [10 ** e for e in range(2, -stellen - 1, -1) if 10 ** e < groesst - kleinst]
    k = len(schritte) // 2
    form = "{:." + str(stellen) + "f} {}"
    while True:
        zeige(titel, "", "  " + form.format(wert, einheit), "",
              "Schritt " + form.format(schritte[k], ""), "O/U Wert   L/R Schritt", "A ok   B abbrechen")
        t = taste()
        if t == "a":
            return wert
        if t == "b":
            return None
        if t == "left":
            k = max(0, k - 1)
        elif t == "right":
            k = min(len(schritte) - 1, k + 1)
        else:
            wert += schritte[k] if t == "up" else -schritte[k]
            wert = round(min(groesst, max(kleinst, wert)), stellen)


def umbruch(texte):
    aus = []
    for text in texte:
        z = ""
        for wort in text.split(" "):
            if z and len(z) + 1 + len(wort) > SPALTEN:
                aus.append(z)
                z = "  " + wort
            else:
                z = z + " " + wort if z else wort
        aus.append(z)
    return aus


def blaettern(titel, texte):
    z = umbruch(texte)
    n = 0
    letzte = max(0, len(z) - 5)
    while True:
        zeige(titel, *(z[n:n + 5] + [""] * (5 - len(z[n:n + 5])) + ["O/U blaettern  B zurueck"]))
        t = taste()
        if t in ("a", "b"):
            return
        n = min(letzte, max(0, n + {"up": -1, "down": 1, "left": -5, "right": 5}[t]))
