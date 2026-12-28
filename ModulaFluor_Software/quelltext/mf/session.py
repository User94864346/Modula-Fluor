# ModulaFluor firmware - measurement series (Live or Logging).
import time
from mf import core, measure, menus, screen
from mf.core import ui, loc, fmt


def primary(app):
    aid = app.get("primary")
    if aid:
        return aid
    for analyte in app["analytes"]:
        if analyte.get("role") != "qc":
            return analyte["id"]
    return app["analytes"][0]["id"] if app["analytes"] else None


def csv_header(app):
    cols = ["measurement_no", "timestamp_utc", "elapsed_s", "mode", "app", "sensor", "channel",
            "gain_x", "integration_ms", "raw", "signal_" + core.column(measure.sensor_unit(app)), "absorbance",
            "zero_signal", "sensor_temp_C"]
    for a in app["analytes"]:
        cols.append("{}_{}".format(a["id"], core.column(a.get("unit", ""))))
        if a.get("enrich") and app.get("enrichment"):
            cols.append("{}_sample_{}".format(a["id"], core.column(app["enrichment"].get("unit", ""))))
    for d in app["derived"]:
        cols.append(d["id"])
    if app.get("difference"):
        cols += ["reference_" + str(primary(app)), "difference_" + str(primary(app))]
    cols.append("quality_flag")
    if app.get("enrichment"):
        cols += ["spe_sample_ml", "spe_extract_ml", "spe_recovery_pct"]
    for d in app["derived"]:
        cols.append(d["id"] + "_factor")
    cols.append("dual_led")
    return ",".join(cols)


def csv_values(app, state, number, elapsed, mode, r, zero, reference, difference):
    row = [number, core.utc_timestamp(), core.csv_value(elapsed, 3), mode, app["id"],
           app["sensor"]["type"], app["sensor"]["channel"], state["gain"], state["ms"],
           r["raw"], core.csv_value(r["signal"], 7), core.csv_value(r["absorbance"], 5),
           core.csv_value(zero, 7), core.csv_value(r["temp"], 2)]
    for a in app["analytes"]:
        row.append(core.csv_value(r["values"].get(a["id"]), 4))
        if a.get("enrich") and app.get("enrichment"):
            row.append(core.csv_value(r["enriched"].get(a["id"]), 3))
    for d in app["derived"]:
        row.append(core.csv_value(r["derived"].get(d["id"]), 4))
    if app.get("difference"):
        row += [core.csv_value(reference, 4), core.csv_value(difference, 4)]
    row.append(";".join(r["flags"]) or "OK")
    if app.get("enrichment"):
        e = state["enrich"]
        row += [core.csv_value(e["sample_ml"], 2), core.csv_value(e["extract_ml"], 2),
                core.csv_value(e["recovery_pct"], 1)]
    for d in app["derived"]:
        row.append(core.csv_value(state["factors"][d["id"]], 4))
    row.append(app["led"] if app.get("_board") else 0)
    return row


def result_lines(app, state, r):
    lines = []
    if r["absorbance"] is not None:
        lines.append("A: {:.4f}  raw {}".format(r["absorbance"], r["raw"]))
    else:
        lines.append("{}: {:.5g} {}".format(ui("Sig", "Sig"), r["signal"], measure.sensor_unit(app)))
    spe_active = app.get("enrichment") and measure.spe_active(state)
    for a in app["analytes"]:
        if a.get("display") is False:
            continue
        aid = a["id"]
        name = loc(a.get("label"))
        value = r["values"].get(aid)
        if a.get("enrich") and spe_active and aid in r["enriched"]:
            enriched = r["enriched"][aid]
            unit = app["enrichment"].get("unit", "")
            if value is None:
                lines.append(name + ui(": no cal.", ": nicht kal."))
            elif enriched is None:
                lines.append(name + ui(" SPE: check", " SPE: pruefen"))
            else:
                lines.append("{} SPE: {} {}".format(name, fmt(enriched, a.get("decimals", 2)), unit))
            continue
        if value is None:
            lines.append(name + ui(": no cal.", ": nicht kal."))
        else:
            lines.append("{}: {} {}".format(name, fmt(value, a.get("decimals", 2)), a.get("unit", "")))
    for d in app["derived"]:
        if d.get("display"):
            lines.append("{}: {}".format(loc(d.get("label")), fmt(r["derived"].get(d["id"]), 2)))
    return lines


def show(lines, hint):
    lines = lines[:6]
    screen.show_lines(lines + [""] * (6 - len(lines)) + [hint])


def value_for_difference(app, r):
    aid = primary(app)
    if aid in r["enriched"]:
        return r["enriched"][aid]
    return r["values"].get(aid)


def run(app, state, live):
    menus.ensure_qc_day(state)
    q = state.get("qc")
    if q is not None and q.get("start") != "PASS":
        status = q.get("start") or ui("missing", "fehlt")
        if screen.ask([ui("Day-start QC: ", "Start-QC: ") + status,
                       ui("Run QC before series", "Vorher QC messen"),
                       ui("A: continue anyway", "A: trotzdem weiter"),
                       ui("B: return to menu", "B: zurueck zum Menue")]) != "a":
            return
    if not live and not menus.storage_ok():
        return
    mode = "LIVE" if live else "LOGGING"
    absorbance = app.get("method") == "absorbance"
    diff_mode = bool(app.get("difference"))
    keys = ["a", "b"]
    if not live:
        keys.append("select")
    if absorbance:
        keys.append("left")
    if diff_mode:
        keys.append("right")
    hint = ui("A meas. B end", "A mess. B Ende") + ("  SEL" if not live else "")
    extra = []
    if absorbance:
        extra.append(ui("LEFT: zero (blank)", "LINKS: Nullabgleich"))
    if diff_mode:
        extra.append(ui("RIGHT: last=inlet ref", "RECHTS: letzte=Zulauf"))
    ready = [ui("Ready | ", "Bereit | ") + mode, loc(app.get("short") or app.get("name")),
             "{}x  {} ms".format(state["gain"], state["ms"])] + extra
    screen.show_lines(ready + [""] * (6 - len(ready)) + [hint])
    main_path = select_path = None
    last_row = None
    marked = False
    zero = None
    reference = None
    last_value = None
    number = 0
    start = time.monotonic()
    while True:
        key = screen.wait_for_button(tuple(keys))
        if key == "b":
            end = q.get("end") if q is not None else None
            screen.show_message([ui("Series ended", "Reihe beendet"),
                                 (ui("End QC: ", "End-QC: ") + end) if end
                                 else (ui("Day-end QC is due", "End-QC steht aus") if q is not None else ""),
                                 "", ui("A to continue", "A weiter")])
            return
        if key == "select":
            if last_row is not None and not marked:
                if select_path is None:
                    select_path = core.next_csv_path(app["id"] + "_select", csv_header(app))
                core.append_csv(select_path, last_row)
                marked = True
            continue
        if key == "left":
            screen.show_lines([ui("Zero: insert blank", "Null: Blindwert einlegen"),
                               ui("A: measure  B: cancel", "A: messen  B: Abbruch")])
            if screen.wait_for_button(("a", "b")) == "a":
                reading, error = measure.read_signal(app, state)
                if error is None and reading["signal"] > 0:
                    zero = reading["signal"]
                    show([ui("Zero set", "Nullabgleich gesetzt"), "{:.5g}".format(zero)], hint)
                else:
                    show([ui("Zero failed", "Nullabgleich fehlgeschl."),
                          error.reason if error else "<= 0"], hint)
            continue
        if key == "right":
            if last_value is not None:
                reference = last_value
                show([ui("Inlet reference set", "Zulauf als Referenz"),
                      fmt(reference, 3), ui("Next: outlet samples", "Danach: Ablaufproben")], hint)
            continue
        number += 1
        screen.show_lines([ui("Measuring {:04d} ...", "Messe {:04d} ...").format(number)])
        r = measure.measure_once(app, state, zero)
        if q is not None and q.get("start") != "PASS":
            r["flags"].append("QC_START_MISSING" if not q.get("start") else "QC_START_" + q["start"])
        if absorbance and zero is None:
            r["flags"].append("ZERO_FROM_CALIBRATION")
        difference = None
        if r["ok"]:
            last_value = value_for_difference(app, r)
            if reference is not None and last_value is not None:
                difference = last_value - reference
        row = csv_values(app, state, number, time.monotonic() - start, mode, r, zero, reference, difference)
        if not live:
            if main_path is None:
                main_path = core.next_csv_path(app["id"] + "_log", csv_header(app))
            core.append_csv(main_path, row)
            last_row = row
            marked = False
        title = ui("Measurement {:04d}", "Messung {:04d}").format(number)
        if not r["ok"]:
            show([title, r["error_type"], r["reason"], measure.error_hint(r["reason"]),
                  ui("See serial log", "Serielles Log ansehen")], hint)
        else:
            if "SAT" in r["flags"] or "UVA_SAT" in r["flags"]:
                title = "{:04d} | SAT".format(number)
            lines = [title] + result_lines(app, state, r)
            if difference is not None:
                lines.append(ui("Diff out-in: ", "Diff Ab-Zu: ") + fmt(difference, 2))
            show(lines, hint)
        print("Measurement", number, app["id"], "signal", r["signal"], r["values"], r["enriched"],
              "flags", ";".join(r["flags"]))
