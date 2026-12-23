# ModulaFluor firmware - shared helpers: settings, language, storage, time, CSV.
import json
import os
import time
import storage

BUILD = "2026-12-22 MF1.1"
SETTINGS_PATH = "/mf_settings.json"
APPS_DIR = "/apps"
CAL_DIR = "/cal"
DATA_DIR = "/data"

DEFAULTS = {"ui_language": "de", "live_mode": True, "last_app": ""}
settings = dict(DEFAULTS)


def load_json(path, default=None):
    try:
        with open(path, "r") as handle:
            return json.load(handle)
    except OSError:
        return default
    except (ValueError, TypeError) as error:
        print("JSON error", path, error)
        return default


def load_settings():
    data = load_json(SETTINGS_PATH, None)
    if isinstance(data, dict):
        settings.update(data)


def lang():
    return "de" if settings.get("ui_language") == "de" else "en"


def ui(en, de):
    return de if lang() == "de" else en


_TRANSLIT = (("\u00e4", "ae"), ("\u00f6", "oe"), ("\u00fc", "ue"), ("\u00c4", "Ae"),
             ("\u00d6", "Oe"), ("\u00dc", "Ue"), ("\u00df", "ss"), ("\u00b5", "u"),
             ("\u00b0", " deg"), ("\u00b2", "2"), ("\u00b3", "3"), ("\u2013", "-"),
             ("\u2014", "-"), ("\u2192", "->"), ("\u00b1", "+/-"), ("\u0394", "d"),
             ("\u2264", "<="), ("\u2265", ">="), ("\u00d7", "x"), ("\u201e", '"'),
             ("\u201c", '"'), ("\u2019", "'"), ("\u2009", " "), ("\u00a0", " "))


def ascii_text(text):
    # The built-in terminal font has ASCII only.
    text = str(text)
    for old, new in _TRANSLIT:
        if old in text:
            text = text.replace(old, new)
    return "".join(ch if 32 <= ord(ch) < 127 else "?" for ch in text)


def loc(value):
    # Profile texts may be a plain string or {"de": ..., "en": ...}.
    if isinstance(value, dict):
        return value.get(lang()) or value.get("de") or value.get("en") or ""
    return "" if value is None else value


def storage_writable():
    return not storage.getmount("/").readonly


def require_writable_storage():
    if storage.getmount("/").readonly:
        storage.remount("/", readonly=False)
    if storage.getmount("/").readonly:
        raise OSError("CIRCUITPY is read-only to the PyBadge")


def save_json(path, data, try_remount=True):
    try:
        if try_remount:
            require_writable_storage()
        elif storage.getmount("/").readonly:
            print("Kept in RAM (USB read-only):", path)
            return False
        with open(path, "w") as handle:
            json.dump(data, handle)
        return True
    except (OSError, RuntimeError) as error:
        print("Could not save", path, error)
        return False


def save_settings(try_remount=True):
    return save_json(SETTINGS_PATH, settings, try_remount)


def ensure_dir(path):
    try:
        os.stat(path)
    except OSError:
        os.mkdir(path)


def utc_timestamp():
    t = time.localtime()
    if t[0] < 2024:
        return ""
    return "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}Z".format(t[0], t[1], t[2], t[3], t[4], t[5])


def rtc_is_set():
    return bool(utc_timestamp())


def day_key():
    stamp = utc_timestamp()
    return stamp[:10] if stamp else "CLOCK_UNSET"


def csv_value(value, digits=None):
    if value is None:
        return ""
    if digits is not None:
        return ("{: ." + str(digits) + "f}").format(value).strip()
    return str(value)


def csv_row(values):
    return ",".join([csv_value(v) for v in values]) + "\r\n"


def next_csv_path(prefix, header):
    ensure_dir(DATA_DIR)
    index = 0
    while True:
        path = "{}/{}{}.csv".format(DATA_DIR, prefix, index)
        try:
            os.stat(path)
            index += 1
        except OSError:
            with open(path, "w") as handle:
                handle.write(header + "\r\n")
            return path


def append_log(name, header, values):
    """Append to one running file per app and purpose, e.g. /data/pak_naph_cal.csv."""
    ensure_dir(DATA_DIR)
    path = "{}/{}.csv".format(DATA_DIR, name)
    try:
        os.stat(path)
    except OSError:
        with open(path, "w") as handle:
            handle.write(header + "\r\n")
    append_csv(path, values)


def column(text):
    return ascii_text(text).replace("/", "_").replace(" ", "_")


def append_csv(path, values):
    with open(path, "a") as handle:
        handle.write(csv_row(values))


def fmt(value, decimals=2):
    if value is None:
        return "--"
    return ("{:." + str(decimals) + "f}").format(value)
