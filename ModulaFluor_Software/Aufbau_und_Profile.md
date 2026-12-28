# ModulaFluor-Firmware (MF1.3)

Eine Firmware für alle Methoden: Photometrie, Fluorometrie und Turbidimetrie
mit AS7331 (UV), AS7343 und TSL2591 (VIS/NIR) am Adafruit PyBadge.
Jeder Parameter ist eine kleine JSON-Datei in `/apps`. Neue Parameter
brauchen keinen neuen Code.

## Aufbau

Auf dem Gerät liegen `mf/` und die Treiber als `.mpy`. Die Tabelle nennt die Quelltextdateien aus `quelltext/`.

| Pfad | Inhalt |
|---|---|
| `code.py` | startet `mf.main` |
| `mf/core.py` | Einstellungen, Sprache, Speicher, CSV |
| `mf/screen.py` | Anzeige, Tasten, Menüs, Zahleneingabe, Hilfe-Blättern |
| `mf/sensors.py` | gemeinsame Schnittstelle für AS7331, TSL2591, AS7343, optional PCA9546-Mux |
| `mf/calib.py` | Kalibriermathematik (lineare Regression, Absorbanz) |
| `mf/measure.py` | Messkern ohne Anzeige: `measure_once(app, state)` |
| `mf/profile.py` | Profile laden, Zustand je App, Hilfeseiten |
| `mf/menus.py` | Kalibrierung, QC, SPE, Faktoren, Uhr, Sensorprüfung |
| `mf/session.py` | Messreihe Live/Logging |
| `mf/main.py` | Start, OF7-Übernahme, Hauptmenü |
| `apps/*.json` | Applikationsprofile |
| `cal/*.json` | Kalibrierung und Einstellungen je Applikation (wird angelegt) |

Treiber werden erst geladen, wenn eine Applikation sie braucht.

## Profil-Format

```json
{
 "id": "nitrat",                 // = Dateiname ohne .json
 "order": 20, "group": "VIS",    // Reihenfolge und Kürzel in der Liste
 "name": {"de": "...", "en": "..."}, "short": "NO3",
 "status": {"de": "Entwurf – Werte prüfen", "en": "..."},
 "method": "absorbance",         // absorbance | fluorescence | nephelometry
 "sensor": {"type": "AS7343", "channel": "F5", "mux": null,
            "gain": 64, "integration_ms": 100},
 "analytes": [{"id": "nitrat", "label": "NO3", "unit": "mg/L", "decimals": 3,
               "cal": {"blanks": ["Reagenz"], "default_std": 10.0}}],
 "setup": {"holder": "...", "cuvette": "...", "led": "...",
           "ex_filter": "...", "em_filter": "...", "range": "...",
           "reagents": "...", "standards": "...", "options": "...",
           "steps": {"de": ["...", "..."], "en": ["..."]},
           "manual": "Handbuch, Kapitel ..."}
}
```

Die Kommentare mit `//` dienen nur der Erklärung und gehören nicht in die Datei.

Optionale Felder:

- `"sensor_options": [{...TSL2591...}, {...AS7343...}]` statt `"sensor"`: Der erste Eintrag ist der Standard, die anderen sind im Hauptmenü unter „Sensor“ wählbar. Gain, Integration und Kalibrierung werden je Sensor getrennt gespeichert.

- `"led": 1 | 2`: LED des Dual-LED-Boards (0x41) für diese Applikation. Ist das Board angeschlossen, schaltet die Firmware die LED nur während der Messung ein. Gain, Integration und Kalibrierung werden für Einzel-LED-Board und Dual-LED-Board getrennt gespeichert. Ohne Board misst die Applikation mit dem Einzel-LED-Board.
- `"led_board": 0 | 1 | 2`: erwartete Kennung des Dual-LED-Boards: 0 = 527/660 nm (Standard), 1 = 430/590 nm, 2 = 430/575 nm. Bei anderer Kennung bricht die Messung mit `LED_WRONG` ab. Ein Board ohne Lötbrücken wird akzeptiert, das Ergebnis erhält das Kennzeichen `LED_UNMARKED`.
- `"divider": null | "auto" | 0-7` im Sensor-Eintrag (nur AS7331): teilt die 16-bit-Ausgabe durch 2^(1+DIV). `"auto"` wählt den Faktor Integrationszeit/64 ms (empfohlen ab mehr als 64 ms).
- `"qc": {"analyte": "trp", "target": 100, "tolerance_pct": 10}` für die tägliche Start-/End-QC
- `"enrichment": {"label": "SPE", "unit": "ng/L", "scale": 1000}` zusammen mit `"enrich": true` am Parameter
- `"difference": true` für die Differenzmessung Zulauf/Ablauf
- `"derived": [...]` für Umrechnungsfaktoren
- `"role": "qc"` für einen reinen Kontrollparameter
- `"display": false`, um einen Parameter nur in die CSV zu schreiben

Texte dürfen Umlaute, µ und ° enthalten. Auf dem Display werden sie
automatisch umgeschrieben (ä → ae, µ → u).

Mögliche Werte je Sensor:

| Sensor | Kanäle | Gain | Integration (ms) |
|---|---|---|---|
| AS7331 | UVA, UVB, UVC | 1 bis 2048 (Zweierpotenzen) | 1 bis 16384 (Zweierpotenzen) |
| TSL2591 | FULL, IR, VIS | 1, 25, 428, 9876 | 100 bis 600 |
| AS7343 | F1 bis F8, FZ, FY, FXL, NIR, VIS | 0,5 bis 2048 | 10, 20, 50, 100, 200, 400, 800 |

Die Signale von TSL2591 und AS7343 werden auf 1x und 100 ms normiert. Der
AS7331 liefert wie bisher die Bestrahlungsstärke in µW/cm².

## Neue Applikation anlegen

1. Ein ähnliches Profil kopieren und `id` sowie Dateinamen ändern.
2. Auf dem PC prüfen: `python tools/check_apps.py CIRCUITPY/apps`
3. Den Handbuch-Anhang neu erzeugen:
   `python tools/make_manual.py CIRCUITPY/apps de > Applikationen.md`

## Bluetooth (später)

Alle Messungen laufen über `mf.measure.measure_once()`, ohne Anzeigecode.
Eine spätere Bluetooth- oder USB-Schnittstelle kann deshalb Applikation
wählen, messen und kalibrieren, ohne dass Menüs oder Profile geändert
werden müssen.
