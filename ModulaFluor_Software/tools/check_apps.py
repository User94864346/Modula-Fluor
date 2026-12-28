"""Check ModulaFluor application profiles before copying them to the PyBadge.

Usage:  python check_apps.py <path-to-CIRCUITPY/apps>
"""
import json
import os
import sys

SENSORS = {
    "AS7331": {"channels": {"UVA", "UVB", "UVC"},
               "gains": {2 ** i for i in range(12)}, "times": {2 ** i for i in range(15)}},
    "TSL2591": {"channels": {"FULL", "IR", "VIS"},
                "gains": {1, 25, 428, 9876}, "times": {100, 200, 300, 400, 500, 600}},
    "AS7343": {"channels": {"F1", "F2", "FZ", "F3", "F4", "F5", "FY", "FXL", "F6", "F7", "F8", "NIR", "VIS"},
               "gains": {0.5, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048},
               "times": {10, 20, 50, 100, 200, 400, 800}},
}
METHODS = {"absorbance", "fluorescence", "nephelometry"}


def check_sensor(sensor, errors, warnings):
    spec = SENSORS.get(sensor.get("type"))
    if not spec:
        errors.append("unknown sensor type {!r}".format(sensor.get("type")))
    else:
        if sensor.get("channel") not in spec["channels"]:
            errors.append("channel {!r} not available on {}".format(sensor.get("channel"), sensor["type"]))
        if sensor.get("gain") not in spec["gains"]:
            warnings.append("gain {} will snap to the nearest allowed value".format(sensor.get("gain")))
        if sensor.get("integration_ms") not in spec["times"]:
            warnings.append("integration {} ms will snap".format(sensor.get("integration_ms")))
    divider = sensor.get("divider")
    if divider is not None:
        if sensor.get("type") != "AS7331":
            errors.append("divider is only available on the AS7331")
        elif divider != "auto" and divider not in range(8):
            errors.append('divider must be null, "auto" or 0-7')
    mux = sensor.get("mux")
    if mux is not None and mux not in (0, 1, 2, 3):
        errors.append("mux must be null or 0-3")


def check(path):
    errors, warnings = [], []
    with open(path, encoding="utf-8") as handle:
        app = json.load(handle)
    name = os.path.basename(path)
    if app.get("id") + ".json" != name:
        errors.append("id must match the file name")
    if app.get("method") not in METHODS:
        errors.append("method must be one of " + ", ".join(sorted(METHODS)))
    options = app.get("sensor_options") or [app.get("sensor", {})]
    if app.get("sensor_options") and app.get("sensor"):
        warnings.append("sensor is ignored when sensor_options is set")
    for sensor in options:
        check_sensor(sensor, errors, warnings)
    if app.get("led") not in (None, 1, 2):
        errors.append("led must be 1 or 2 (dual LED board) or missing")
    if app.get("led_board", 0) not in (0, 1, 2):
        errors.append("led_board must be 0 (527/660), 1 (430/590) or 2 (430/575)")
    ids = [a.get("id") for a in app.get("analytes", [])]
    if not ids:
        errors.append("at least one analyte is required")
    if len(set(ids)) != len(ids):
        errors.append("analyte ids must be unique")
    for item in app.get("derived", []):
        if item.get("from") not in ids:
            errors.append("derived {} refers to unknown analyte".format(item.get("id")))
    qc = app.get("qc")
    if qc and qc.get("analyte") not in ids:
        errors.append("qc.analyte must be one of the analytes")
    if app.get("primary") and app["primary"] not in ids:
        errors.append("primary must be one of the analytes")
    setup = app.get("setup", {})
    for key in ("holder", "led", "em_filter", "steps"):
        if not setup.get(key):
            warnings.append("help field setup.{} is empty".format(key))
    size = os.path.getsize(path)
    if size > 6000:
        warnings.append("file is {} bytes; keep profiles small for the PyBadge RAM".format(size))
    return app, errors, warnings


def main(folder):
    bad = 0
    seen = {}
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        try:
            app, errors, warnings = check(os.path.join(folder, name))
        except (ValueError, OSError) as error:
            print("FEHLER", name, error)
            bad += 1
            continue
        if app.get("id") in seen:
            errors.append("id also used in " + seen[app["id"]])
        seen[app.get("id")] = name
        status = "FEHLER" if errors else ("Hinweis" if warnings else "OK")
        print("{:8s} {}".format(status, name))
        for text in errors + warnings:
            print("         - " + text)
        bad += bool(errors)
    print("\n{} Profile geprueft, {} mit Fehlern".format(len(seen), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "apps"))
