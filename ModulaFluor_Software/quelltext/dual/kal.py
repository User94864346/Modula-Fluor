# Kalibrierung (Pufferreihe, Saeurereihe), LED-Test, Sensorpruefung
from dual import ui, mess, rech
from dual.app import EINGABEN


# --- Kalibrieren ----------------------------------------------------
def kalibrieren(app):
    typ = app.p["typ"]
    if typ == "absorbanz":
        ui.meldung("Kalibrierung", "", "fuer diese App nicht", "vorgesehen", "", "", "A weiter")
        return
    if typ == "mcp":
        return app.werte(("a", "b"), True)
    reihe = typ != "4pl"
    wahl = 0
    while True:
        wahl, _ = ui.menue("{} ({} Punkte)".format("Saeurereihe" if reihe else "Pufferreihe", len(app.punkte)),
                           ["Punkt messen", "Berechnen", "Letzten Punkt loeschen", "Alle Punkte loeschen", "Werte anzeigen"]
                           + (["Werte eingeben"] if reihe else []), wahl or 0)
        if wahl is None:
            return
        if wahl == 0:
            punkt(app, reihe)
        elif wahl == 1:
            berechne(app, reihe)
        elif wahl == 2:
            app.punkte = app.punkte[:-1]
            app.speichere()
        elif wahl == 3:
            if ui.meldung("Alle Punkte loeschen?", "", "", "", "", "", "A ja   B nein") == "a":
                app.punkte = []
                app.speichere()
        elif wahl == 4:
            if reihe:
                ui.meldung("pK {:.3f}".format(app.w["pk"]), "a {:.4f}".format(app.w["a"]), "b {:.4f}".format(app.w["b"]), "", "", "", "A weiter")
            elif app.kal:
                q = app.kal
                ui.meldung("F unten {:.4f}".format(q[0]), "F oben  {:.4f}".format(q[1]), "pH50    {:.3f}".format(q[2]),
                           "s       {:.3f}".format(q[3]), "", "", "A weiter")
            else:
                ui.meldung("Nicht kalibriert", "", "", "", "", "", "A weiter")
        else:
            app.werte(("a", "b", "pk"), True)


def punkt(app, reihe):
    if reihe:
        for n in ("m0", "m"):
            v = ui.zahl(EINGABEN[n][0], app.w[n], *EINGABEN[n][1:])
            if v is None:
                return
            app.w[n] = v
    else:
        soll = ui.zahl("pH des Puffers", app.punkte[-1][0] if app.punkte else 7.0, 2, 2, 12)
        if soll is None:
            return
    if ui.meldung("Kalibrierpunkt", "", "Loesung MIT Indikator", "einsetzen", "", "", "A messen   B zurueck") == "b":
        return
    a = app.absorbanz()
    if a is None:
        return
    if a[0] < 0.002 or a[0] + a[1] < 0.05:
        ui.meldung("Punkt verworfen", "", "Zu wenig Indikator", "", "", "", "A weiter")
        return
    w = app.w
    app.punkte.append([w["m0"], w["m"], w["c"], a[1] / a[0], w["s"], w["t"]] if reihe else [soll, a[1] / (a[0] + a[1])])
    app.speichere()
    ui.meldung("Punkt {} aufgenommen".format(len(app.punkte)), "A1 {:.4f}".format(a[0]), "A2 {:.4f}".format(a[1]), "", "", "", "A weiter")


def berechne(app, reihe):
    ui.zeige("Rechnet ...")
    try:
        if reihe:
            pk, m = rech.fit_pk(app.punkte, app.ph_von, app.p["werte"]["pk"])
            z = ["pK {:.3f}".format(pk), "TA im Mittel {:.0f}".format(m)]
        else:
            kal, ab = rech.fit_4pl(app.punkte)
            z = ["pH50 {:.3f}  s {:.2f}".format(kal[2], kal[3]), "F {:.3f} bis {:.3f}".format(kal[0], kal[1]),
                 "Abweichung max. {:.3f}".format(ab)]
    except (ValueError, ZeroDivisionError):
        ui.meldung("Nicht berechenbar", "", "Mindestens 4 Punkte mit", "verschiedenen Werten", "aufnehmen", "", "A weiter")
        return
    if ui.meldung(*(z + [""] * (6 - len(z)) + ["A uebernehmen B verwerfen"])) == "a":
        if reihe:
            app.w["pk"] = round(pk, 4)
        else:
            app.kal = kal
        app.kalibriert = True
        app.speichere()


def sensoren(app):
    try:
        da = mess.suche(app.i2c)
        b = mess.LEDs(app.i2c).board + " nm" if 0x41 in da else ""
    except (OSError, RuntimeError) as e:
        return app.fehler(e)
    ui.meldung(*["{} {}".format(n, "ok" if a in da else "-") for a, n in
                 ((0x41, "Dual-LED-Board 0x41:"), (0x39, "AS7343  0x39:"), (0x29, "TSL2591 0x29:"), (0x70, "PCA9546 0x70:"))]
               + ["LED-Board: " + b if b else "", "", "A weiter"])


def led_test(app):
    try:
        if 0x41 not in mess.suche(app.i2c):
            raise mess.Fehler("Dual-LED-Board fehlt")
        leds = mess.LEDs(app.i2c)
        try:
            for k in (1, 2):
                leds.an(k)
                ui.meldung("LED {} leuchtet".format(k), app.p["leds"][k - 1], "", "Nicht direkt in die", "LED blicken", "", "A weiter")
        finally:
            leds.aus()
    except (mess.Fehler, OSError, RuntimeError) as e:
        app.fehler(e)
