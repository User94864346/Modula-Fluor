# Dual-LED-Board V0.4 (ungebauter Prototyp)

Zwei radiale 5-mm-LEDs, einzeln per I2C geschaltet, 16 mA Konstantstrom. Umriss (25,4 x 20 mm)
und Bohrungen folgen dem LED-Board von IO Rodeo; die STEMMA-QT-Stecker sitzen 0,2 mm weiter innen.
V0.4 = V0.3 mit zwei Loetbruecken als Kennung auf der Rueckseite. Bauteile, LED-Positionen und
Umriss sind unveraendert, der Halter passt weiter.

| Eigenschaft | Wert |
|---|---|
| Versorgung | 3,3-5 V ueber STEMMA QT / Qwiic, intern 5 V |
| I2C | PCA9536, feste Adresse 0x41, nur ein Board je Bus |
| LED1 / LED2 | Ausgang P0 / P1, High = an, nach dem Einschalten aus |
| Strom | I = 0,161 V / R1; R1 = 10 Ohm ergibt 16 mA (LEDs: max. 30 mA) |
| LED-Abstand | 6,4 mm Mitte-Mitte, uebereinander, je 3,2 mm ueber/unter der Boardmitte |
| Kennung | P2 = ID1, P3 = ID2; Bruecke offen = 1 (Pull-up 100 kOhm im PCA9536), zu = 0 |
| Polung | K = Kathode = eckiges Pad = kurzes Bein |

Nie beide LEDs gleichzeitig einschalten: Sie teilen sich eine Stromquelle.
LEDs von Hand einloeten, nachdem die SMD-Teile bestueckt sind. Der Kragen liegt ueber keinem
SMD-Bauteil. Buendig auf die Platine setzen, sonst stoesst die Linse im Halter an.

## Bestueckung und Kennung
Die Loetbruecken nach dem Einloeten der LEDs setzen. "zu" = beide Halbflaechen mit Zinn verbinden.

| Zweck | LED1 | LED2 | ID1 | ID2 |
|---|---|---|---|---|
| pH (Kresolrot, m-Kresolpurpur), TA mit Bromkresolpurpur | 430 nm SL905BCE | 575 nm LTL2P3KGKNN | zu | auf |
| TA mit Bromphenolblau | 430 nm SL905BCE | 590 nm XLM2CYK12W | auf | zu |
| Naehrstoffe (NO2, NO3, Fe / NH4, PO4) | 527 nm C503B-GCN-CY0C0791 | 660 nm OSR7CA5111A | zu | zu |
| nicht gekennzeichnet | | | auf | auf |

Firmware ab MF1.3 / DL1.1 liest die Kennung und lehnt ein falsches Board ab.

## Sensor
Fuer pH und TA den AS7343 verwenden (430 nm: Kanal FZ oder F2; 575 nm: FY; 590 nm: FXL; 527 nm: F4; 660 nm: F7).
Der TSL2591 ist unter 440 nm fast unempfindlich.
Fuer LEDs ab etwa 500 nm sind beide geeignet. Die Firmware enthaelt fuer beide eine Klasse.

## LED-Spektren (aus den bereitgestellten Diagrammen abgelesen, gerundet)
| LED | Maximum | Halbwertsbreite |
|---|---|---|
| 430 nm | 426 nm | 57 nm, Auslaeufer bis ueber 500 nm |
| 527 nm | 524 nm | 26 nm |
| 575 nm | 571 nm | 13 nm |
| 590 nm | 592 nm | 14 nm |
| 660 nm | 660 nm (Datenblatt 650-670 nm) | nicht angegeben |

## Geprueft
- KiCad-DRC: keine offenen Verbindungen, keine Abstandsfehler (alle verbleibenden Hinweise betreffen
  nicht eingebundene Footprint-Bibliotheken)
- Schaltplan und Platine: alle Pinzuordnungen identisch
- Einschalten: R4 und R5 (10 kOhm) halten beide LEDs aus (rechnerisch hoechstens 0,45 V am Gate bei 5 V)
- ngspice mit vereinfachten Modellen: 16,1 mA, auch bei 3,8 V Flussspannung (430-nm-LED)
- Firmware: AS7343 und TSL2591 nur mit simuliertem Sensor getestet

## Vor der Bestellung pruefen
1. Schaltplan von einer elektronikkundigen Person gegenlesen lassen.
2. Lagerbestand der LCSC-Nummern pruefen. U2 = PCA9536DGKR (TI, C2649389), gleichwertig: PCA9536DP (NXP, C14674).
   R1 = 10 Ohm, 1 %, 0603 (C22859). Die uebrigen Nummern stammen aus der Stueckliste von IO Rodeo.
   D1 und D2 (LEDs) stehen nicht in der Stueckliste, weil sie von Hand eingeloetet werden.
3. Drehlage der Bauteile in der Vorschau des Bestueckers kontrollieren.
4. Passender Halter: Kuevettenhalter_50mm_Dual_LED.step (LED-Bohrungen uebereinander).
   Schmale Filter vor beiden LEDs pruefen; ein gemeinsamer Bandpass blockiert eine der LEDs.
5. Zuerst 5 Stueck fertigen, 5 V und LED-Strom messen.

## Lizenz und Herkunft
Abgeleitet von https://github.com/iorodeo/i_control_led (IO Rodeo, CC BY 4.0).
Aenderungen: zweite LED, I2C-Schalter, gemeinsame Stromsenke, neues Layout.
Bei Weitergabe IO Rodeo nennen.
