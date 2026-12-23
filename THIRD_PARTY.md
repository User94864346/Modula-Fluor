# Fremdanteile und Lizenzen

Die [MIT-Lizenz](LICENSE) dieses Repositorys gilt für die eigenen Inhalte. Die folgenden Teile stammen aus anderen Projekten und behalten ihre Originallizenz.

| Pfad | Herkunft | Lizenz |
|---|---|---|
| `hardware/pcb/LED_board_iorodeo/` | IO Rodeo, [i_control_led](https://github.com/iorodeo/i_control_led), Variante `fixed/5V_regulator/radial_16mA`, Revision `ver_0p1_rev_3` | CC BY 4.0, siehe `hardware/pcb/LED_board_iorodeo/license/CC-BY-4.0.txt` |
| `hardware/pcb/LED_board_275nm_iorodeo/` | IO Rodeo, [i_control_led](https://github.com/iorodeo/i_control_led), `fixed/10V_regulator/275nm_SU_CULBN2_24mA`, Revision `ver_0p1_rev_2` | CC BY 4.0, siehe `license/CC-BY-4.0.txt` im Ordner |
| `hardware/pcb/LED_board_255nm_iorodeo/` | IO Rodeo, [i_control_led](https://github.com/iorodeo/i_control_led), `fixed/10V_regulator/255nm_IN_C35PPCTGU0_16mA`, Revision `ver_0p1_rev_1` | CC BY 4.0, siehe `license/CC-BY-4.0.txt` im Ordner |
| `hardware/mechanical/absorbanz-halter/`, `hardware/mechanical/halter-90grad/` | IO Rodeo, Open Colorimeter, Küvettenhalter „ThroughHoleLedPocket“; 50-mm- und 90°-Varianten davon abgeleitet (Änderungen in den READMEs beschrieben) | CC BY 4.0 (© IO Rodeo) |
| `hardware/mechanical/dsdna-modul/` | M. Birkicht, [DIY-QuantiFluorONE-dsDNA-Fluorometer](https://github.com/matthiasbirkich/diy-quantifluorone-dsdna-fluorometer) v1.0.3, doi:10.5281/zenodo.21909959; Mechanik mit F. Bock (3D-Haven) | MIT (© 2026 Matthias Birkicht) |
| `firmware/CIRCUITPY/as7331.py` | IO Rodeo, [iorodeo-as7331](https://github.com/iorodeo/iorodeo-as7331), für das PAK-Modul angepasst (Überlaufprüfung, UVA-Fokus) | MIT (© 2022 IO Rodeo, Anpassungen © 2026 Vitalii Serbin) |
| `firmware/CIRCUITPY/adafruit_tsl2591.py`, `firmware/CIRCUITPY/lib/adafruit_*` | Adafruit Industries, [CircuitPython-Bibliotheken](https://github.com/adafruit/Adafruit_CircuitPython_Bundle) | MIT (SPDX-Kopfzeilen in den Dateien) |
| `firmware/CIRCUITPY/lib/neopixel.mpy` | Adafruit Industries | MIT |
| Grundkonzept, Gehäuse und Firmware-Idee des Open Colorimeters | IO Rodeo, [open_colorimeter](https://github.com/iorodeo/open_colorimeter) | Hardware und Doku CC BY 4.0, Software MIT (laut LICENSE-Dateien im Repository) |

Der Adafruit PyBadge (Produkt 4200) wird fertig gekauft. Seine Platinendateien stehen unter CC BY-SA 3.0 im [Adafruit-Repository](https://github.com/adafruit/Adafruit-PyBadge-PCB). Sie sind hier nicht enthalten.

Datenblätter von ams OSRAM, Adafruit und anderen Herstellern sind nur verlinkt (`docs/datasheets/README.md`), weil die Hersteller ihre Weitergabe meist nicht erlauben.

**Hinweis zum Gehäuse:** Die Dateien `colorimeter_enclosure_v1r4.step` und `pybadge_cover_v1r4.step` im dsDNA-Modul tragen die Namen der Gehäuseteile des Open Colorimeters. Sollten sie von IO Rodeo abgeleitet sein, gilt für sie zusätzlich CC BY 4.0 mit Namensnennung von IO Rodeo.
