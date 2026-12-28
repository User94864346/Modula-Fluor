# ModulaFluor firmware - measurement engine without any display code.
# measure_once() is the single entry point that the menus use today and that a
# later Bluetooth/serial command interface can call unchanged.
import time
from mf import calib, core, profile, sensors

LED_SETTLE = 0.35   # s, light of the dual LED board before the reading


def sensor_for(app, state):
    cfg = app["sensor"]
    device = sensors.get(cfg["type"], cfg.get("mux"))
    gain = sensors.nearest(device.gains, state.get("gain") or device.gains[-1])
    ms = sensors.nearest(device.times, state.get("ms") or device.times[0])
    device.configure(gain, ms, cfg.get("divider"))
    return device


def read_signal(app, state):
    """Return (reading dict, None) or (None, SensorError)."""
    led = app.get("led")
    code = None
    try:
        device = sensor_for(app, state)
        if led:
            board = app.get("_board", False)
            code = sensors.dual_led(led)
            if code not in (None, 3, app.get("led_board", 0)):
                raise sensors.SensorError("LED_WRONG")
            if (code is not None) != board:
                # Board plugged or removed: calibrations differ, so go back to the menu.
                raise sensors.SensorError("LED_BOARD")
            if board:
                time.sleep(LED_SETTLE)
        reading = device.read(app["sensor"]["channel"])
        if code == 3:
            reading["warnings"].append("LED_UNMARKED")
        return reading, None
    except sensors.SensorError as error:
        if error.reason in ("SENSOR_IO", "TIMEOUT", "MUX_IO"):
            # MF1.1: the module may have been moved to another port - search again next time.
            sensors.forget()
        return None, error
    finally:
        if led:
            try:
                sensors.dual_led(0)
            except sensors.SensorError:
                pass


def sensor_unit(app):
    return "uW/cm2" if app["sensor"]["type"] == "AS7331" else "cnt"


def mode_of(analyte, app):
    return analyte.get("transform") or ("absorbance" if app.get("method") == "absorbance" else "signal")


def spe_active(state):
    e = state.get("enrich") or {}
    return float(e.get("sample_ml", 0.0)) > 0 and float(e.get("extract_ml", 0.0)) > 0


def evaluate(app, state, signal, zero=None, flags=None):
    """Convert one signal into all analyte, enriched and derived values."""
    if flags is None:
        flags = []
    values = {}
    enriched = {}
    absorbance = None
    factor = calib.enrichment_factor(state.get("enrich")) if app.get("enrichment") else None
    sensor_key = profile.sensor_key(app)
    for analyte in app["analytes"]:
        aid = analyte["id"]
        record = state["cal"].get(aid, {})
        mode = mode_of(analyte, app)
        tag = aid.upper()
        if record.get("sensor", sensor_key) != sensor_key:
            # A calibration never carries over to another sensor or channel.
            values[aid] = None
            flags.append(tag + "_CAL_OTHER_SENSOR")
            continue
        model = calib.fit(record, mode)
        if model is None:
            values[aid] = None
            flags.append(tag + "_UNCALIBRATED")
            continue
        reference = zero if (zero is not None and mode == "absorbance") else record.get("blank")
        y = calib.transform(signal, reference, mode)
        if mode == "absorbance" and absorbance is None:
            absorbance = y
        conc = calib.concentration(y, model)
        values[aid] = conc
        if record.get("gain") != state.get("gain") or record.get("ms") != state.get("ms"):
            flags.append(tag + "_CAL_SETTINGS_CHANGED")
        if conc is not None:
            if conc < 0:
                flags.append(tag + "_BELOW_BLANK")
            elif conc > model["cmax"] * 1.05:
                flags.append(tag + "_ABOVE_CAL")
        if analyte.get("enrich") and app.get("enrichment"):
            # Volumes of 0 mean "no SPE": report the direct value, as in OF7.
            if not spe_active(state):
                flags.append("SPE_UNSET")
            elif factor is None:
                enriched[aid] = None
            elif conc is not None:
                enriched[aid] = conc * factor * float(app["enrichment"].get("scale", 1.0))
    derived = {}
    for item in app["derived"]:
        base = values.get(item["from"])
        rate = state["factors"].get(item["id"], item.get("factor", 1.0))
        derived[item["id"]] = None if base is None else base * float(rate)
    return {"values": values, "enriched": enriched, "derived": derived,
            "absorbance": absorbance, "flags": flags}


def measure_once(app, state, zero=None):
    reading, error = read_signal(app, state)
    flags = []
    if not core.rtc_is_set():
        flags.append("CLOCK_UNSET")
    if error is not None:
        kind = "OVERFLOW" if error.overflow else "MEAS_ERROR"
        flags.extend([kind, error.reason])
        return {"ok": False, "reason": error.reason, "error_type": kind, "signal": None,
                "raw": None, "temp": None, "values": {}, "enriched": {}, "derived": {},
                "absorbance": None, "flags": flags, "sensor_flags": list(flags)}
    flags.extend(reading["warnings"])
    sensor_flags = list(flags)
    result = evaluate(app, state, reading["signal"], zero, flags)
    result["sensor_flags"] = sensor_flags
    result.update({"ok": True, "reason": None, "error_type": None,
                   "signal": reading["signal"], "raw": reading["raw"], "temp": reading["temp"]})
    return result


def error_hint(reason):
    ui = core.ui
    return {
        "ADCOF": ui("Test lower gain", "Gain reduzieren"),
        "UVA_SAT": ui("Test shorter time", "Zeit verkuerzen"),
        "SAT": ui("Lower gain or time", "Gain/Zeit senken"),
        "OUTCONVOF": ui("Check sensor mode", "Sensormodus pruefen"),
        "TIMEOUT": ui("Check sensor / I2C", "Sensor / I2C pruefen"),
        "NO_NEW_DATA": ui("No fresh conversion", "Kein neuer Messwert"),
        "SENSOR_IO": ui("Check module/I2C", "Modul/I2C pruefen"),
        "MUX_IO": ui("Check I2C multiplexer", "I2C-Multiplexer pruefen"),
        "LED_WRONG": ui("Wrong LED board", "Falsches LED-Board"),
        "LED_BOARD": ui("Go back to main menu", "Zurueck ins Hauptmenue"),
        "LOW_MEMORY": ui("Low memory: restart", "Speicher voll: Neustart"),
        "DRIVER_MISSING": ui("Driver missing in /lib", "Treiber fehlt in /lib"),
        "UNKNOWN_SENSOR": ui("Check profile sensor", "Sensor im Profil pruefen"),
    }.get(reason, ui("See serial log", "Serielles Log ansehen"))
