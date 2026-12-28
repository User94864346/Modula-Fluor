"""Build the handbook appendix "Applikationen" from the profiles (Markdown).

The PyBadge help pages and this appendix come from the same JSON files, so
they can never disagree.  Usage:
    python make_manual.py <path-to-CIRCUITPY/apps> [de|en] > Applikationen.md
"""
import json
import os
import sys

LANG = sys.argv[2] if len(sys.argv) > 2 else "de"
METHODS = {"absorbance": ("Photometry", "Photometrie"), "fluorescence": ("Fluorometry", "Fluorometrie"),
           "nephelometry": ("Turbidimetry", "Turbidimetrie")}
FIELDS = (("holder", "Cuvette holder", "Küvettenhalter"), ("cuvette", "Cuvette", "Küvette"),
          ("led", "LED(s)", "LED(s)"), ("ex_filter", "Excitation filter", "Ex-Filter"),
          ("em_filter", "Emission filter", "Em-Filter"), ("range", "Range", "Messbereich"),
          ("reagents", "Reagents", "Reagenzien"), ("standards", "Standards", "Standards"),
          ("options", "Options", "Optionen"), ("manual", "Further reading", "Weitere Unterlagen"))


def t(value):
    if isinstance(value, dict):
        return value.get(LANG) or value.get("de") or value.get("en") or ""
    return value or ""


def de(en, de_text):
    return de_text if LANG == "de" else en


def main(folder):
    apps = []
    for name in os.listdir(folder):
        if name.endswith(".json"):
            with open(os.path.join(folder, name), encoding="utf-8") as handle:
                apps.append(json.load(handle))
    apps.sort(key=lambda a: (a.get("order", 99), a.get("group", "")))
    print("# " + de("Applications", "Applikationen") + "\n")
    print("| App | " + de("Method", "Methode") + " | Sensor | " + de("Parameter", "Parameter") + " | Status |")
    print("|---|---|---|---|---|")
    for app in apps:
        app["sensor"] = (app.get("sensor_options") or [app.get("sensor")])[0]
        s = app["sensor"]
        params = ", ".join("{} [{}]".format(t(a.get("label")), a.get("unit", "")) for a in app["analytes"])
        print("| {} | {} | {} {} | {} | {} |".format(t(app.get("short") or app.get("name")),
              de(*METHODS[app["method"]]), s["type"], s["channel"], params, t(app.get("status"))))
    for app in apps:
        s = app["sensor"]
        setup = app.get("setup", {})
        print("\n## {}\n".format(t(app["name"])))
        print("- **{}:** {}".format(de("Method", "Methode"), de(*METHODS[app["method"]])))
        print("- **Sensor:** {} {}, {} {}x, {} ms{}".format(
            s["type"], s["channel"], de("gain", "Verstärkung"), s.get("gain"), s.get("integration_ms"),
            ", Mux-Port {}".format(s["mux"]) if s.get("mux") is not None else ""))
        for o in (app.get("sensor_options") or [])[1:]:
            print("- **{}:** {} {}, {} {}x, {} ms".format(de("Alternative sensor", "Alternativer Sensor"),
                  o["type"], o["channel"], de("gain", "Verstärkung"), o.get("gain"), o.get("integration_ms")))
        for a in app["analytes"]:
            cal = a.get("cal", {})
            print("- **{} {}:** {} [{}], {}: {}".format(
                "Parameter", t(a.get("label")), de("unit", "Einheit"), a.get("unit", ""),
                de("blanks", "Blindwerte"), ", ".join(cal.get("blanks", ["H2O"]))))
        for key, en, de_text in FIELDS:
            if t(setup.get(key)):
                print("- **{}:** {}".format(de(en, de_text), t(setup[key])))
        steps = setup.get("steps")
        if steps:
            steps = steps.get(LANG) or steps.get("de") if isinstance(steps, dict) else steps
            print("\n**{}**\n".format(de("Procedure", "Durchführung")))
            for number, step in enumerate(steps, 1):
                print("{}. {}".format(number, step))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "apps")
