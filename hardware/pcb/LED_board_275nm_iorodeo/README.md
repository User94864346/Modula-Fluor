# UV-LED-Platine 275 nm (IControl HV LED V0.1 R2)

![275-nm-Platine, bestückt](../../../photos/led_board_275nm_bestueckt.jpg)

Diese Platine treibt die 275-nm-LEDs des PAK-Moduls. Im Modul sind zwei Stück verbaut, die sich gegenüberliegen.

| Angabe | Wert |
|---|---|
| Bezeichnung (Bestückungsdruck) | IControl HV LED V0.1 R2 |
| LED | 275 nm, Gehäuse 1414 (LCSC C5762581) |
| Konstantstrom | 24 mA |
| Eingangsspannung | 3,3–5,0 V; ein Aufwärtswandler (AP3012) erzeugt die höhere LED-Spannung |
| Anschlüsse | J1, J2: JST SH 4-polig (Qwiic/STEMMA-QT-kompatibel) |
| Fertigung | JLCPCB, Platine und Bestückung nach den Daten in `production/ver_0p1_rev_2/` |

## Dateien

| Pfad | Inhalt |
|---|---|
| `kicad/` | KiCad-Projekt, Schaltplan, Layout und eigene Footprint-Bibliotheken |
| `production/ver_0p1_rev_2/gerber/` | Gerber- und Bohrdaten (einzeln und als zip) |
| `production/ver_0p1_rev_2/BOM_JLCPCB_*.xlsx` / `.csv` | Stückliste für die JLCPCB-Bestückung |
| `production/ver_0p1_rev_2/CPL_JLCPCB_*.xlsx` | Bestückungsdatei (Bauteilpositionen) |

Hinweis von IO Rodeo (`kicad/notes.txt`): Die Footprints für J1 und J2 (C145956) passten nicht ganz und wurden von JLCPCB korrigiert.

> **UV-C:** 275 nm schädigt Augen und Haut. Platine nur im geschlossenen Halter betreiben.

## Quelle und Lizenz

IO Rodeo, [i_control_led](https://github.com/iorodeo/i_control_led), Ordner `fixed/10V_regulator/275nm_SU_CULBN2_24mA`. Lizenz: Creative Commons Attribution 4.0 International (`license/CC-BY-4.0.txt`). Übernommen sind nur die Dateien für Fertigung und Bearbeitung, ohne SPICE-Simulationen und 3D-Modelle.
