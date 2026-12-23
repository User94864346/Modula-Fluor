# ModulaFluor

**Ein mobiles Open-Science-Fluorometer für die Umweltanalytik** – Trübung, Chlorophyll, Ammonium, Orthophosphat, Nitrat + Nitrit und PAK im Gewässermonitoring, ergänzt um gelöste organische Stoffe (FDOM) und dsDNA.

ModulaFluor baut auf dem [Open Colorimeter von IO Rodeo](https://blog.iorodeo.com/open-colorimeter-product-guide/) auf. Ein Adafruit PyBadge steuert wechselbare optische Module für drei Messprinzipien:

| Messprinzip | Geometrie | Beispiele |
|---|---|---|
| Fluorometrie | Detektor bei 90° zur LED | PAK (275 nm, AS7331 UVA), Chlorophyll (450 nm, BP650), dsDNA (485 nm) |
| Nephelometrie | Streulicht bei 90° | Trübung |
| Photometrie | Detektor gegenüber der LED (180°) | Ammonium, Orthophosphat (660 nm), Nitrat + Nitrit (520 nm) |

Das Projekt entstand im Rahmen von **Jugend forscht** (Fachgebiet Biologie) am Carl-von-Ossietzky-Schulzentrum Bremerhaven.

![Gerätebasis](photos/fig01_geraetebasis.jpg)

## Inhalt

| Ordner | Inhalt |
|---|---|
| [`firmware/`](firmware/) | Firmware **MF1.1** für CircuitPython 9.2.9 auf dem Adafruit PyBadge, Applikationsprofile (`apps/*.json`) und Prüfwerkzeuge |
| [`hardware/mechanical/`](hardware/mechanical/) | STEP- und STL-Dateien: PAK-Modul, dsDNA-Modul; Durchlichthalter folgen |
| [`hardware/pcb/`](hardware/pcb/) | LED-Platinen von IO Rodeo: radial 16 mA und 275 nm/24 mA (KiCad, Gerber, BOM, Bestückung für JLCPCB) |
| [`bom/`](bom/) | Stückliste (BOM) nach Modulen |
| [`docs/report/`](docs/report/) | Jugend-forscht-Bericht als Quarto-Projekt (ein `.qmd` je Kapitel) mit `references.bib` |
| [`docs/datasheets/`](docs/datasheets/) | Links zu Datenblättern der Hauptkomponenten |
| [`docs/links.md`](docs/links.md) | Links zu IO Rodeo (Blog, Repositories) und weiteren Projekten |
| [`photos/`](photos/) | Fotos des Aufbaus |

## Schnellstart

1. **Hardware:** Gerätebasis nach der Anleitung des Open Colorimeters aufbauen. Danach das gewünschte Modul drucken und montieren (`hardware/mechanical/`). Teile siehe [`bom/BOM.csv`](bom/BOM.csv).
2. **Firmware:** CircuitPython 9.2.9 auf den PyBadge spielen. Danach den Inhalt von `firmware/CIRCUITPY/` auf das Laufwerk `CIRCUITPY` kopieren. Hinweise in [`firmware/BITTE_ZUERST_LESEN.txt`](firmware/BITTE_ZUERST_LESEN.txt).
3. **Applikation wählen:** Im Hauptmenü unter „App“ die Messgröße auswählen. Die Aufbau-Hilfe zeigt Halter, LED, Filter und Sensor an.
4. **Kalibrieren:** Blindwert und Standards messen. Die Firmware berechnet eine lineare Kalibrierung und speichert sie je Applikation.

> **Sicherheit:** Die 275-nm-LEDs des PAK-Moduls strahlen UV-C-Licht ab. Nie direkt in die LED blicken, Haut nicht bestrahlen. Das Modul nur im geschlossenen Messraum betreiben. Für Naphthalin und Lösemittel gelten die Sicherheitsdatenblätter.

## Bericht als PDF erzeugen

```bash
cd docs/report
quarto render report.qmd --to typst   # ohne LaTeX, schnell
quarto render report.qmd --to pdf     # LaTeX (vorher: quarto install tinytex)
quarto render report.qmd --to docx    # Word
```

Die Ausgabe landet in `docs/report/_output/`. Details stehen in [`docs/report/README.md`](docs/report/README.md).

Für den mobilen Einsatz passen Gerät, Halter und Küvetten in einen HMF-Outdoorkoffer ODK100 (23 cm) mit Rasterschaumstoff ([Produktseite](https://hmf.de/products/outdoor-fotokoffer-waffenkoffer-mit-rasterschaumstoff-hmf-odk100)).

## Mitwirkende

- **Vitalii Serbin:** Projekt, PAK-Modul, Messungen, Bericht
- **Matthias Birkicht** (ZMT): Betreuung, dsDNA-Modul, photometrische Vorarbeiten, Calibration Suite
- **Katja Pertlicsek** (CvO): Betreuung
- **Hans-Ludwig Schünemann:** Design, Fräsen und Probedrucke des PAK-Küvettenhalters
- **Jonas Nuber:** Ausmessen der Bauteile für den PAK-Küvettenhalter
- **Florian Bock** (3D-Haven): Mechanik des dsDNA-Moduls
- **IO Rodeo:** Open Colorimeter und LED-Platinen

## Lizenz

Eigene Inhalte dieses Repositorys (Firmware MF1.1, PAK-Modul, Bericht, BOM, Fotos) stehen unter der [MIT-Lizenz](LICENSE). Übernommene Teile behalten ihre Originallizenz, siehe [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Zitieren

Siehe [`CITATION.cff`](CITATION.cff).
# Modula-Fluor
