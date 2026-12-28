# Applikationen

| App | Methode | Sensor | Parameter | Status |
|---|---|---|---|---|
| PAK_Naph | Fluorometrie | AS7331 UVA | PAK_Naph [µg/L], L-Trp [µg/L] | validiert (OF7) |
| PAK_Phe | Fluorometrie | AS7331 UVA | PAK_Phe [µg/L] | Entwurf – Werte prüfen |
| dsDNA | Fluorometrie | TSL2591 FULL | dsDNA [ng/µL] | Entwurf – Werte prüfen |
| Chl a | Fluorometrie | TSL2591 FULL | Chl a [µg/L] | Entwurf – Werte prüfen |
| Trübung | Turbidimetrie | TSL2591 IR | Trübung [FNU] | Entwurf – Werte prüfen |
| NO3+NO2 | Photometrie | TSL2591 FULL | NO3+NO2 [mg/L] | Entwurf – Werte prüfen |
| NO2 | Photometrie | TSL2591 FULL | NO2 [mg/L] | Entwurf – Werte prüfen |
| PO4 | Photometrie | TSL2591 FULL | PO4 [mg/L] | Entwurf – Werte prüfen |
| NH4 | Photometrie | TSL2591 FULL | NH4 [mg/L] | Entwurf – Werte prüfen |
| Fe | Photometrie | TSL2591 FULL | Fe [mg/L] | Entwurf – Werte prüfen |

## PAK_Naph (Naphthalin-kalibriert)

- **Methode:** Fluorometrie
- **Sensor:** AS7331 UVA, Verstärkung 2048x, 64 ms
- **Parameter PAK_Naph:** Einheit [µg/L], Blindwerte: EtOH, H2O
- **Parameter L-Trp:** Einheit [µg/L], Blindwerte: H2O
- **Küvettenhalter:** Fluoreszenz-Halter (90°)
- **Küvette:** Quarz- bzw. UV-Küvette
- **LED(s):** UV-LED 275 nm (manueller Schalter)
- **Ex-Filter:** nach eigenem Aufbau eintragen
- **Em-Filter:** AS7331 UVA-Kanal (UVA-Band)
- **Messbereich:** nach eigener Validierung eintragen
- **Reagenzien:** Ethanol (Blindwert/Extrakt), Reinstwasser
- **Standards:** Naphthalin in EtOH oder H2O; L-Trp 100 µg/L als QC
- **Optionen:** SPE (C18), Differenz Zulauf/Ablauf, Trp-Faktor nur CSV
- **Weitere Unterlagen:** Kurzanleitung PAK-FluoroQuant OF7

**Durchführung**

1. Fluoreszenz-Halter und UV-LED-Modul einsetzen, LED einschalten.
2. UTC-Uhr stellen, falls Zeitstempel noetig.
3. Start-QC mit waessriger Trp-Kontrolle (100 µg/L) messen.
4. Kalibrierung PAK_Naph: Blindwert in der Matrix der Probe (EtOH oder H2O), dann Naphthalin-Standard(s).
5. Ohne SPE beide Volumen auf 0 setzen (Ergebnis µg/L). Mit SPE Proben-, Extraktvolumen und Wiederfindung eintragen (Ergebnis ng/L).
6. Messreihe: Zulaufprobe messen, RECHTS setzt sie als Referenz; danach Ablaufproben messen (Differenz Ab-Zu).
7. Am Tagesende End-QC messen.

## PAK_Phe (Phenanthren, IMO)

- **Methode:** Fluorometrie
- **Sensor:** AS7331 UVA, Verstärkung 2048x, 64 ms
- **Parameter PAK_Phe:** Einheit [µg/L], Blindwerte: EtOH, H2O
- **Küvettenhalter:** Fluoreszenz-Halter (90°)
- **Küvette:** Quarz- bzw. UV-Küvette
- **LED(s):** UV-LED 255 nm
- **Ex-Filter:** nach eigenem Aufbau eintragen
- **Em-Filter:** AS7331 UVA-Kanal
- **Messbereich:** IMO-Grenzwert 50 µg/L PAHphe über Zulauf (bei 45 t/MWh)
- **Reagenzien:** Ethanol, Reinstwasser
- **Standards:** Phenanthren (Feststoff mit CoA) in EtOH
- **Optionen:** SPE, Differenz Zulauf/Ablauf; QC-Standard noch festlegen
- **Weitere Unterlagen:** IMO MEPC.340(77); Handbuch, Kapitel PAK

**Durchführung**

1. Fluoreszenz-Halter und 255-nm-LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Blindwert in der Probenmatrix, dann Phenanthren-Standards.
3. Messreihe: Zulauf messen, RECHTS = Referenz, danach Ablauf (Differenz).

## dsDNA (Fluoreszenzfarbstoff)

- **Methode:** Fluorometrie
- **Sensor:** TSL2591 FULL, Verstärkung 428x, 200 ms
- **Alternativer Sensor:** AS7343 F4, Verstärkung 256x, 100 ms
- **Parameter dsDNA:** Einheit [ng/µL], Blindwerte: Puffer
- **Küvettenhalter:** Fluoreszenz-Halter (90°)
- **Küvette:** Fluoreszenzküvette oder PCR-Tube-Adapter
- **LED(s):** blaue LED ~470 nm
- **Ex-Filter:** Bandpass blau (nach Aufbau)
- **Em-Filter:** Langpass ~510 nm (vor dem TSL2591)
- **Messbereich:** laut Farbstoff-Kit
- **Reagenzien:** dsDNA-Farbstoff-Kit (z. B. QuantiFluor-Typ), TE-Puffer
- **Standards:** Lambda-DNA-Verdünnungen
- **Optionen:** Mehrpunktkalibrierung
- **Weitere Unterlagen:** github.com/matthiasbirkich/diy-quantifluorone-dsdna-fluorometer

**Durchführung**

1. Fluoreszenz-Halter und blaues LED-Modul einsetzen.
2. Blindwert: Farbstoff in Puffer ohne DNA.
3. Lambda-DNA-Standards mit Farbstoff messen.
4. Proben mit Farbstoff ansetzen, Inkubationszeit laut Kit, messen.

## Chlorophyll a (Fluoreszenz)

- **Methode:** Fluorometrie
- **Sensor:** TSL2591 FULL, Verstärkung 428x, 200 ms
- **Alternativer Sensor:** AS7343 F7, Verstärkung 256x, 100 ms
- **Parameter Chl a:** Einheit [µg/L], Blindwerte: Aceton 90%
- **Küvettenhalter:** Fluoreszenz-Halter (90°)
- **Küvette:** Glasküvette (lösemittelfest)
- **LED(s):** blaue LED ~450 nm
- **Ex-Filter:** Bandpass blau (nach Aufbau)
- **Em-Filter:** Langpass ~650 nm (vor dem TSL2591)
- **Messbereich:** nach eigener Validierung
- **Reagenzien:** Aceton 90 % (Extraktion), Filter GF/F
- **Standards:** Chlorophyll a (z. B. Sigma C5753) in Aceton 90 %
- **Optionen:** Methode ohne Ansäuerung (nach Welschmeyer)
- **Weitere Unterlagen:** Handbuch, Kapitel Chlorophyll

**Durchführung**

1. Probe filtrieren, Filter in Aceton 90 % extrahieren (dunkel, kalt).
2. Halter und blaues LED-Modul einsetzen.
3. Blindwert Aceton 90 %, dann Chl-a-Standards messen.
4. Extrakte messen; Ergebnis über Extrakt-/Probenvolumen umrechnen.

## Trübung (Nephelometrie, ISO 7027-1)

- **Methode:** Turbidimetrie
- **Sensor:** TSL2591 IR, Verstärkung 428x, 100 ms
- **Alternativer Sensor:** AS7343 NIR, Verstärkung 256x, 100 ms
- **Parameter Trübung:** Einheit [FNU], Blindwerte: H2O
- **Küvettenhalter:** Nephelometrie-Halter (90°)
- **Küvette:** klare Glasküvette, außen sauber
- **LED(s):** IR-LED 860 nm
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; TSL2591 IR-Kanal
- **Messbereich:** bis höchster Formazin-Standard
- **Reagenzien:** trübungsfreies Wasser
- **Standards:** Formazin-Verdünnungen (z. B. 1/10/40/100 FNU)
- **Optionen:** AS7343 Kanal NIR (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** ISO 7027-1; Handbuch, Kapitel Trübung

**Durchführung**

1. Nephelometrie-Halter (90°) und IR-LED-Modul einsetzen.
2. Blindwert mit trübungsfreiem Wasser.
3. Formazin-Standards aufsteigend messen.
4. Probe vor dem Messen vorsichtig schwenken, Luftblasen vermeiden.

## Nitrat + Nitrit (Photometrie, Kit)

- **Methode:** Photometrie
- **Sensor:** TSL2591 FULL, Verstärkung 25x, 100 ms
- **Alternativer Sensor:** AS7343 F4, Verstärkung 64x, 100 ms
- **Parameter NO3+NO2:** Einheit [mg/L], Blindwerte: Reagenz
- **Küvettenhalter:** Absorbanz-Halter (180°, gerade)
- **Küvette:** 5-cm-Küvette (Glas/PS)
- **LED(s):** grüne LED 520 nm; Dual-LED-Board: LED 1 (527 nm)
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; die LED bestimmt die Wellenlänge (TSL2591 FULL)
- **Messbereich:** laut Kit; LED nach Reagenz und Messbereich wählen
- **Reagenzien:** Nitrat-Testkit mit Reduktion zu Nitrit (z. B. Wasserpantscher, API)
- **Standards:** KNO3-Verdünnungen
- **Optionen:** Mehrpunktkalibrierung, Nullabgleich je Serie; AS7343 Kanal F4 (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** Handbuch, Kapitel Photometrie

**Durchführung**

1. Halter und LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Reagenzblindwert messen, dann Standards (mind. 1, besser 3-5) mit Kit-Reagenzien.
3. Probe mit Kit-Reagenzien ansetzen, Reaktionszeit laut Hersteller abwarten.
4. Messreihe oeffnen. LINKS = Nullabgleich mit frischem Reagenzblindwert.
5. Probe einsetzen, A druecken. Ueber dem hoechsten Standard: Probe verduennen.

## Nitrit (Photometrie, Kit)

- **Methode:** Photometrie
- **Sensor:** TSL2591 FULL, Verstärkung 25x, 100 ms
- **Alternativer Sensor:** AS7343 F4, Verstärkung 64x, 100 ms
- **Parameter NO2:** Einheit [mg/L], Blindwerte: Reagenz
- **Küvettenhalter:** Absorbanz-Halter (180°, gerade)
- **Küvette:** 5-cm-Küvette (Glas/PS)
- **LED(s):** grüne LED 520 nm; Dual-LED-Board: LED 1 (527 nm)
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; die LED bestimmt die Wellenlänge (TSL2591 FULL)
- **Messbereich:** laut Kit; LED nach Reagenz und Messbereich wählen
- **Reagenzien:** Nitrit-Testkit (Azofarbstoff)
- **Standards:** NaNO2-Verdünnungen
- **Optionen:** Mehrpunktkalibrierung, Nullabgleich je Serie; AS7343 Kanal F4 (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** Handbuch, Kapitel Photometrie

**Durchführung**

1. Halter und LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Reagenzblindwert messen, dann Standards (mind. 1, besser 3-5) mit Kit-Reagenzien.
3. Probe mit Kit-Reagenzien ansetzen, Reaktionszeit laut Hersteller abwarten.
4. Messreihe oeffnen. LINKS = Nullabgleich mit frischem Reagenzblindwert.
5. Probe einsetzen, A druecken. Ueber dem hoechsten Standard: Probe verduennen.

## Phosphat (Molybdänblau)

- **Methode:** Photometrie
- **Sensor:** TSL2591 FULL, Verstärkung 25x, 100 ms
- **Alternativer Sensor:** AS7343 F7, Verstärkung 64x, 100 ms
- **Parameter PO4:** Einheit [mg/L], Blindwerte: Reagenz
- **Küvettenhalter:** Absorbanz-Halter (180°, gerade)
- **Küvette:** 5-cm-Küvette (Glas/PS)
- **LED(s):** rote LED 660 nm; Dual-LED-Board: LED 2 (660 nm)
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; die LED bestimmt die Wellenlänge (TSL2591 FULL)
- **Messbereich:** laut Kit; LED nach Reagenz und Messbereich wählen
- **Reagenzien:** Phosphat-Testkit (Molybdänblau)
- **Standards:** KH2PO4-Verdünnungen
- **Optionen:** Mehrpunktkalibrierung, Nullabgleich je Serie; AS7343 Kanal F7 (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** Handbuch, Kapitel Photometrie

**Durchführung**

1. Halter und LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Reagenzblindwert messen, dann Standards (mind. 1, besser 3-5) mit Kit-Reagenzien.
3. Probe mit Kit-Reagenzien ansetzen, Reaktionszeit laut Hersteller abwarten.
4. Messreihe oeffnen. LINKS = Nullabgleich mit frischem Reagenzblindwert.
5. Probe einsetzen, A druecken. Ueber dem hoechsten Standard: Probe verduennen.

## Ammonium (Indophenolblau)

- **Methode:** Photometrie
- **Sensor:** TSL2591 FULL, Verstärkung 25x, 100 ms
- **Alternativer Sensor:** AS7343 F7, Verstärkung 64x, 100 ms
- **Parameter NH4:** Einheit [mg/L], Blindwerte: Reagenz
- **Küvettenhalter:** Absorbanz-Halter (180°, gerade)
- **Küvette:** 5-cm-Küvette (Glas/PS)
- **LED(s):** rote LED 660 nm; Dual-LED-Board: LED 2 (660 nm)
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; die LED bestimmt die Wellenlänge (TSL2591 FULL)
- **Messbereich:** laut Kit; LED nach Reagenz und Messbereich wählen
- **Reagenzien:** Ammonium-Testkit (Salicylat/Indophenol)
- **Standards:** NH4Cl-Verdünnungen
- **Optionen:** Mehrpunktkalibrierung, Nullabgleich je Serie; AS7343 Kanal F7 (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** Handbuch, Kapitel Photometrie

**Durchführung**

1. Halter und LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Reagenzblindwert messen, dann Standards (mind. 1, besser 3-5) mit Kit-Reagenzien.
3. Probe mit Kit-Reagenzien ansetzen, Reaktionszeit laut Hersteller abwarten.
4. Messreihe oeffnen. LINKS = Nullabgleich mit frischem Reagenzblindwert.
5. Probe einsetzen, A druecken. Ueber dem hoechsten Standard: Probe verduennen.

## Eisen (Phenanthrolin)

- **Methode:** Photometrie
- **Sensor:** TSL2591 FULL, Verstärkung 25x, 100 ms
- **Alternativer Sensor:** AS7343 F4, Verstärkung 64x, 100 ms
- **Parameter Fe:** Einheit [mg/L], Blindwerte: Reagenz
- **Küvettenhalter:** Absorbanz-Halter (180°, gerade)
- **Küvette:** 5-cm-Küvette (Glas/PS)
- **LED(s):** grüne LED 520 nm; Dual-LED-Board: LED 1 (527 nm)
- **Ex-Filter:** keiner
- **Em-Filter:** keiner; die LED bestimmt die Wellenlänge (TSL2591 FULL)
- **Messbereich:** laut Kit
- **Reagenzien:** Eisen-Testkit (Phenanthrolin)
- **Standards:** Fe-Standardlösung, verdünnt
- **Optionen:** Mehrpunktkalibrierung, Nullabgleich je Serie; AS7343 Kanal F4 (noch ungetestet) im Menü Sensor wählbar
- **Weitere Unterlagen:** Handbuch, Kapitel Photometrie

**Durchführung**

1. Halter und LED-Modul einsetzen, LED einschalten.
2. Kalibrierung: Reagenzblindwert messen, dann Standards (mind. 1, besser 3-5) mit Kit-Reagenzien.
3. Probe mit Kit-Reagenzien ansetzen, Reaktionszeit laut Hersteller abwarten.
4. Messreihe oeffnen. LINKS = Nullabgleich mit frischem Reagenzblindwert.
5. Probe einsetzen, A druecken. Ueber dem hoechsten Standard: Probe verduennen.
