# Dual-LED-Messung fuer pH, Alkalinitaet und freie Zwei-Wellenlaengen-Absorbanz
import gc
import json
import os
import time
import board
from dual import ui, mess, rech

VERSION = "DL1.1"
ORDNER = "/dual/profile/"
HALTER = {"50": "5 cm, 7 mL", "10": "1 cm, 3 mL"}
EINGABEN = {"t": ("Temperatur", 1, 0, 40, "C"), "s": ("Salzgehalt", 1, 0, 42, ""),
            "m0": ("Probe m0", 2, 1, 500, "g"), "m": ("Saeure m", 3, 0, 50, "g"),
            "c": ("Saeure c", 5, 0, 1, "mol/kg"), "a": ("Steigung a", 4, 0, 5, ""),
            "b": ("Abschnitt b", 4, -3, 3, ""), "pk": ("pK-Wert", 3, 2, 9, "")}


def lade(pfad, ersatz=None):
    try:
        with open(pfad) as d:
            return json.load(d)
    except (OSError, ValueError):
        return ersatz


def freigeben():
    """Laufwerk fuer die Firmware beschreibbar machen; geht nicht, solange der PC es nutzt."""
    try:
        import storage
        storage.remount("/", readonly=False)
    except (RuntimeError, OSError):
        pass


class App:
    def __init__(self):
        self.i2c = board.I2C()
        self.logging = False
        e = lade("/cal/dual.json", {})
        self.namen = sorted(n[:-5] for n in os.listdir(ORDNER) if n.endswith(".json") and n[0] != ".")
        self.oeffne(e.get("app") if e.get("app") in self.namen else self.namen[0], e.get("halter", "50"))

    def oeffne(self, name, halter):
        self.name, self.halter = name, halter
        self.p = lade(ORDNER + name + ".json")
        self.phot = None
        self.dosis1 = None
        z = lade("/cal/dual_{}_{}.json".format(name, halter), {})
        self.w = dict(self.p["werte"])
        self.w.update(z.get("werte", {}))
        self.kal = z.get("kal")                # 4PL-Parameter
        self.punkte = z.get("punkte", [])
        self.kalibriert = z.get("kalibriert", False)
        gc.collect()

    def speichere(self):
        freigeben()
        try:
            try:
                os.mkdir("/cal")
            except OSError:
                pass
            with open("/cal/dual_{}_{}.json".format(self.name, self.halter), "w") as d:
                json.dump({"werte": self.w, "kal": self.kal, "punkte": self.punkte,
                           "kalibriert": self.kalibriert}, d)
            with open("/cal/dual.json", "w") as d:
                json.dump({"app": self.name, "halter": self.halter}, d)
            return True
        except OSError:
            ui.meldung("Nicht gespeichert", "", "Speicher ist", "schreibgeschuetzt:", "USB-Laufwerk auswerfen", "", "A weiter")
            return False

    # --- Messen ---------------------------------------------------------
    def fehler(self, e):
        self.phot = None
        if isinstance(e, mess.Fehler):
            t = str(e)
        elif isinstance(e, MemoryError):
            t = "Speicher voll: Neustart"
        elif isinstance(e, ImportError):
            t = "Sensortreiber fehlt"
        else:
            t = "I2C-Fehler: Kabel pruefen"
        ui.meldung("Fehler", "", t, "", "Danach Blindwert neu", "", "A weiter")

    def blind(self):
        if ui.meldung("Blindwert " + HALTER[self.halter], "", *(ui.umbruch([self.p["blind"]])[:3]
                      + ["", "A messen   B zurueck"])) == "b":
            return False
        ui.zeige("Blindwert", "", "Messung laeuft ...")
        try:
            gc.collect()
            self.phot = None
            ph = mess.Photometer(self.i2c, self.p["kanaele"], self.p.get("tsl", False), self.p.get("board"))
            i = ph.blind()
        except (mess.Fehler, OSError, RuntimeError, MemoryError, ImportError, ValueError) as e:
            self.fehler(e)
            return False
        self.phot = ph
        self.dosis1 = None
        ui.meldung("Blindwert ok", ph.sensor.name, "LED 1  {:.0f} Counts".format(i[0]),
                   "LED 2  {:.0f} Counts".format(i[1]), "Drift  {:.1f} %".format(100 * ph.drift), "", "A weiter")
        return True

    def absorbanz(self):
        if self.phot is None and not self.blind():
            return None
        ui.zeige(self.p["name"], "", "Messung laeuft ...")
        try:
            return self.phot.absorbanz()
        except (mess.Fehler, OSError, RuntimeError, MemoryError, ValueError) as e:
            self.fehler(e)
            return None

    def ph_von(self, r, s, t, pk):
        f = rech.ph_bpb if self.p["typ"] == "bpb" else rech.ph_bcp
        return f(self.w["a"] * r + self.w["b"], s, t, pk)

    def auswerten(self, a):
        """Ergebnis: dict mit F, R, ph, ta (None, wenn nicht berechenbar) und Kennzeichen."""
        w, typ = self.w, self.p["typ"]
        k = []
        e = {"F": None, "R": None, "ph": None, "ta": None}
        if max(a) < 0.05:
            k.append("A_LOW")
        if max(a) > 1.5:
            k.append("A_HIGH")
        if self.phot and self.phot.drift > 0.01:
            k.append("DRIFT")
        if self.phot and self.phot.leds.board == "?":
            k.append("LED_UNMARKED")
        if typ != "absorbanz":
            if not self.kalibriert:
                k.append("UNCAL")
            if a[0] > 0.002:
                e["R"] = a[1] / a[0]
            if a[0] + a[1] > 0.02:
                e["F"] = a[1] / (a[0] + a[1])
            try:
                if typ == "4pl":
                    if self.kal and e["F"] is not None:
                        e["ph"] = rech.ph_4pl(e["F"], self.kal)
                elif e["R"] is not None:
                    if typ == "mcp":
                        e["ph"] = rech.ph_mcp(w["a"] * e["R"] + w["b"], w["s"], w["t"])
                    else:
                        e["ph"] = self.ph_von(e["R"], w["s"], w["t"], w["pk"])
            except ValueError:
                k.append("PH_RANGE")
            u, o = self.p["bereich"]
            if e["ph"] is not None and not u <= e["ph"] <= o:
                k.append("PH_RANGE")
            for n in ("s", "t"):
                g = self.p.get("grenzen", {}).get(n)
                if g and not g[0] <= w[n] <= g[1]:
                    k.append(n.upper() + "_RANGE")
            if e["ph"] is not None and "m0" in w:
                e["ta"] = rech.ta(w["m0"], w["m"], w["c"], e["ph"], w["s"], w["t"])
        e["flag"] = "|".join(k) or "OK"
        return e

    def schreibe(self, a, e, ph0):
        w = self.w
        pfad = "/data/dual_" + self.name + ".csv"
        t = time.localtime()
        zeile = ["{}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}".format(t[0], t[1], t[2], t[3], t[4], t[5]), self.halter,
                 "{:.4f}".format(a[0]), "{:.4f}".format(a[1])]
        for v, f in ((e["F"], "{:.4f}"), (e["R"], "{:.4f}"), (e["ph"], "{:.3f}"), (ph0, "{:.3f}"), (e["ta"], "{:.1f}")):
            zeile.append("" if v is None else f.format(v))
        for n in ("t", "s", "m0", "m", "c"):
            zeile.append(str(w.get(n, "")))
        zeile.append(e["flag"])
        freigeben()
        try:
            try:
                os.mkdir("/data")
            except OSError:
                pass
            try:
                neu = os.stat(pfad)[6] == 0
            except OSError:
                neu = True
            with open(pfad, "a") as d:
                if neu:
                    d.write("time_utc,cuvette_mm,A1,A2,F,R,pH,pH_dose0,TA_umol_kg,temp_C,salinity,m0_g,m_g,c_mol_kg,quality_flag\n")
                d.write(",".join(zeile) + "\n")
            return "Log ok"
        except OSError:
            return "SCHREIBFEHLER"

    def messen(self):
        w = self.w
        while True:
            for n in self.p["abfrage"]:
                x = EINGABEN[n]
                v = ui.zahl(x[0], w[n], *x[1:])
                if v is None:
                    return
                w[n] = v
            if ui.meldung(self.p["name"], "", *(ui.umbruch([self.p["probe"]])[:4] + ["A messen   B zurueck"])) == "b":
                return
            a = self.absorbanz()
            if a is None:
                return
            e = self.auswerten(a)
            ph0 = None
            if self.dosis1 is not None and e["ph"] is not None:
                ph0 = 2 * self.dosis1 - e["ph"]
            z = ["{} {} {}".format("5cm" if self.halter == "50" else "1cm",
                                   self.schreibe(a, e, ph0) if self.logging else "Live", self.p["name"]),
                 "A1 {:.4f}  A2 {:.4f}".format(a[0], a[1])]
            if e["F"] is not None:
                z.append("F {:.4f}  R {}".format(e["F"], "-" if e["R"] is None else "{:.4f}".format(e["R"])))
            if e["ph"] is not None:
                z.append("pH {:.3f}".format(e["ph"]) + ("" if ph0 is None else "  Dosis 0: {:.3f}".format(ph0)))
            elif self.p["typ"] == "4pl" and not self.kal:
                z.append("Erst kalibrieren")
            if e["ta"] is not None:
                z.append("TA {:.0f} umol/kg".format(e["ta"]))
            z.append(e["flag"])
            dosis = self.p.get("dosis") and e["ph"] is not None and self.dosis1 is None
            while len(z) < 6:
                z.append("")
            z.append("A neu B Ende" + ("  R: Dosis 2" if dosis else ""))
            ui.zeige(*z)
            t = ui.taste(("a", "b", "right") if dosis else ("a", "b"))
            self.dosis1 = e["ph"] if t == "right" else None
            if t == "b":
                return

    def werte(self, namen, kalibrierung=False):
        for n in namen:
            v = ui.zahl(EINGABEN[n][0], self.w[n], *EINGABEN[n][1:])
            if v is None:
                return
            self.w[n] = v
        if kalibrierung:
            self.kalibriert = True
        self.speichere()

    # --- Menue ----------------------------------------------------------
    def extra(self, name):
        gc.collect()
        try:
            from dual import kal
            getattr(kal, name)(self)
        except MemoryError as e:
            self.fehler(e)

    def run(self):
        wahl = 0
        while True:
            m = ["App: " + self.p["name"], "Halter: " + HALTER[self.halter], "Blindwert" + (" ok" if self.phot else ""),
                 "Messen", "Modus: " + ("Logging" if self.logging else "Live"), "Eingaben", "Kalibrierung",
                 "Aufbau & Ablauf", "LED-Test", "Sensoren pruefen", "Zurueck zu MF1.3"]
            i, t = ui.menue("Dual-LED " + VERSION, m, wahl, True)
            if i is None:
                continue
            wahl = i
            if t in ("left", "right"):
                if i == 1:
                    self.oeffne(self.name, "10" if self.halter == "50" else "50")
                    self.speichere()
                elif i == 4:
                    self.logging = not self.logging
            elif i == 0:
                n, _ = ui.menue("App waehlen", [lade(ORDNER + x + ".json")["name"] for x in self.namen], self.namen.index(self.name))
                if n is not None:
                    self.oeffne(self.namen[n], self.halter)
                    self.speichere()
            elif i == 1:
                self.oeffne(self.name, "10" if self.halter == "50" else "50")
                self.speichere()
            elif i == 2:
                self.blind()
            elif i == 3:
                self.messen()
            elif i == 4:
                self.logging = not self.logging
            elif i == 5:
                n = [x for x in ("t", "s", "m0", "m", "c") if x in self.w]
                if n:
                    self.werte(n)
            elif i == 6:
                self.extra("kalibrieren")
            elif i == 7:
                ui.blaettern(self.p["name"] + " " + HALTER[self.halter], self.p["hilfe"][self.halter] + self.p["hilfe"]["alle"])
            elif i == 8:
                self.extra("led_test")
            elif i == 9:
                self.extra("sensoren")
            else:
                return
            gc.collect()


def run():
    App().run()
    import supervisor
    ui.zeige("Neustart ...")
    supervisor.reload()
