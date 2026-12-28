# ModulaFluor firmware - start-up, migration from PAK-FluoroQuant OF7, main menu.
import gc
from mf import core, measure, menus, profile, screen, sensors, session
from mf.core import ui, loc

OLD_SETTINGS = "/pak_settings.json"
_migrated = {}
_menu = {"selection": 0}


def migrate_of7():
    """Take over language, mode and the PAK calibration from OF7 once."""
    old = core.load_json(OLD_SETTINGS, None)
    if not isinstance(old, dict):
        return
    if core.load_json(core.SETTINGS_PATH, None) is None:
        core.settings["ui_language"] = old.get("ui_language", "en")
        core.settings["live_mode"] = old.get("live_mode", True)
        core.settings["last_app"] = "pak_naph"
    if core.load_json(profile.state_path("pak_naph"), None) is not None:
        return
    gi = old.get("gain_index")
    ii = old.get("integration_index")
    gain = 2 ** gi if type(gi) is int and 0 <= gi <= 11 else 2048
    ms = 2 ** ii if type(ii) is int and 0 <= ii <= 14 else 64

    def record(prefix, matrix):
        blank = old.get(prefix + "_blank_signal")
        if blank is None:
            return None
        rec = {"matrix": matrix, "blank": blank, "points": [], "gain": gain, "ms": ms,
               "sensor": "AS7331:UVA", "date": "OF7"}
        std = old.get(prefix + "_standard_signal")
        conc = float(old.get(prefix + "_standard_ug_l", 250.0))
        if std is not None:
            rec["points"] = [[conc, std]]
        rec["std_conc"] = conc
        return rec

    cal = {}
    nap = record("nap", "H2O" if old.get("nap_blank_matrix") == "H2O" else "EtOH")
    trp = record("trp", "H2O")
    if nap:
        cal["nap"] = nap
    if trp:
        cal["trp"] = trp
    state = {"gain": gain, "ms": ms, "cal": cal,
             "qc": {"target": old.get("qc_target_ug_l", 100.0), "tol": old.get("qc_tolerance_pct", 10.0),
                    "date": old.get("qc_date", ""), "start": old.get("qc_start_result", ""),
                    "end": old.get("qc_end_result", "")},
             "enrich": {"sample_ml": old.get("spe_sample_ml", 0.0), "extract_ml": old.get("spe_extract_ml", 0.0),
                        "recovery_pct": old.get("spe_recovery_pct", 100.0)},
             "factors": {"trp_naph": old.get("trp_to_nap_factor", 0.251)}}
    if profile.save_state({"id": "pak_naph"}, state):
        core.save_settings()
        print("OF7 calibration migrated to", profile.state_path("pak_naph"))
    else:
        # USB holds the drive: use the OF7 values in RAM and retry next start.
        _migrated["pak_naph"] = state


def open_app(app_id):
    try:
        app = profile.load(app_id)
    except OSError as error:
        print(error)
        return None, None
    if app_id in _migrated and core.load_json(profile.state_path(app_id), None) is None:
        app["_preset"] = _migrated[app_id]
    state = profile.load_state(app)
    gc.collect()
    return app, state


def change_setting(app, state, field, step):
    device = sensors.get(app["sensor"]["type"], app["sensor"].get("mux"))
    options = device.gains if field == "gain" else device.times
    current = sensors.nearest(options, state[field])
    index = min(len(options) - 1, max(0, options.index(current) + step))
    if options[index] != state[field]:
        state[field] = options[index]
        menus.reset_qc(state)
        profile.save_state(app, state, try_remount=False)


def main_menu(app, state):
    """Return 'run', or 'switch' to pick another application."""
    selection = _menu["selection"]
    while True:
        if app.get("led"):
            try:
                profile.sync_board(app, state, sensors.dual_led(0) is not None)
            except sensors.SensorError as error:
                print("LED board:", error.reason)
        menus.ensure_qc_day(state)
        live = core.settings.get("live_mode") is not False
        items = [("app", ui("App: ", "App: ") + loc(app.get("short") or app.get("name")))]
        if len(app.get("sensor_options") or []) > 1:
            items.append(("sensor", "Sensor: {} {}{}".format(
                app["sensor"]["type"], app["sensor"]["channel"],
                " L{}".format(app["led"]) if app.get("_board") else "")))
        items += [
                 ("run", ui("Open measurement series", "Messreihe oeffnen")),
                 ("mode", ui("Mode: ", "Modus: ") + ("Live" if live else "Logging")),
                 ("gain", ui("Gain: {}x", "Verstaerkung: {}x").format(state["gain"])),
                 ("ms", "Integration: {} ms".format(state["ms"])),
                 ("cal", ui("Calibration", "Kalibrierung"))]
        if app.get("qc"):
            items.append(("qc", ui("Quality control", "Qualitaetskontrolle")))
        if app.get("enrichment"):
            items.append(("spe", loc(app["enrichment"].get("label")) or "SPE"))
        if app["derived"]:
            items.append(("fac", ui("Factors", "Faktoren")))
        items += [("help", ui("Setup & procedure", "Aufbau & Ablauf")),
                  ("lang", ui("Language: English", "Sprache: Deutsch")),
                  ("clock", ui("Set UTC clock", "UTC-Uhr stellen")),
                  ("check", ui("Sensor check", "Sensoren pruefen"))]
        entries = [item[1] for item in items]
        selection = min(selection, len(items) - 1)
        tag = items[selection][0]
        hint = ui("L/R edit  U/D move", "L/R +/-  O/U Navi") if tag in ("gain", "ms", "sensor") else None
        screen.draw_menu("ModulaFluor", entries, selection, hint)
        key = screen.wait_for_button()
        if key == "up":
            selection = (selection - 1) % len(items)
            continue
        if key == "down":
            selection = (selection + 1) % len(items)
            continue
        if key == "b":
            continue
        if tag in ("gain", "ms"):
            change_setting(app, state, tag, -1 if key == "left" else 1)
            continue
        if tag == "sensor":
            if key in ("a", "left", "right"):
                count = len(app["sensor_options"])
                step = -1 if key == "left" else 1
                profile.select_sensor(app, state, (state.get("sensor_idx", 0) + step) % count)
                menus.reset_qc(state)
                profile.save_state(app, state, try_remount=False)
            continue
        if key != "a" and tag not in ("mode", "lang"):
            continue
        _menu["selection"] = selection
        if tag == "app":
            _menu["selection"] = 0
            return "switch"
        if tag == "run":
            return "run"
        if tag == "mode":
            core.settings["live_mode"] = not live
            core.save_settings(try_remount=False)
        elif tag == "lang":
            core.settings["ui_language"] = ui("de", "en")
            core.save_settings(try_remount=False)
        elif tag == "cal":
            menus.calibration_menu(app, state)
        elif tag == "qc":
            menus.qc_menu(app, state)
        elif tag == "spe":
            menus.enrichment_menu(app, state)
        elif tag == "fac":
            menus.factors_menu(app, state)
        elif tag == "help":
            menus.show_help(app)
        elif tag == "clock":
            menus.edit_clock()
        elif tag == "check":
            menus.sensor_check()


def check_ready(app, state):
    """Warn about missing calibration or changed settings before a series."""
    missing = []
    changed = False
    from mf import calib
    for analyte in app["analytes"]:
        record = state["cal"].get(analyte["id"], {})
        if (calib.fit(record, measure.mode_of(analyte, app)) is None
                or record.get("sensor", profile.sensor_key(app)) != profile.sensor_key(app)):
            missing.append(loc(analyte.get("label")))
        elif record.get("gain") != state["gain"] or record.get("ms") != state["ms"]:
            changed = True
    if not missing and not changed:
        return True
    lines = [ui("Calibration check", "Kalibrierung pruefen")]
    if missing:
        lines += [ui("Missing: ", "Fehlt: ") + ", ".join(missing)]
    if changed:
        lines += [ui("Cal. used other gain/time", "Kal. mit anderer Gain/Zeit")]
    lines += [ui("Results limited/flagged", "Ergebnis eingeschraenkt"), "",
              ui("A: continue  B: back", "A: weiter  B: zurueck")]
    return screen.ask(lines) == "a"


def run():
    core.load_settings()
    migrate_of7()
    screen.splash("ModulaFluor " + core.BUILD[-3:])
    print("ModulaFluor", core.BUILD)
    app_id = core.settings.get("last_app") or ""
    app = state = None
    if app_id:
        app, state = open_app(app_id)
    while True:
        if app is None:
            chosen = menus.choose_app(app_id)
            if chosen is None:
                continue
            app, state = open_app(chosen)
            if app is None:
                screen.show_message([ui("Profile not readable", "Profil nicht lesbar"), chosen,
                                     ui("A to return", "A zurueck")])
                continue
            app_id = chosen
            core.settings["last_app"] = app_id
            core.save_settings(try_remount=False)
            title = screen.wrap(loc(app.get("name")))[:3]
            if screen.ask(title + [profile.method_name(app.get("method")), "",
                                   ui("A: show setup help", "A: Aufbau-Hilfe zeigen"),
                                   ui("B: skip", "B: ueberspringen")]) == "a":
                menus.show_help(app)
        action = main_menu(app, state)
        if action == "switch":
            app = state = None
            gc.collect()
        elif action == "run" and check_ready(app, state):
            session.run(app, state, core.settings.get("live_mode") is not False)
