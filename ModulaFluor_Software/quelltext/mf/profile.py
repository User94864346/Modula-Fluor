# ModulaFluor firmware - application profiles (/apps/*.json), per-app state
# (/cal/<id>.json) and on-device help pages built from the profile.
import gc
import os
from mf import core
from mf.core import loc, ui

METHODS = {
    "absorbance": ("Photometry", "Photometrie"),
    "fluorescence": ("Fluorometry", "Fluorometrie"),
    "nephelometry": ("Turbidimetry", "Turbidimetrie"),
}


def method_name(method):
    pair = METHODS.get(method, (method, method))
    return ui(pair[0], pair[1])


def list_apps():
    """Return [(id, short name, group)] sorted by order; reads one file at a time."""
    found = []
    try:
        names = os.listdir(core.APPS_DIR)
    except OSError:
        names = []
    for name in names:
        if not name.endswith(".json") or name.startswith("."):
            continue
        data = core.load_json(core.APPS_DIR + "/" + name)
        if isinstance(data, dict) and data.get("id"):
            found.append((data.get("order", 99), data.get("group", ""), data["id"],
                          loc(data.get("short") or data.get("name"))))
        data = None
        gc.collect()
    found.sort()
    return [(item[2], item[3], item[1]) for item in found]


def load(app_id):
    data = core.load_json("{}/{}.json".format(core.APPS_DIR, app_id))
    if not isinstance(data, dict):
        raise OSError("profile missing: " + app_id)
    options = data.get("sensor_options")
    if options:
        data["sensor"] = dict(options[0])
    data.setdefault("sensor", {}).setdefault("mux", None)
    data.setdefault("analytes", [])
    data.setdefault("derived", [])
    gc.collect()
    return data


def state_path(app_id):
    return "{}/{}.json".format(core.CAL_DIR, app_id)


def load_state(app):
    state = core.load_json(state_path(app["id"]), None)
    if not isinstance(state, dict):
        state = app.pop("_preset", None) or {}
    options = app.get("sensor_options")
    if options:
        index = state.get("sensor_idx", 0)
        if type(index) is not int or not 0 <= index < len(options):
            index = 0
        state["sensor_idx"] = index
        app["sensor"] = dict(options[index])
        app["sensor"].setdefault("mux", None)
    app["_board"] = bool(app.get("led") and state.get("board"))
    sensor = app["sensor"]
    state.setdefault("gain", sensor.get("gain"))
    state.setdefault("ms", sensor.get("integration_ms"))
    state.setdefault("cal", {})
    qc = app.get("qc")
    if qc:
        q = state.setdefault("qc", {})
        q.setdefault("target", qc.get("target", 100.0))
        q.setdefault("tol", qc.get("tolerance_pct", 10.0))
        for key in ("date", "start", "end"):
            q.setdefault(key, "")
    if app.get("enrichment"):
        e = state.setdefault("enrich", {})
        e.setdefault("sample_ml", 0.0)
        e.setdefault("extract_ml", 0.0)
        e.setdefault("recovery_pct", 100.0)
    factors = state.setdefault("factors", {})
    for item in app["derived"]:
        factors.setdefault(item["id"], item.get("factor", 1.0))
    return state


def sensor_key(app):
    key = "{}:{}".format(app["sensor"].get("type"), app["sensor"].get("channel"))
    return key + ":LED{}".format(app["led"]) if app.get("_board") else key


def _settings(state):
    return {"gain": state.get("gain"), "ms": state.get("ms"), "cal": state.get("cal", {})}


def sync_board(app, state, present):
    """Dual LED board plugged or removed: swap gain, time and calibration, because
    values from a single LED board are not valid for it (and the other way round)."""
    if present == app.get("_board", False):
        return
    memory = state.setdefault("sensor_settings", {})
    memory[sensor_key(app)] = _settings(state)
    app["_board"] = state["board"] = present
    saved = memory.get(sensor_key(app)) or {}
    state["gain"] = saved.get("gain") or state["gain"]
    state["ms"] = saved.get("ms") or state["ms"]
    state["cal"] = saved.get("cal") or {}


def select_sensor(app, state, index):
    """Switch to another allowed sensor. Gain, time and calibration are kept
    per sensor, so switching back restores the earlier calibration."""
    options = app.get("sensor_options") or []
    if not 0 <= index < len(options):
        return
    memory = state.setdefault("sensor_settings", {})
    memory[sensor_key(app)] = _settings(state)
    state["sensor_idx"] = index
    app["sensor"] = dict(options[index])
    app["sensor"].setdefault("mux", None)
    saved = memory.get(sensor_key(app)) or {}
    state["gain"] = saved.get("gain") or app["sensor"].get("gain")
    state["ms"] = saved.get("ms") or app["sensor"].get("integration_ms")
    state["cal"] = saved.get("cal") or {}


def save_state(app, state, try_remount=True):
    try:
        if try_remount:
            core.require_writable_storage()
        core.ensure_dir(core.CAL_DIR)
    except (OSError, RuntimeError) as error:
        print("State dir:", error)
        return False
    return core.save_json(state_path(app["id"]), state, try_remount)


HELP_FIELDS = (
    ("holder", "Cuvette holder", "Kuevettenhalter"),
    ("cuvette", "Cuvette", "Kuevette"),
    ("led", "LED(s)", "LED(s)"),
    ("ex_filter", "Ex filter", "Ex-Filter"),
    ("em_filter", "Em filter", "Em-Filter"),
    ("range", "Range", "Messbereich"),
    ("reagents", "Reagents", "Reagenzien"),
    ("standards", "Standards", "Standards"),
    ("options", "Options", "Optionen"),
)


def help_lines(app):
    from mf.screen import wrap
    setup = app.get("setup", {})
    sensor = app["sensor"]
    lines = wrap(loc(app.get("name")))
    lines.extend(wrap(method_name(app.get("method")) + (" | " + loc(app["status"]) if app.get("status") else "")))
    lines.append("")
    lines.extend(wrap(ui("Sensor: ", "Sensor: ") + "{} {}".format(sensor.get("type"), sensor.get("channel"))
                      + (" Mux {}".format(sensor["mux"]) if sensor.get("mux") not in (None, "auto") else " Mux auto")))
    others = ["{} {}".format(o.get("type"), o.get("channel")) for o in app.get("sensor_options", [])
              if o.get("type") != sensor.get("type") or o.get("channel") != sensor.get("channel")]
    if others:
        lines.extend(wrap(ui("Also possible: ", "Alternativ: ") + ", ".join(others), indent="  "))
    lines.extend(wrap(ui("Parameter: ", "Parameter: ") + ", ".join(
        "{} [{}]".format(loc(a.get("label")), a.get("unit", "")) for a in app["analytes"])))
    for key, en, de in HELP_FIELDS:
        text = loc(setup.get(key))
        if text:
            lines.extend(wrap(ui(en, de) + ": " + text, indent="  "))
    steps = setup.get("steps")
    if steps:
        steps = steps.get(core.lang()) or steps.get("de") if isinstance(steps, dict) else steps
        lines.append("")
        lines.append(ui("Procedure:", "Durchfuehrung:"))
        for number, step in enumerate(steps, 1):
            lines.extend(wrap("{}. {}".format(number, step), indent="   "))
    manual = loc(setup.get("manual"))
    if manual:
        lines.append("")
        lines.extend(wrap(ui("Manual: ", "Handbuch: ") + manual))
    return lines
