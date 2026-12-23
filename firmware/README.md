# Firmware MF1.1

MF1.1 ist eine Firmware für alle Messprinzipien (Photometrie, Fluorometrie, Nephelometrie) auf dem **Adafruit PyBadge mit CircuitPython 9.2.9**. Jede Messgröße ist ein JSON-Profil in `CIRCUITPY/apps/`, neue Parameter brauchen keinen neuen Code.

| Pfad | Inhalt |
|---|---|
| `CIRCUITPY/` | Inhalt für das Laufwerk CIRCUITPY (`code.py`, `mf/`, `apps/`, `lib/`, Treiber) |
| `CIRCUITPY/README.md` | Aufbau der Firmware und Profilformat |
| `BITTE_ZUERST_LESEN.txt` | Installation, Bedienung und Dateien auf dem Gerät |
| `Applikationen_DE.md` | Übersicht aller Applikationen, erzeugt mit `tools/make_manual.py` |
| `tools/check_apps.py` | prüft die Profile auf dem PC |

**AS7331-Treiber:** `CIRCUITPY/as7331.py` ist eine angepasste Fassung von [iorodeo-as7331](https://github.com/iorodeo/iorodeo-as7331) (MIT, IO Rodeo). Sie prüft Überläufe strenger und ist auf den UVA-Kanal ausgerichtet. Seit Kurzem gibt es auch die Bibliothek [Adafruit_CircuitPython_AS7331](https://github.com/adafruit/Adafruit_CircuitPython_AS7331) (MIT). MF1.1 nutzt sie derzeit nicht, ein Wechsel müsste gegen die PAK-Kalibrierung geprüft werden.

**Stand 18.12.2026:** Die Applikation PAK_Naph ist validiert. Die übrigen Profile tragen den Status „Entwurf – Werte prüfen“.

## Änderungen MF1.1 (22.12.2026)

Für den Universal-Küvettenhalter mit Magnetträgern. Dort ist nur der obere Stecker jeder Platine nutzbar, darum hängen die Platinen sternförmig am I²C-Multiplexer PCA9546 (Adafruit 5664) statt in einer Kette.

- `mf/sensors.py`: `mux_present()` erkennt den Multiplexer (0x70), `locate()` sucht den Sensor erst am Hauptbus, dann an den Ports 0–3, `route()` wählt vor jedem Zugriff den Port. Ohne Multiplexer-Eintrag im Profil (`"mux": null` oder `"auto"`) läuft die Suche automatisch; eine feste Portnummer hat Vorrang. Bei `select_mux(None)` werden alle Ports geschlossen.
- `mf/measure.py`: Nach `SENSOR_IO`, `TIMEOUT` oder `MUX_IO` wird die Portzuordnung verworfen und beim nächsten Messen neu gesucht (Träger umgesteckt).
- `mf/menus.py`: „Sensoren pruefen“ zeigt Multiplexer und Portbelegung.
- `mf/profile.py`: Hilfeseite zeigt „Mux auto“ oder die feste Portnummer.
- Profile (`apps/*.json`) und Kalibrierdateien sind unverändert.

Getestet mit einem simulierten I²C-Bus auf dem PC (Multiplexer mit Sensor an Port 3, ohne Multiplexer, umgesteckt auf Port 0, feste Portangabe). Noch nicht am PyBadge getestet.

```bash
python tools/check_apps.py CIRCUITPY/apps
python tools/make_manual.py CIRCUITPY/apps de > Applikationen_DE.md
```
