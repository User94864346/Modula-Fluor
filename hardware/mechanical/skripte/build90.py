import sys; sys.path.insert(0,'.')
from cadlib import *
P = load('ThroughHoleLedPocket.step'); info(P,'Original')
# --- Port-Wand der LED-Seite (-y) herauslösen
Z0 = 8.0                                     # Unterkante Adapter (über Flansch und Hohlkehle)
slab = common(P, box(-16.5, 16.5, -18.6, -6.3, Z0, 43.6))
slab = fuse(slab, box(-15.9, 15.9, -15.9, -6.3, 40.5, 43.5))   # Griffmulde des Originals im Adapter schließen
slab = common(slab, box(-16.5, 16.5, -18.6, -6.3, Z0, 43.6))
info(slab,'Port-Wand')
# -y -> +x drehen und an die Außenfläche x=16 setzen
adapter = move(rotz(slab, 90), dx=16.0 - 6.3)
# Lichtkanal Ø4 durch Adapter (weitet die Lochblende auf)
D_KANAL = 4.0
adapter = cut(adapter, cyl((15.0, 0, 20.0), (1, 0, 0), D_KANAL/2, 8.0))
# Befestigung Adapter -> Halter: 2x M3 bei y=±7, z=37.5
for y in (-7.0, 7.0):
    adapter = cut(adapter, cyl((15.0, y, 37.5), (1, 0, 0), 1.7, 20.0))          # Durchgang 3,4
    adapter = cut(adapter, cyl((25.7-3.2, y, 37.5), (1, 0, 0), 3.1, 6.0))  # Kopfsenkung Ø6,2, 3,2 tief (Außenfläche x=25,7)
adapter = clean(adapter); info(adapter,'Adapter 90°')
# --- Halter: Lichtkanal und Kernlöcher
H = cut(P, cyl((5.5, 0, 20.0), (1, 0, 0), D_KANAL/2, 11.0))
for y in (-7.0, 7.0):
    H = cut(H, cyl((9.0, y, 37.5), (1, 0, 0), 1.25, 7.5))                       # Kernloch Ø2,5 für M3 selbstschneidend
H = clean(H); info(H,'Halter mit 90°-Kanal')
both = fuse(H, adapter); info(both,'Baugruppe')
save(H, 'Kuevettenhalter_10mm_90grad_Halter.step', 'Kuevettenhalter_10mm_90grad_Halter')
save(adapter, 'Kuevettenhalter_10mm_90grad_Portadapter.step', 'Portadapter_90grad')
save(both, 'Kuevettenhalter_10mm_90grad_Baugruppe.step', 'Baugruppe_90grad')
