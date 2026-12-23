"""ModulaFluor Universal-Küvettenhalter 10 mm mit Magnet-Trägern.

Koordinaten: Küvettenmitte im Ursprung, z nach oben, Lichtachse z = 20 mm.
Seiten (Ports): -y = 0°, +x = 90°, +y = 180°, -x = 270°. Alle vier Seiten sind gleich.
Lokale Port-Koordinaten: u = seitlich, w = Abstand von der Mitte nach außen, z = Höhe.
Grundplatte (Flansch mit Befestigungslöchern) aus dem IO-Rodeo-Halter (CC BY 4.0) übernommen.
"""
import sys, math
sys.path.insert(0, '/home/claude/v6')
from cadlib import *

# ---------------- Parameter (mm) ----------------
POCKET = 12.6 / 2          # halbe Küvettentasche
Z_FLOOR, Z_TOP = 5.0, 43.5 # Taschenboden, Oberkante Halter
BLK = 16.0                 # halbe Blockbreite in x (wie Original)
BLK_Y_PLACEHOLDER = 0               # halbe Blocktiefe in y (Platz für die Aufnahme der fernen Seiten)
ZA = 20.0                  # Lichtachse
BOARD_H = 25.4             # Platinenlänge (hochkant)
BOARD_W = {'led': 20.0, 'sensor': 17.8}
BOARD_T = 1.6
CLR = 0.3                  # Spiel um die Platine
import os as _os
FILTER_SIZE = float(_os.environ.get('FILTER_SIZE', 10.0))   # Kantenlänge des Filters (neemoo 10 x 10 mm)
FILTER_THK = float(_os.environ.get('FILTER_THK', 1.0))      # Filterdicke – bitte nachmessen!
FILTER = FILTER_SIZE + 0.3                                  # Tasche mit Spiel
FILTER_T = FILTER_THK + 0.1
WALL_MIN = 0.8                                              # Restwand zwischen Filter und Küvettentasche
D_NEAR = max(10.4, POCKET + WALL_MIN + FILTER_T + 2.0)      # Platinen-Vorderseite, alle vier Seiten gleich
D_FAR = D_NEAR if _os.environ.get('VERSETZT', '0') == '0' else D_NEAR + 2.7
D_FRONT = D_NEAR
BLK_Y = BLK + (D_FAR - D_NEAR) if D_FAR != D_NEAR else BLK
W_SEAT = D_FRONT + BOARD_T # = 12.0, Anlagefläche Träger
CAV = 2.0                  # allgemeine Bauteilfreiheit vor der Platine
CONN_U, CONN_D = 3.5, 3.1  # Steckerfreiraum: halbe Breite, Tiefe vor der Platine
PLUG_Z1 = 37.0             # Oberkante Steckerfreiraum (Stecker + Kabelbogen)
AP_D = 5.4                 # Lichtfenster Ø
CAR_U = 11.85              # halbe Trägerbreite
REC_U = 12.0               # halbe Breite der Trägeraufnahme
Z_REC = 6.5                # Boden der Trägeraufnahme
CAR_T = 7.5                # Trägerdicke (Gewindeeinsätze 6,5 tief)
CAR_TOP = Z_TOP + 2.0      # Griffkante
MAG_D, MAG_H = 6.0, 3.0    # Magnete 6 x 3
MAG_POCKET_D = MAG_D + 0.2
MAG_POCKET_H = MAG_H + 0.2 # Magnet 0,2 mm vertieft
MAG_U, MAG_Z = 5.5, 40.45  # Magnetlage (u = ±5,5; z-Mitte)
TONGUE_U, TONGUE_W0, TONGUE_W1, TONGUE_Z = 8.0, 12.2, 13.6, 2.0
INS_D, INS_DEPTH = 4.0, 6.5  # Ruthex M2,5 x 5,7
HOLES = {'led': (7.46, 10.16), 'sensor': (6.35, 10.16)}   # Lochbild hochkant: ±u, ±(z-ZA)
RADIAL_SETBACK = 6.0       # 5-mm-LED-Träger: Platine 6 mm weiter außen

def pbox(u0, u1, w0, w1, z0, z1):
    """Quader in Port-Koordinaten der Seite -y."""
    return box(u0, u1, -w1, -w0, z0, z1)

def pcyl_w(u, z, d, w0, w1):
    """Zylinder entlang w (Normale) in Port-Koordinaten der Seite -y."""
    return cyl((u, -w0, z), (0, -1, 0), d / 2, w1 - w0)

def on_face(s, k, d=None):
    if d is not None and abs(d - D_NEAR) > 1e-9:
        s = move(s, dy=-(d - D_NEAR))
    return rotz(s, 90 * k) if k else s

# ---------------- Halter ----------------
orig = load('/home/claude/v6/ThroughHoleLedPocket.step')
flange = common(orig, box(-40, 40, -40, 40, -1, Z_FLOOR))          # Grundplatte mit Löchern
H = fuse(flange, box(-BLK, BLK, -BLK_Y, BLK_Y, 0, Z_TOP))
H = cut(H, box(-POCKET, POCKET, -POCKET, POCKET, Z_FLOOR, Z_TOP + 1))   # Küvettentasche

def port_cut(d, outer):
    seat = d + BOARD_T
    floor = d - CAV
    bw = BOARD_W['led'] / 2 + CLR
    zb0, zb1 = ZA - BOARD_H / 2 - CLR, ZA + BOARD_H / 2 + CLR
    c = pbox(-bw, bw, floor, seat + 0.01, zb0, zb1)                                # Platine + Bauteilfreiheit
    c = fuse(c, pbox(-CONN_U, CONN_U, d - CONN_D, seat, zb0, zb0 + 5.0))            # Stecker unten
    c = fuse(c, pbox(-CONN_U, CONN_U, d - CONN_D, seat, zb1 - 5.0, PLUG_Z1))        # Stecker oben + Kabel
    c = fuse(c, pbox(-FILTER/2, FILTER/2, floor - FILTER_T, floor + 0.01, ZA - FILTER/2, ZA + FILTER/2))  # Filtertasche
    c = fuse(c, pcyl_w(0, ZA, AP_D, POCKET - 0.5, floor))                          # Lichtfenster
    c = fuse(c, pbox(-REC_U, REC_U, seat, outer + 1, Z_REC, Z_TOP + 1))             # Trägeraufnahme
    c = fuse(c, pbox(-TONGUE_U - 0.3, TONGUE_U + 0.3, seat + 0.2 - 0.3, seat + 1.6 + 0.3,
                     Z_REC - TONGUE_Z - 0.2, Z_REC + 0.1))                          # Schlitz für Zunge
    for s_ in (-1, 1):                                                              # Magnettaschen, von oben einsetzbar
        c = fuse(c, pcyl_w(s_ * MAG_U, MAG_Z, MAG_POCKET_D, seat - MAG_POCKET_H, seat + 0.01))
        c = fuse(c, pbox(s_ * MAG_U - MAG_POCKET_D / 2, s_ * MAG_U + MAG_POCKET_D / 2,
                         seat - MAG_POCKET_H, seat + 0.01, MAG_Z, Z_TOP + 1))
    return c

FACE_D = {0: D_FAR, 1: D_NEAR, 2: D_FAR, 3: D_NEAR}     # k: 0 = -y, 1 = +x, 2 = +y, 3 = -x
FACE_OUT = {0: BLK_Y, 1: BLK, 2: BLK_Y, 3: BLK}
for k in range(4):
    H = cut(H, on_face(port_cut(FACE_D[k], FACE_OUT[k]), k))
# Pinzetten-Kerben an den Taschenecken (zum Herausnehmen der Küvette)
for sx in (-1, 1):
    for sy in (-1, 1):
        H = cut(H, cyl((sx * POCKET, sy * POCKET, Z_TOP - 6), (0, 0, 1), 2.0, 7))
H = clean(H); info(H, 'Halter')

# ---------------- Träger (auf Seite -y, Vorderseite bei w = W_SEAT) ----------------
def carrier(kind):
    setback = RADIAL_SETBACK if kind == 'radial' else 0.0
    t = CAR_T + setback
    C = pbox(-CAR_U, CAR_U, W_SEAT, W_SEAT + t, Z_REC + 0.15, CAR_TOP)
    if kind == 'radial':   # außerhalb des Blocks unten höher, damit die Flanschschrauben frei bleiben
        C = cut(C, pbox(-CAR_U - 1, CAR_U + 1, BLK + 0.5, W_SEAT + t + 1, 0, 9.5))
    C = fuse(C, pbox(-TONGUE_U, TONGUE_U, TONGUE_W0, TONGUE_W1, Z_REC - TONGUE_Z, Z_REC + 0.2))  # Zunge
    for s in (-1, 1):
        C = cut(C, pcyl_w(s * MAG_U, MAG_Z, MAG_POCKET_D, W_SEAT - 0.01, W_SEAT + MAG_POCKET_H))
    if kind == 'blind':
        return clean(C)
    # Kabeldurchführung hinter dem oberen Stecker
    C = cut(C, pbox(-CONN_U - 0.1, CONN_U + 0.1, W_SEAT - 1, W_SEAT + t + 1,
                    ZA + BOARD_H / 2 - 0.5, PLUG_Z1))
    pattern = 'led' if kind in ('led', 'radial') else 'sensor'
    hu, hz = HOLES[pattern]
    if kind == 'radial':
        bw = BOARD_W['led'] / 2 + CLR
        C = cut(C, pbox(-bw, bw, W_SEAT - 1, W_SEAT + setback, ZA - BOARD_H / 2 - CLR, ZA + BOARD_H / 2 + CLR))
    seat = W_SEAT + setback
    for su in (-1, 1):
        for sz in (-1, 1):
            C = cut(C, pcyl_w(su * hu, ZA + sz * hz, INS_D, seat - 0.01, seat + INS_DEPTH))
    # Markierung der Plattenart auf der Rückseite (Kerben: 1 = LED, 2 = Sensor, 3 = radial)
    n = {'led': 1, 'sensor': 2, 'radial': 3}[kind]
    for i in range(n):
        C = cut(C, pbox(-6 + 3 * i, -5 + 3 * i, W_SEAT + t - 0.6, W_SEAT + t + 1, CAR_TOP - 4, CAR_TOP + 1))
    return clean(C)

parts = {k: carrier(k) for k in ('led', 'sensor', 'radial', 'blind')}
for k, s in parts.items():
    info(s, f'Träger {k}')

# ---------------- Prüfungen ----------------
def vol(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()
# Träger auf allen vier Seiten dürfen sich nicht gegenseitig und den Halter nicht durchdringen
for k in ('led', 'radial'):
    for f in range(4):
        v = vol(common(on_face(parts[k], f, FACE_D[f]), H))
        print(f'Überschneidung Träger {k} auf Seite {f*90}° mit Halter: {v:.3f} mm³')
for a, b in ((0, 1), (1, 2), (0, 3)):
    v = vol(common(on_face(parts['led'], a, FACE_D[a]), on_face(parts['sensor'], b, FACE_D[b])))
    print(f'Überschneidung Träger Seite {a*90}° / {b*90}°: {v:.3f} mm³')
# Platinen-Dummys (LED quer 20 x 25,4) auf allen Seiten gegen Halter
for f in range(4):
    bd = on_face(pbox(-10, 10, D_FRONT, W_SEAT, ZA - BOARD_H / 2, ZA + BOARD_H / 2), f, FACE_D[f])
    print(f'Platine Seite {f*90}° vs Halter: {vol(common(bd, H)):.3f} mm³')

cav = {f: on_face(pbox(-10.3, 10.3, FACE_D[f] - CAV, FACE_D[f] + BOARD_T, ZA - 13, ZA + 13), f) for f in range(4)}
for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
    print(f'Hohlraum Seite {a} / {b} Überschneidung: {vol(common(cav[a], cav[b])):.3f} mm³')
# ---------------- Export ----------------
import os
os.makedirs('out', exist_ok=True)
save(H, 'out/Universalhalter_10mm_Magnet_Halter.step', 'Universalhalter_10mm_Magnet')
names = {'led': 'Traeger_LED_Platine', 'sensor': 'Traeger_Sensor_Platine',
         'radial': 'Traeger_LED_radial_5mm', 'blind': 'Blindplatte_Lichtfalle'}
from OCP.gp import gp_Ax1
def print_pose(s):
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), math.radians(90))
    r = BRepBuilderAPI_Transform(s, t, True).Shape()
    b = Bnd_Box(); BRepBndLib.Add_s(r, b); m = b.CornerMin()
    return move(r, -m.X(), -m.Y(), -m.Z())
for k, n in names.items():
    save(print_pose(parts[k]), f'out/{n}.step', n)
asm = H
for f, k in ((1, 'led'), (3, 'led'), (2, 'sensor'), (0, 'blind')):
    asm = fuse(asm, on_face(parts[k], f, FACE_D[f]))
save(asm, 'out/Baugruppe_Fluoreszenz_Ansicht.step', 'Baugruppe_Fluoreszenz')
print('fertig')
