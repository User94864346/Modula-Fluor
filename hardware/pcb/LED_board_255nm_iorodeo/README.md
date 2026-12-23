# UV-LED-Platine 255 nm (für PAK_Phe)

Diese Platine ist für das geplante Phenanthren-Profil **PAK_Phe** gedacht. Die MF1-Applikation `pak_phe` arbeitet mit einer 255-nm-LED.

| Angabe | Wert |
|---|---|
| IO-Rodeo-Projekt | `fixed/10V_regulator/255nm_IN_C35PPCTGU0_16mA`, Revision `ver_0p1_rev_1` |
| LED (D1) | Inolux IN-C35PPCTGU0, 255 nm (250–260 nm), Gehäuse 3535 |
| Konstantstrom | 16 mA, R3 = 390 Ω (die 275-nm-Platine hat 24 mA, R3 = 590 Ω) |
| Treiber | Aufwärtswandler AP3012 (U1), Stromregelung mit AS321 (U2) und MMBT5551 (Q1) |
| Anschlüsse | J1, J2: JST SH 4-polig |
| Leiterplatte | 2 Lagen, 1,6 mm |

Schaltplan als PDF: `kicad/schematic_255nm_led_board.pdf`.

## Zwei Bestückungsvarianten

| Variante | Dateien | LED |
|---|---|---|
| **A – mit LED** | `production/ver_0p1_rev_1/BOM_…xlsx` und `CPL_…xlsx` | Die LED steht nicht im LCSC-Lager („Global Parts“). Sie muss über JLCPCB Global Sourcing vorbestellt werden. |
| **B – ohne LED** | `production/ver_0p1_rev_1/noled/BOM_…xlsx` und `CPL_…xlsx` | JLCPCB bestückt alles außer D1. Die LED wird selbst beschafft und aufgelötet. |

## Bestellung bei JLCPCB

1. **Leiterplatte:** Auf jlcpcb.com die Datei `gerber/255nm_IN_C35PPCTGU0_16mA_v0p1_r1.zip` hochladen. Die Abmessungen erkennt JLCPCB selbst. Einstellungen: 2 Lagen, 1,6 mm, FR-4, bleifreies HASL. Die Farbe ist frei wählbar, Grün ist am günstigsten. Mindestmenge sind 5 Platinen.
2. **Bestückung:** „PCB Assembly“ einschalten, Variante „Economic“, Seite „Top“. Anzahl wählen, etwa 2 oder 5.
3. **BOM und CPL hochladen:** die Dateien der gewählten Variante A oder B.
4. **Variante A – LED zuordnen:** Bei D1 meldet JLCPCB „Global Parts“. Unter „Global Sourcing“ bzw. „Order Parts“ nach **IN-C35PPCTGU0** suchen, die LED in die eigene Teilebibliothek vorbestellen und dann D1 zuordnen. Das kann einige Tage bis Wochen dauern. Pro Platine 1 LED bestellen, besser 1 bis 2 als Reserve.
5. **Prüfen:**
   - Bauteilpositionen in der Vorschau, besonders die **Ausrichtung von D1** (Kathodenmarkierung) und die **Stecker J1/J2**. Laut `kicad/notes.txt` musste JLCPCB den Footprint von C145956 schon einmal korrigieren.
   - Fehlende Teile ersetzen. JLCPCB schlägt gleichwertigen Ersatz vor. Bei Widerständen und Kondensatoren gleichen Wert und Footprint wählen.
6. **Bestellung abschließen:** Die Bestellung und die Bezahlung machst du selbst in deinem JLCPCB-Konto.

## Variante B: LED selbst beschaffen

- Bezug zum Beispiel über DigiKey (IN-C35PPCTGU0). Der Preis liegt bei etwa 20 € pro Stück, Stand Dezember 2026.
- Die 3535-LED hat ein Wärmepad auf der Unterseite. Am besten wird sie mit Heißluft oder einer Heizplatte gelötet, nicht mit dem Lötkolben.

> **UV-C:** 255 nm schädigt Augen und Haut schon bei kurzer Bestrahlung. Die LED nie offen betreiben und nicht hineinsehen. Für Tests eine UV-Schutzbrille tragen und die Platine nur im geschlossenen Halter einschalten.

## Quelle und Lizenz

IO Rodeo, [i_control_led](https://github.com/iorodeo/i_control_led). Lizenz: Creative Commons Attribution 4.0 International (`license/CC-BY-4.0.txt`).
