# ModulaFluor firmware - calibration, quality control, enrichment, help, tools.
import time
from mf import calib, core, measure, profile, screen
from mf.core import ui, loc, fmt

CAL_HEADER = ("timestamp_utc,app,analyte,point,concentration,unit,matrix,signal,raw,"
              "gain_x,integration_ms,quality_flag")
QC_HEADER = ("timestamp_utc,app,endpoint,target,measured,unit,deviation_pct,tolerance_pct,"
             "result,signal,temp_C,gain_x,integration_ms,quality_flag")
BACK = ("A to return", "A zurueck")


def storage_ok():
    try:
        core.require_writable_storage()
        return True
    except (OSError, RuntimeError) as error:
        print("CIRCUITPY write blocked:", error)
        screen.show_message([ui("Storage not writable", "Speicher schreibgesch."),
                             ui("Use Live while on USB", "Bei USB: Live nutzen"),
                             ui("For saving: eject drive", "Laufwerk auswerfen"), ui(*BACK)])
        return False


def show_error(result, title):
    screen.show_message([title, result["reason"], measure.error_hint(result["reason"]), ui(*BACK)])


def analyte_by_id(app, aid):
    for analyte in app["analytes"]:
        if analyte["id"] == aid:
            return analyte
    return None


def cal_summary(app, state, analyte):
    record = state["cal"].get(analyte["id"], {})
    model = calib.fit(record, measure.mode_of(analyte, app))
    if record.get("blank") is not None and record.get("sensor", profile.sensor_key(app)) != profile.sensor_key(app):
        return ui("other sensor", "anderer Sensor")
    if record.get("blank") is None:
        return ui("no blank", "kein Blindwert")
    if model is None:
        return ui("blank only", "nur Blindwert")
    text = "{} {}".format(model["n"] - 1, ui("std", "Std."))
    if model["r2"] is not None and model["n"] > 2:
        text += " R2 {:.4f}".format(model["r2"])
    return text


# ---------------------------------------------------------------- calibration
def capture(app, state, analyte, matrix=None, conc=None):
    """Measure a blank (conc None) or a standard and store it."""
    aid = analyte["id"]
    unit = analyte.get("unit", "")
    record = state["cal"].get(aid, {})
    is_blank = conc is None
    if not is_blank and record.get("blank") is None:
        screen.show_message([ui("Capture blank first", "Zuerst Blindwert messen"), "", ui(*BACK)])
        return
    if is_blank:
        prompt = ui("Insert {} blank", "{}-Blindwert einlegen").format(matrix)
    else:
        prompt = ui("Insert standard", "Standard einlegen")
    detail = "{}: {} {}".format(loc(analyte.get("label")), fmt(conc, 2) if conc is not None else "0", unit)
    if screen.ask([prompt, detail, ui("Matrix: ", "Matrix: ") + str(matrix or record.get("matrix", "")),
                   "", ui("A: measure  B: cancel", "A: messen  B: Abbruch")]) != "a":
        return
    if not storage_ok():
        return
    screen.show_lines([ui("Measuring ...", "Messe ...")])
    result = measure.measure_once(app, state)
    if not result["ok"]:
        show_error(result, ui("Calibration not saved", "Nicht gespeichert"))
        return
    signal = result["signal"]
    mode = measure.mode_of(analyte, app)
    if not is_blank:
        y_std = calib.transform(signal, record["blank"], mode)
        y_blank = calib.transform(record["blank"], record["blank"], mode)
        if y_std is None or y_std <= y_blank:
            screen.show_message([ui("Calibration rejected", "Kalibrierung verworfen"),
                                 ui("Standard not above blank", "Standard <= Blindwert"),
                                 ui("Check standard/LEDs", "Standard/LEDs pruefen"), ui(*BACK)])
            return
    sensor_flags = result["sensor_flags"]
    try:
        point = "BLANK" if is_blank else "STANDARD"
        core.append_log(app["id"] + "_cal", CAL_HEADER, [
            core.utc_timestamp(), app["id"], aid, point,
            core.csv_value(0.0 if is_blank else conc, 4), core.ascii_text(unit),
            matrix or record.get("matrix", ""), core.csv_value(signal, 7),
            result["raw"], state["gain"], state["ms"], ";".join(sensor_flags) or "OK"])
    except (OSError, RuntimeError) as error:
        print("Calibration CSV error:", error)
    previous = state["cal"].get(aid)
    if is_blank:
        # A new blank starts a new calibration, as in OF7.
        state["cal"][aid] = {"matrix": matrix, "blank": signal, "points": [],
                             "gain": state["gain"], "ms": state["ms"],
                             "sensor": profile.sensor_key(app), "date": core.utc_timestamp()}
    else:
        if (record.get("gain") != state["gain"] or record.get("ms") != state["ms"]
                or record.get("sensor", profile.sensor_key(app)) != profile.sensor_key(app)):
            screen.show_message([ui("Sensor/gain/time changed", "Sensor/Gain/Zeit geaendert"),
                                 ui("Capture new blank first", "Erst neuen Blindwert"), ui(*BACK)])
            return
        new_record = dict(record)
        new_record["points"] = [list(p) for p in record.get("points", [])]
        calib.add_point(new_record, conc, signal)
        new_record["std_conc"] = conc
        state["cal"][aid] = new_record
    if qc_uses(app, aid):
        reset_qc(state)
    if not profile.save_state(app, state):
        if previous is None:
            state["cal"].pop(aid, None)
        else:
            state["cal"][aid] = previous
        screen.show_message([ui("Settings not saved", "Nicht gespeichert"),
                             ui("Point in CSV only", "Punkt nur in CSV"), ui(*BACK)])
        return
    shown = "A: {:.4f}".format(calib.transform(signal, state["cal"][aid]["blank"], mode)) \
        if mode == "absorbance" and not is_blank else ui("Signal: ", "Signal: ") + "{:.5g}".format(signal)
    screen.show_message([ui("Calibration point saved", "Kal.-Punkt gespeichert"), shown,
                         loc(analyte.get("label")) + ": " + cal_summary(app, state, analyte), ui(*BACK)])


def point_list(app, state, analyte):
    record = state["cal"].get(analyte["id"], {})
    mode = measure.mode_of(analyte, app)
    lines = [ui("Matrix: ", "Matrix: ") + str(record.get("matrix", "--")),
             ui("Blank: ", "Blindwert: ") + ("--" if record.get("blank") is None
                                            else "{:.5g}".format(record["blank"]))]
    for conc, signal in record.get("points", []):
        y = calib.transform(signal, record.get("blank"), mode)
        lines.append("{} {}: {}".format(fmt(conc, 2), analyte.get("unit", ""),
                                        "--" if y is None else "{:.5g}".format(y)))
    model = calib.fit(record, mode)
    if model:
        lines.append("a={:.4g} b={:.4g}".format(model["a"], model["b"]))
        if model["r2"] is not None and model["n"] > 2:
            lines.append("R2={:.5f}".format(model["r2"]))
    lines.append(ui("Settings: ", "Einst.: ") + "{}x {} ms".format(record.get("gain", "--"), record.get("ms", "--")))
    screen.pager(loc(analyte.get("label")), lines)


def analyte_cal_menu(app, state, analyte):
    cal_cfg = analyte.get("cal", {})
    matrices = cal_cfg.get("blanks", ["H2O"])
    selection = 0
    while True:
        record = state["cal"].get(analyte["id"], {})
        std = float(record.get("std_conc", cal_cfg.get("default_std", 1.0)))
        unit = analyte.get("unit", "")
        entries = [ui("Blank ", "Blindwert ") + m for m in matrices]
        entries += [ui("Add standard", "Standard messen"),
                    ui("Points: ", "Punkte: ") + cal_summary(app, state, analyte),
                    ui("Delete standards", "Standards loeschen"), ui("Back", "Zurueck")]
        selection = screen.choose(loc(analyte.get("label")) + " " + unit, entries, selection)
        if selection is None or selection == len(entries) - 1:
            return
        if selection < len(matrices):
            capture(app, state, analyte, matrix=matrices[selection])
        elif selection == len(matrices):
            conc = screen.edit_number(ui("Std. conc. ", "Std.-Konz. ") + unit, std, 0.0001, 1000000.0,
                                      cal_cfg.get("decimals", 2))
            if conc is not None and conc > 0:
                capture(app, state, analyte, conc=conc)
        elif selection == len(matrices) + 1:
            point_list(app, state, analyte)
        elif selection == len(matrices) + 2:
            if record.get("points") and screen.ask([ui("Delete all standards?", "Alle Standards loeschen?"),
                                                    ui("Blank is kept", "Blindwert bleibt"), "",
                                                    ui("A: delete  B: cancel", "A: loeschen B: Abbruch")]) == "a":
                if storage_ok():
                    record["points"] = []
                    profile.save_state(app, state)


def calibration_menu(app, state):
    analytes = app["analytes"]
    if len(analytes) == 1:
        analyte_cal_menu(app, state, analytes[0])
        return
    selection = 0
    while True:
        entries = ["{}: {}".format(loc(a.get("label")), cal_summary(app, state, a)) for a in analytes]
        entries.append(ui("Back", "Zurueck"))
        selection = screen.choose(ui("Calibration", "Kalibrierung"), entries, selection)
        if selection is None or selection == len(analytes):
            return
        analyte_cal_menu(app, state, analytes[selection])


# ------------------------------------------------------------ quality control
def qc_uses(app, aid):
    return bool(app.get("qc")) and app["qc"].get("analyte") == aid


def reset_qc(state):
    if "qc" in state:
        state["qc"]["start"] = ""
        state["qc"]["end"] = ""


def ensure_qc_day(state):
    q = state.get("qc")
    if q is not None and q.get("date") != core.day_key():
        q["date"] = core.day_key()
        q["start"] = ""
        q["end"] = ""


def perform_qc(app, state, endpoint):
    ensure_qc_day(state)
    q = state["qc"]
    analyte = analyte_by_id(app, app["qc"]["analyte"])
    unit = analyte.get("unit", "")
    name = ui(endpoint, "Start" if endpoint == "Day-start" else "Ende")
    if screen.ask([name + " QC", loc(app["qc"].get("label")) or loc(analyte.get("label")),
                   ui("Target: ", "Soll: ") + "{} {}".format(fmt(q["target"], 1), unit),
                   ui("A: measure  B: cancel", "A: messen  B: Abbruch")]) != "a":
        return
    if not storage_ok():
        return
    result = measure.measure_once(app, state)
    target = float(q["target"])
    tolerance = float(q["tol"])
    measured = deviation = None
    if result["ok"]:
        measured = result["values"].get(analyte["id"])
        if measured is None:
            verdict = "NO_CAL"
        else:
            deviation = 100.0 * (measured - target) / target
            verdict = "PASS" if abs(deviation) <= tolerance else "FAIL"
    else:
        verdict = result["error_type"]
    try:
        own = analyte["id"].upper() + "_"
        flags = result["sensor_flags"] + [f for f in result["flags"] if f.startswith(own)]
        core.append_log(app["id"] + "_qc", QC_HEADER, [
            core.utc_timestamp(), app["id"], endpoint.upper(), core.csv_value(target, 3),
            core.csv_value(measured, 3), core.ascii_text(unit), core.csv_value(deviation, 2),
            core.csv_value(tolerance, 2), verdict, core.csv_value(result["signal"], 6),
            core.csv_value(result["temp"], 2), state["gain"], state["ms"], ";".join(flags) or "OK"])
    except (OSError, RuntimeError) as error:
        print("QC CSV error:", error)
    q["start" if endpoint == "Day-start" else "end"] = verdict
    q["date"] = core.day_key()
    profile.save_state(app, state)
    if not result["ok"]:
        show_error(result, name + ui(" QC invalid", " QC ungueltig"))
        return
    screen.show_message([name + " QC " + verdict,
                         ui("Measured: ", "Ist: ") + ("--" if measured is None else "{} {}".format(fmt(measured, 2), unit)),
                         ui("Target: ", "Soll: ") + "{} +/- {}%".format(fmt(target, 1), fmt(tolerance, 1)),
                         ui("Saved to QC CSV", "In QC-CSV gespeichert"), ui(*BACK)])


def qc_menu(app, state):
    selection = 0
    while True:
        ensure_qc_day(state)
        q = state["qc"]
        entries = [ui("Target: ", "Soll: ") + fmt(q["target"], 2),
                   ui("Tolerance %: ", "Toleranz %: ") + fmt(q["tol"], 1),
                   ui("Run day-start QC", "QC zum Start messen"),
                   ui("Run day-end QC", "QC zum Ende messen"),
                   ui("Today: ", "Heute: ") + "{} / {}".format(q["start"] or "--", q["end"] or "--"),
                   ui("Back", "Zurueck")]
        selection = screen.choose(ui("Quality control", "Qualitaetskontrolle"), entries, selection)
        if selection is None or selection == 5:
            return
        if selection in (0, 1):
            key = "target" if selection == 0 else "tol"
            value = screen.edit_number(entries[selection].split(":")[0], q[key],
                                       0.01 if key == "target" else 0.1,
                                       1000000.0 if key == "target" else 100.0, 2 if key == "target" else 1)
            if value is not None:
                q[key] = value
                reset_qc(state)
                profile.save_state(app, state)
        elif selection == 2:
            perform_qc(app, state, "Day-start")
        elif selection == 3:
            perform_qc(app, state, "Day-end")


# ----------------------------------------------------------------- enrichment
def enrichment_menu(app, state):
    e = state["enrich"]
    cfg = app["enrichment"]
    fields = (("sample_ml", ui("Sample mL", "Probe mL"), 0.0, 100000.0, 2),
              ("extract_ml", ui("Extract mL", "Extrakt mL"), 0.0, 10000.0, 2),
              ("recovery_pct", ui("Recovery %", "Wiederfindung %"), 1.0, 100.0, 1))
    selection = 0
    while True:
        entries = ["{}: {}".format(f[1], fmt(e[f[0]], f[4]) if e[f[0]] > 0 or f[0] == "recovery_pct"
                                   else ui("unset", "nicht gesetzt")) for f in fields]
        factor = calib.enrichment_factor(e)
        entries.append(ui("Factor: ", "Faktor: ") + ("--" if factor is None else "{:.2f}".format(1.0 / factor)))
        entries.append(ui("Back", "Zurueck"))
        selection = screen.choose(loc(cfg.get("label")) or "SPE", entries, selection)
        if selection is None or selection == 4:
            return
        if selection < 3:
            key, title, low, high, dec = fields[selection]
            value = screen.edit_number(title, e[key], low, high, dec)
            if value is not None:
                e[key] = value
                profile.save_state(app, state)
        else:
            screen.show_message([ui("Concentration factor", "Anreicherungsfaktor"),
                                 ui("Set both volumes first", "Beide Volumen setzen") if factor is None
                                 else "Vprobe/Vextrakt/WF = {:.2f}".format(1.0 / factor),
                                 ui("0 mL = no SPE", "0 mL = ohne SPE"), ui(*BACK)])


def factors_menu(app, state):
    items = app["derived"]
    selection = 0
    while True:
        entries = ["{}: {:.4f}".format(loc(d.get("label")), state["factors"][d["id"]]) for d in items]
        entries.append(ui("Back", "Zurueck"))
        selection = screen.choose(ui("Factors", "Faktoren"), entries, selection)
        if selection is None or selection == len(items):
            return
        item = items[selection]
        value = screen.edit_number(loc(item.get("label")), state["factors"][item["id"]], 0.0, 1000.0, 4)
        if value is not None:
            state["factors"][item["id"]] = value
            profile.save_state(app, state)


# ----------------------------------------------------------------- utilities
def show_help(app):
    lines = profile.help_lines(app)
    screen.pager(ui("Setup & procedure", "Aufbau & Ablauf"), lines)


def choose_app(current_id):
    screen.show_lines([ui("Reading profiles ...", "Lese Profile ...")])
    apps = profile.list_apps()
    if not apps:
        screen.show_message([ui("No profiles in /apps", "Keine Profile in /apps"), ui(*BACK)])
        return None
    entries = ["{} {}".format(group[:3], name) for app_id, name, group in apps]
    start = 0
    for index, item in enumerate(apps):
        if item[0] == current_id:
            start = index
    selection = screen.choose(ui("Application", "Applikation"), entries, start)
    return None if selection is None else apps[selection][0]


def sensor_check():
    from mf import sensors
    names = {0x29: "TSL2591", 0x39: "AS7343", 0x74: "AS7331", 0x70: "PCA9546 Mux", 0x41: "Dual-LED"}
    lines = []
    try:
        sensors.forget()
        mux = sensors.mux_present()
        found = sensors.scan()          # main bus, multiplexer ports closed
        if mux:
            found = list(found) + [0x70]
        for address in sorted(names):
            mark = "OK" if address in found else "--"
            lines.append("{} 0x{:02X} {}".format(mark, address, names[address]))
        code = sensors.dual_led(0)
        if code is not None:
            lines.append("LED-Board: {} nm".format(sensors.BOARDS[code]))
        if mux:
            for port in range(4):
                try:
                    sub = sensors.scan(port)
                    hits = [names[a] for a in sub if a in names and a != 0x70]
                    lines.append("Port {}: {}".format(port, ", ".join(hits) or "--"))
                except sensors.SensorError:
                    lines.append("Port {}: MUX_IO".format(port))
            sensors.select_mux(None)
            lines.append(ui("Port search: auto", "Port-Suche: auto"))
        sensors.forget()
    except (OSError, RuntimeError, sensors.SensorError) as error:
        lines.append("I2C: " + str(error))
    screen.pager(ui("Sensor check", "Sensoren pruefen"), lines)


def _days(year, month):
    if month == 2:
        return 29 if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0 else 28
    return 30 if month in (4, 6, 9, 11) else 31


def edit_clock():
    import rtc
    now = time.localtime()
    parts = list(now[:6]) if now[0] >= 2024 else [2026, 1, 1, 0, 0, 0]
    field = 0
    names = (ui("year", "Jahr"), ui("month", "Monat"), ui("day", "Tag"),
             ui("hour", "Stunde"), ui("minute", "Minute"), ui("second", "Sekunde"))
    while True:
        screen.show_lines([ui("Set UTC clock", "UTC-Uhr stellen"),
                           "{:04d}-{:02d}-{:02d}".format(parts[0], parts[1], parts[2]),
                           "{:02d}:{:02d}:{:02d} UTC".format(parts[3], parts[4], parts[5]),
                           ui("Field: ", "Feld: ") + names[field],
                           ui("LEFT/RIGHT: field", "LINKS/RECHTS: Feld"),
                           ui("UP/DOWN: change", "HOCH/RUNTER: aendern"),
                           ui("A: save  B: cancel", "A speichern  B Abbruch")])
        key = screen.wait_for_button()
        if key in ("left", "right"):
            field = (field + (1 if key == "right" else -1)) % 6
        elif key in ("up", "down"):
            step = 1 if key == "up" else -1
            if field == 0:
                parts[0] = min(2099, max(2024, parts[0] + step))
            elif field == 1:
                parts[1] = min(12, max(1, parts[1] + step))
            elif field == 2:
                parts[2] = min(_days(parts[0], parts[1]), max(1, parts[2] + step))
            else:
                parts[field] = (parts[field] + step) % (24 if field == 3 else 60)
            parts[2] = min(parts[2], _days(parts[0], parts[1]))
        elif key == "a":
            rtc.RTC().datetime = time.struct_time((parts[0], parts[1], parts[2], parts[3],
                                                   parts[4], parts[5], 0, 0, -1))
            screen.show_message([ui("UTC clock saved", "UTC-Uhr gespeichert"), core.utc_timestamp(), "", ui(*BACK)])
            return
        else:
            return
