# Küvettenhalter 10 mm mit 90°-Port

![Vorschau](vorschau.png)

Für Fluoreszenz und Nephelometrie im 10-mm-Format. Basis ist der IO-Rodeo-Halter mit LED (0°) und Sensor (180°). Bei 90° kommt ein Portadapter hinzu, der eine IO-Rodeo-Platine aufnimmt, entweder einen Sensor oder eine zweite LED.

| Datei | Drucken | Inhalt |
|---|---|---|
| `step/…_Halter.step` | ja | IO-Rodeo-Halter plus Lichtkanal Ø4 mm zur +x-Seite (z = 20 mm) und 2 Kernlöcher Ø2,5 mm für M3 |
| `step/…_Portadapter.step` | ja | Port-Wand des Originals, um 90° gedreht; Lochblende auf Ø4 mm geweitet; 2 Senkbohrungen für M3 × 12 |
| `step/…_Baugruppe.step` | nein | Beide Teile zusammen, nur zur Ansicht |

**Montage:**
1. Muttern für die Platinen bei 0° und 180° einsetzen.
2. Halter festschrauben.
3. Adapter mit 2 × M3 × 12 (selbstschneidend) anschrauben.
4. Platine am Adapter befestigen.

Der Adapter überdeckt die Flanschlöcher der +x-Seite. Darum besteht der Halter aus zwei Teilen.

**Abstand:** Die 90°-Platine sitzt etwa 9,7 mm weiter von der Küvette entfernt als bei 0° und 180°. Das Signal ist dadurch kleiner, dafür trifft weniger Streulicht den Sensor.

Erzeugt mit `../skripte/build90.py`. Lizenz: CC BY 4.0 (`LICENSE_CC-BY-4.0.txt`), Original © IO Rodeo.
