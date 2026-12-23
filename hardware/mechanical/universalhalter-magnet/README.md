# Universalhalter 10 mm mit Magnetträgern (ModulaFluor)

Küvettenhalter für 10 × 10 mm Küvetten. Alle Platinen stehen senkrecht (Hochformat), möglichst nah an der Küvette. Jede der vier Seiten nimmt jeden Träger auf: LED-Platine (SMD), Sensorplatine, 5-mm-LED-Platine (radial) oder Blindplatte (Lichtfalle). Die Träger halten mit Neodym-Magneten (Magnet gegen Magnet) und werden unten mit einer Zunge im Schlitz geführt.

Der Flansch (Fußplatte mit Befestigungslöchern) stammt aus dem IO-Rodeo-Küvettenhalter (CC BY 4.0, © IO Rodeo). Darum steht auch diese Ableitung unter CC BY 4.0.

## Dateien

| Datei | Inhalt |
|---|---|
| `step/Universalhalter_10mm_Magnet_Halter.step` | Halterblock mit Flansch |
| `step/Traeger_LED_Platine.step` | Träger für IO-Rodeo-LED-Platinen 25,4 × 20 mm (Lochbild 20,32 × 14,92 mm) |
| `step/Traeger_Sensor_Platine.step` | Träger für Sensorplatinen 1,0 × 0,7″ (AS7331 von IO Rodeo, AS7343, TSL2591; Lochbild 20,32 × 12,7 mm) |
| `step/Traeger_LED_radial_5mm.step` | Träger für die 5-mm-LED-Platine; die Platine sitzt 6 mm weiter außen, damit die LED-Kuppel Platz hat |
| `step/Blindplatte_Lichtfalle.step` | Deckel für eine freie Seite |
| `step/Baugruppe_Fluoreszenz_Ansicht.step` | Ansicht: LEDs auf ±x, Sensor auf +y, Blindplatte auf −y |
| `stl/` | Dieselben Teile als STL für den Slicer |
| `skripte/build_mag.py` | Parametrisches Skript (OpenCascade/OCP), alle Maße oben im Skript |

Die Träger liegen in der Druckposition: Platinenseite auf dem Druckbett.

## Küvette

Für Standardküvetten (Photometrie, Fluorometrie, Nephelometrie) 10 × 10 mm: innen 10 mm, außen 12,5 × 12,5 mm, Höhe 45 mm. Die Tasche ist 12,6 × 12,6 mm groß (wie im IO-Rodeo-Original), also 0,05 mm Spiel je Seite. Ist sie nach dem Druck zu eng, `POCKET` im Skript um 0,1 mm vergrößern.

- Küvettenboden auf 5 mm, Lichtachse auf 20 mm: Die Lichtachse liegt 15 mm über dem Küvettenboden.
- Füllhöhe mindestens etwa 18 mm (Lichtfenster bis 17,7 mm), das entspricht rund 1,8 mL. Empfohlen sind 2–3 mL.
- Die Küvette ragt 6,5 mm über den Halter hinaus und lässt sich daran greifen.

## Verkabelung

Im Universalhalter ist nur der **obere** Stecker jeder Platine nutzbar. Unten fehlt der Platz für Stecker und Kabelbogen. Darum wird sternförmig verkabelt statt als Kette:

PyBadge → I²C-Multiplexer PCA9546 (Adafruit 5664, 4 Kanäle) → je ein Kabel zum oberen Stecker jeder Platine.

Jede Platine hängt an einem eigenen Kanal. Darum dürfen zwei Platinen dieselbe I²C-Adresse haben, zum Beispiel zwei gleiche LED-Platinen. Der Multiplexer selbst liegt auf Adresse 0x70. Die Firmware muss vor jedem Zugriff den Kanal wählen; in CircuitPython geht das mit der Bibliothek `adafruit_tca9548a` (Klasse `PCA9546A`).

## Abstände und Filter

Alle vier Seiten sind gleich: Die Platinen-Vorderseite liegt **10,4 mm** von der Küvettenmitte entfernt. Bei der radialen 5-mm-LED sitzt die Platine 6 mm weiter außen, die LED-Kuppel ragt nach innen.

Jede Seite hat eine **Filtertasche für 10 × 10 mm Filter** (neemoo), wie beim dsDNA-Modul. Ein Filter lässt sich also vor die LED und vor den Sensor setzen.

- Tasche: 10,3 × 10,3 mm, Tiefe = Filterdicke + 0,1 mm. Sie sitzt direkt hinter dem Hohlraum vor der Platine, 1,0 mm Restwand zur Küvette, Lichtfenster Ø 5,4 mm.
- Den Filter bei abgenommenem Träger von außen einlegen. Der Träger hält ihn dann; er kann höchstens 2 mm kippen (Bauteilfreiheit vor der Platine). Wer ihn ganz fest haben will, nimmt einen Krümel Patafix an der Ecke.
- Voreinstellung: Filterdicke 1,0 mm. Ist der Filter dicker, `FILTER_THK=<Dicke> python build_mag.py` ausführen. Bis 1,2 mm bleibt der Abstand bei 10,4 mm, darüber rückt die Platine automatisch nach außen (bei 2,0 mm auf 11,2 mm).

**Ecken:** Weil alle Seiten gleich nah sind, berühren sich die Hohlräume vor benachbarten Platinen an den Ecken. Licht kann dort um die Filter herum von einer Seite zur Nachbarseite gelangen. Nach außen ist die Baugruppe dicht. Für UV-C-Anregung (255/275 nm) mit Messung im UVA-Kanal des AS7331 ist das meist unkritisch. Mit `VERSETZT=1 python build_mag.py` entsteht die frühere Variante: ±y-Seiten 2,7 mm weiter außen, dafür lichtdicht zwischen den Nachbarseiten.

## Druck

- PETG oder PLA, schwarz, nicht transparent. Schicht 0,2 mm, 4 Wände, 30 % Füllung, ohne Stützen.
- Den Halter mit dem Flansch auf dem Bett drucken. Die Träger mit der Platinenseite nach unten drucken.

## Teile pro Halter

| Teil | Anzahl |
|---|---|
| I²C-Multiplexer PCA9546, 4 Kanäle (Adafruit 5664) | 1 |
| STEMMA-QT/Qwiic-Kabel 10 cm | 1 je Platine + 1 zum PyBadge |
| Neodym-Scheibenmagnet 6 × 3 mm (N35 oder stärker) | 2 je Seite im Halter = 8, dazu 2 je Träger |
| Ruthex-Einschmelzmuttern M2,5 × 5,7 (RX-M2,5X5,7) | 4 je Platinenträger (Loch Ø 4,0 mm, 6,5 mm tief) |
| Linsenkopfschraube ISO 7380 M2,5 × 6 | 4 je Platine |
| 2K-Epoxidkleber (z. B. 5-Minuten-Epoxid) | für die Magnete |

Die Unterlegscheiben M4 12 × 1 mm werden nicht gebraucht.

## Montage

1. Einschmelzmuttern mit dem Lötkolben (etwa 220 °C bei PLA, 240 °C bei PETG) senkrecht und bündig in die Träger setzen.
2. **Polungsregel (wichtig, damit jeder Träger auf jede Seite passt):**
   - Im Halter zeigen alle Magnete mit dem **Nordpol nach außen**.
   - In den Trägern zeigen alle Magnete mit dem **Südpol zur Küvette** (Klebeseite außen).
   - Vor dem Kleben jeden Magneten an einem schon gesetzten prüfen. Am besten einen Magneten mit Filzstift markieren und als Prüfmagnet verwenden.
3. Die Magnete in die Taschen kleben. Im Halter werden sie von oben eingeschoben. Sie liegen 0,2 mm vertieft, damit beim Abziehen keine Kraft auf die Klebung wirkt. 24 h aushärten lassen.
4. Die Platine mit vier Schrauben von vorn auf den Träger schrauben. Das Kabel in den oberen Stecker stecken und durch den Schlitz im Träger nach außen zum Multiplexer führen.
5. Den Träger mit der Zunge unten in den Schlitz setzen und oben gegen den Halter klappen. Die Magnete ziehen ihn in die Endlage.

Kerben auf der Rückseite der Träger: 1 = LED, 2 = Sensor, 3 = radiale LED.

## Abnehmen

Den Träger oben an der Griffkante (2 mm über dem Halter) nach außen kippen. Über die Zunge als Drehpunkt löst sich der Magnet mit wenig Kraft. Danach den Träger nach oben aus dem Schlitz ziehen. Nicht gerade nach außen reißen.

Für die Küvette gibt es an den Ecken der Tasche Aussparungen für eine Pinzette.

## Geprüft (im Skript)

- Kein Träger überschneidet sich mit dem Halter oder mit einem Träger auf der Nachbarseite, auf keiner der vier Seiten (0,000 mm³).
- In der Grundvariante sind die Platinenhohlräume an den Ecken offen (siehe oben). Mit `VERSETZT=1` sind sie getrennt.
- Nicht geprüft: Passung nach dem Druck. Vor dem Kleben der Magnete einen Träger probehalber einsetzen. Wenn er klemmt, `CLR` oder die Schlitzbreite im Skript anpassen.
