# Platinen

Alle LED-Platinen stammen von IO Rodeo ([i_control_led](https://github.com/iorodeo/i_control_led), CC BY 4.0). Für ModulaFluor wurden sie bei **JLCPCB** gefertigt und bestückt.

| Ordner | Platine | Einsatz |
|---|---|---|
| [`LED_board_iorodeo/`](LED_board_iorodeo/) | Fester Strom, radial, 16 mA (`ver_0p1_rev_3`), 5-V-Regler | Wechsel-LEDs 450, 485, 520, 660 nm usw. für Fluoreszenz, Trübung und Photometrie |
| [`LED_board_275nm_iorodeo/`](LED_board_275nm_iorodeo/) | IControl HV LED V0.1 R2, 275 nm, 24 mA (`ver_0p1_rev_2`) | PAK-Modul, zwei Platinen gegenüber |
| [`LED_board_255nm_iorodeo/`](LED_board_255nm_iorodeo/) | 255 nm, 16 mA (`ver_0p1_rev_1`), Inolux IN-C35PPCTGU0 | geplantes Profil PAK_Phe; mit Bestellanleitung |

Jeder Ordner enthält KiCad-Dateien, Gerber- und Bohrdaten sowie BOM und Bestückungsdatei (CPL) für JLCPCB.

**So bestellst du bei JLCPCB:** Gerber-zip hochladen, „PCB Assembly“ wählen, dann BOM (`BOM_JLCPCB_*.xlsx`) und CPL (`CPL_JLCPCB_*.xlsx`) hochladen. Falls ein Bauteil nicht lieferbar ist, schlägt JLCPCB Ersatz vor. Die tatsächlich verwendeten Teile der radialen Platine stehen in `LED_board_iorodeo/BOM_JLCPCB_radial_16mA_bestellt.csv`.
