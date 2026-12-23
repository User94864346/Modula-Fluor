# Durchlichthalter (Photometrie)

| Datei | Küvette | Herkunft |
|---|---|---|
| `step/Kuevettenhalter_10mm_Absorbanz_IORodeo.step` | 10 mm (Außenmaß 12,5 × 12,5 mm), z. B. Sarstedt | IO Rodeo, Open Colorimeter („ThroughHoleLedPocket“), unverändert |
| `step/Kuevettenhalter_50mm_Absorbanz.step` | 50 mm, Hach Lange LZP341 | vom IO-Rodeo-Halter abgeleitet, in Lichtrichtung gestreckt |

Bei beiden liegen LED und Sensor gegenüber (180°), die optische Achse liegt 20 mm über der Grundfläche.

**50-mm-Halter:** Die Tasche misst 54,1 × 12,6 mm. Angenommen ist eine Küvette mit 54,0 mm Außenlänge. Vor dem Druck die Küvette messen und den Halter neu erzeugen mit `python ../skripte/build50.py <Außenlänge>`. Das hintere Lochpaar im Flansch liegt 63,5 mm statt 22 mm vom vorderen entfernt.

Lizenz: CC BY 4.0 (`LICENSE_CC-BY-4.0.txt`), Original © IO Rodeo, https://github.com/iorodeo/open_colorimeter
