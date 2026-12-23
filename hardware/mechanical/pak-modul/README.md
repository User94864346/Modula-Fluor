# PAK-Modul

![Vorschau](pak_preview.png)

| Datei | Teil | Außenmaße (mm) |
|---|---|---|
| `step/Kuevettenhalter_PAK.step` | Küvettenhalter für 10-mm-Quarzküvette mit zwei LED-Plätzen und Sensorfenster bei 90° | 32 × 54 × 29 (mit Grundplatte) |
| `step/PAK_Deckel.step` | Deckel bzw. Lichtschutzkappe (Stand 21.12.2026) | 38 × 39 × 42 |
| `step/alt/` | frühere Deckelversion (`cap_modified`) | – |
| `stl/*.stl` | Druckdateien, aus den STEP-Dateien erzeugt | – |

- **Optik:** Zwei gegenüberliegende 275-nm-LEDs beleuchten die Küvette. Der AS7331 misst die Fluoreszenz bei 90° im UVA-Kanal.
- **Sensor:** SparkFun Mini Spectral UV Sensor AS7331 (SEN-23518, bei Eckstein Art. SF23518), etwa 25 × 13 mm. Die Reihe der Lötlöcher (SYN, INT, GND, 3V3, SDA, SCL) wird abgesägt, damit die Platine in den Halter passt. Angeschlossen wird über Qwiic, die I²C-Adresse bleibt 0x74.
- **Mitwirkung:** Hans-Ludwig Schünemann half beim Design, beim Fräsen und bei den Probedrucken. Jonas Nuber hat die Bauteile vermessen.

> **UV-C:** Die LEDs nur im geschlossenen Halter mit aufgesetztem Deckel einschalten.
