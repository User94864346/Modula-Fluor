# Datenblätter und Spezifikationen

Die Datenblätter sind verlinkt statt abgelegt, weil die Hersteller ihre Weitergabe meist nicht erlauben. Beim Bau bitte die jeweils aktuelle Fassung beim Hersteller laden.

## Sensoren

| Bauteil | Aufgabe | Link |
|---|---|---|
| ams OSRAM TSL2591 | VIS/NIR-Detektor: Trübung, Chlorophyll, dsDNA, Photometrie | [Datenblatt DS000338](https://look.ams-osram.com/m/c901de8e97608f8/original/TSL2591-DS000338.pdf) |
| Adafruit TSL2591 (Produkt 1980) | Breakout-Board | [Learn Guide](https://learn.adafruit.com/adafruit-tsl2591) |
| ams OSRAM AS7331 | UVA/UVB/UVC-Sensor: PAK-Modul (UVA-Kanal) | [Produktseite und Datenblatt](https://ams-osram.com/products/sensor-solutions/ambient-light-color-spectral-proximity-sensors/ams-as7331-spectral-uv-sensor) |
| **SparkFun Mini Spectral UV Sensor AS7331 (SEN-23518)** | **im PAK-Modul verbaut** (Lötlochreihe abgesägt), Qwiic, I²C 0x74 | [Eckstein, Art. SF23518](https://eckstein-shop.de/SparkFun-Mini-Spectral-UV-Sensor-AS7331-Qwiic-for-Arduino) |
| IO Rodeo AS7331 UV Sensor Board | Breakout-Board für das Open Colorimeter | [Produktseite](https://iorodeo.com/products/as7331-uv-sensor-board), [Treiber iorodeo-as7331](https://github.com/iorodeo/iorodeo-as7331) |
| Adafruit AS7331 (Produkt 6476) | alternatives Breakout-Board | [Produktseite](https://www.adafruit.com/product/6476), [Treiber Adafruit_CircuitPython_AS7331](https://github.com/adafruit/Adafruit_CircuitPython_AS7331) |
| ams OSRAM AS7343 | 14-Kanal-Spektralsensor: DAN-Assay, optional Photometrie | [Produktseite und Datenblatt](https://ams-osram.com/products/sensor-solutions/ambient-light-color-spectral-proximity-sensors/ams-as7343-spectral-sensor) |

## Steuerung und Elektronik

| Bauteil | Link |
|---|---|
| Adafruit PyBadge (Produkt 4200) | [Learn Guide, Downloads, Pinout](https://learn.adafruit.com/adafruit-pybadge/downloads) |
| Adafruit PCA9546 I²C-Multiplexer (Produkt 5664) | [Produktseite](https://www.adafruit.com/product/5664) |
| IO Rodeo LED-Platine radial 16 mA | [i_control_led](https://github.com/iorodeo/i_control_led/tree/main/fixed/5V_regulator/radial_16mA), Dateien in `hardware/pcb/LED_board_iorodeo/` |

## Küvetten, Assays und Zubehör

| Bauteil | Link |
|---|---|
| Promega QuantiFluor ONE dsDNA System | [Produktseite, Technical Manual TM405](https://www.promega.com/products/rna-analysis/dna-and-rna-quantitation/quantifluor-one-dsdna-system/) |
| Hach Lange LZP341 (50-mm-Küvette) | Herstellerkatalog Hach Lange |
| Sarstedt 10-mm-Küvetten | Herstellerkatalog Sarstedt |
| HMF ODK100, 23 cm | [Produktseite](https://hmf.de/products/outdoor-fotokoffer-waffenkoffer-mit-rasterschaumstoff-hmf-odk100) |

## Vergleichsgerät

| Gerät | Link |
|---|---|
| Turner Designs Trilogy | [Optical Specification Guide](https://docs.turnerdesigns.com/t2/doc/spec-guides/998-7281.pdf), [User's Manual](https://docs.turnerdesigns.com/t2/doc/manuals/998-7210.pdf) |
