"""Explosionszeichnung des Universalhalters (HLR-Strichzeichnung) für das Handbuch."""
import sys, math, time
src = open('/home/claude/v7/build_mag.py').read()
src = src[:src.index('def vol(s):')]
exec(src)

from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape, HLRBRep_PolyAlgo, HLRBRep_PolyHLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.BRepMesh import BRepMesh_IncrementalMesh
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

# ---------- Normteile (lokale Port-Koordinaten der Seite -y) ----------
def board(kind):
    bw = BOARD_W[kind] / 2
    b = pbox(-bw, bw, D_FRONT, W_SEAT, ZA - BOARD_H / 2, ZA + BOARD_H / 2)
    hu, hz = HOLES[kind]
    for su in (-1, 1):
        for sz in (-1, 1):
            b = cut(b, pcyl_w(su * hu, ZA + sz * hz, 2.7, D_FRONT - 1, W_SEAT + 1))
    # Bauteile auf der Vorderseite
    if kind == 'led':
        b = fuse(b, pbox(-1.75, 1.75, D_FRONT - 1.4, D_FRONT, ZA - 1.75, ZA + 1.75))
    else:
        b = fuse(b, pbox(-1.0, 1.0, D_FRONT - 0.9, D_FRONT, ZA - 1.0, ZA + 1.0))
    for zc in (ZA - BOARD_H / 2 + 2.5, ZA + BOARD_H / 2 - 2.5):   # JST-SH-Stecker
        b = fuse(b, pbox(-3.0, 3.0, D_FRONT - 2.9, D_FRONT, zc - 2.1, zc + 2.1))
    return b

def screw(u, z, w_head):
    """ISO 7380 M2,5 x 6, Kopf zur Küvette, Schaft nach außen."""
    h = pcyl_w(u, z, 4.4, w_head, w_head + 1.3)
    return fuse(h, pcyl_w(u, z, 2.5, w_head + 1.3, w_head + 1.3 + 6.0))

def insert(u, z, w0):
    s = pcyl_w(u, z, 3.9, w0, w0 + 5.7)
    return cut(s, pcyl_w(u, z, 2.4, w0 - 1, w0 + 7))

def magnet_w(u, w0):            # Achse entlang w (im Träger)
    return pcyl_w(u, MAG_Z, MAG_D, w0, w0 + MAG_H)

def magnet_holder(u, z0):       # im Halter, von oben eingeschoben, Achse entlang w
    return pcyl_w(u, z0, MAG_D, W_SEAT - MAG_POCKET_H, W_SEAT - MAG_POCKET_H + MAG_H)

def filt():
    s = FILTER_SIZE / 2
    return pbox(-s, s, D_FRONT - CAV - FILTER_THK, D_FRONT - CAV, ZA - s, ZA + s)

# ---------- Zusammenstellung ----------
groups = []          # (Name, Form)
anchors = {}         # Positionsnummer -> 3D-Punkt (für Hinweislinien)

def P(u, w, z, k):
    """lokaler Punkt -> global"""
    x, y = u, -w
    a = math.radians(90 * k)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)

groups.append(('halter', H))
anchors[1] = (-POCKET - 1, POCKET + 3, Z_TOP)       # Halter (hinten links oben)
anchors[1] = (BLK, BLK, Z_TOP - 6)

def exploded_side(k, kind, label_base):
    E = {'filter': 14, 'screw': 26, 'board': 40, 'insert': 54, 'cmag': 62, 'carrier': 70}
    car = parts[kind]
    items = []
    items.append(('filter', move(filt(), dy=-E['filter'])))
    hu, hz = HOLES[kind]
    for su in (-1, 1):
        for sz in (-1, 1):
            items.append(('screw', move(screw(su * hu, ZA + sz * hz, D_FRONT - 1.3), dy=-E['screw'])))
            items.append(('insert', move(insert(su * hu, ZA + sz * hz, W_SEAT), dy=-E['insert'])))
    items.append(('board', move(board(kind), dy=-E['board'])))
    for su in (-1, 1):
        items.append(('cmag', move(magnet_w(su * MAG_U, W_SEAT - MAG_H), dy=-E['cmag'])))
    items.append(('carrier', move(car, dy=-E['carrier'])))
    for n, s in items:
        groups.append((n, on_face(s, k)))
    # Achslinien (Montagelinien) der Schrauben und der Lichtachse
    lines = []
    for su in (-1, 1):
        for sz in (-1, 1):
            lines.append((P(su * hu, D_FRONT - 1.3 + E['screw'] - 1, ZA + sz * hz, k),
                          P(su * hu, W_SEAT + E['insert'] + 6.5, ZA + sz * hz, k)))
    lines.append((P(0, D_FRONT - CAV, ZA, k), P(0, D_FRONT + E['board'], ZA, k)))
    for su in (-1, 1):
        lines.append((P(su * MAG_U, W_SEAT, MAG_Z, k), P(su * MAG_U, W_SEAT + E['cmag'], MAG_Z, k)))
    a = {}
    a['filter'] = P(FILTER_SIZE / 2, D_FRONT - CAV + E['filter'] - 0.5, ZA + FILTER_SIZE / 2, k)
    a['screw'] = P(HOLES[kind][0], D_FRONT + E['screw'] - 1.3, ZA + HOLES[kind][1] + 2.2, k)
    a['board'] = P(-BOARD_W[kind] / 2, D_FRONT + E['board'], ZA - BOARD_H / 2 + 3, k)
    a['insert'] = P(-HOLES[kind][0], W_SEAT + E['insert'] + 2, ZA - HOLES[kind][1] - 1.95, k)
    a['cmag'] = P(MAG_U, W_SEAT - MAG_H + E['cmag'] + 1.5, MAG_Z + MAG_D / 2, k)
    a['carrier'] = P(-CAR_U, W_SEAT + E['carrier'] + CAR_T / 2, CAR_TOP - 3, k)
    return lines, a

LED_K, SEN_K = 3, 1                   # LED auf -x (links), Sensor auf -y (rechts) – zum Betrachter
l1, a_led = exploded_side(LED_K, 'led', 0)
l2, a_sen = exploded_side(SEN_K, 'sensor', 0)
axis_lines = l1 + l2
# zusammengebaut auf den Rückseiten: LED auf +x, Blindplatte auf +y
# Halter-Magnete: über ihren Taschen, nach oben herausgezogen (nur für die explodierten Seiten)
hmag = []
for k in (LED_K, SEN_K):
    for su in (-1, 1):
        groups.append(('hmag', on_face(move(magnet_holder(su * MAG_U, MAG_Z), dz=16), k)))
        axis_lines.append((P(su * MAG_U, W_SEAT - MAG_POCKET_H + MAG_H / 2, MAG_Z, k),
                           P(su * MAG_U, W_SEAT - MAG_POCKET_H + MAG_H / 2, MAG_Z + 16, k)))
a_hmag = P(MAG_U + 3, W_SEAT - 1.5, MAG_Z + 16 + 3, SEN_K)

# Adafruit PCA9546 4-Kanal-I2C-Multiplexer (5664): 25,3 x 20,3 mm, 5 liegende JST-SH-Buchsen
HUB_C = (14.0, -58.0, 0.0)
def hub():
    cx, cy, cz = HUB_C
    L, W = 25.3, 20.3
    b = box(cx - L/2, cx + L/2, cy - W/2, cy + W/2, cz, cz + 1.6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = cut(b, cyl((cx + sx * (L/2 - 2.5), cy + sy * (W/2 - 2.5), cz - 1), (0, 0, 1), 1.25, 4))
    b = fuse(b, box(cx - 2.5, cx + 2.5, cy - 2.0, cy + 2.0, cz + 1.6, cz + 2.6))      # PCA9546
    ports = {}
    # vorn (–y): Eingang und Kanal 0, hinten (+y): Kanäle 1–3; Buchsen liegend, Öffnung nach außen
    for name, px, sy in (('in', -6.0, -1), ('ch0', 5.0, -1), ('ch1', -7.5, 1), ('ch2', 0.0, 1), ('ch3', 7.5, 1)):
        y0 = cy + sy * (W/2 - 4.3); y1 = cy + sy * (W/2 + 0.3)
        b = fuse(b, box(cx + px - 3.0, cx + px + 3.0, min(y0, y1), max(y0, y1), cz + 1.6, cz + 4.8))
        ports[name] = ((cx + px, cy + sy * (W/2 + 0.3), cz + 3.2), sy)
    return b, ports
HUB, HUB_PORTS = hub()
groups.append(('hub', HUB))

# ---------- HLR ----------
VIEW = gp_Dir(-0.42, -1.0, 0.62)       # Blick von vorn links oben
up = gp_Dir(0, 0, 1)
# x-Richtung der Bildebene: senkrecht zu VIEW und z
vx = np.cross([0, 0, 1], [VIEW.X(), VIEW.Y(), VIEW.Z()]); vx /= np.linalg.norm(vx)
ax2 = gp_Ax2(gp_Pnt(0, 0, 0), VIEW, gp_Dir(*vx))
proj = HLRAlgo_Projector(ax2)

from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
comp = TopoDS_Compound(); bb = BRep_Builder(); bb.MakeCompound(comp)
for n, s in groups:
    bb.Add(comp, s)

t0 = time.time()
BRepMesh_IncrementalMesh(comp, 0.05, False, 0.25, True)
algo = HLRBRep_PolyAlgo(); algo.Load(comp); algo.Projector(proj); algo.Update()
hl = HLRBRep_PolyHLRToShape(); hl.Update(algo)
print('HLR', round(time.time() - t0, 1), 's')

def edges2d(shape):
    out = []
    if shape is None or shape.IsNull():
        return out
    e = TopExp_Explorer(shape, TopAbs_EDGE)
    while e.More():
        ed = TopoDS.Edge_s(e.Current()) if hasattr(TopoDS, 'Edge_s') else TopoDS.Edge(e.Current())
        c = BRepAdaptor_Curve(ed)
        d = GCPnts_QuasiUniformDeflection(c, 0.01)
        if d.IsDone() and d.NbPoints() > 1:
            out.append(np.array([[d.Value(i).X(), d.Value(i).Y()] for i in range(1, d.NbPoints() + 1)]))
        e.Next()
    return out

vis = edges2d(hl.VCompound()) + edges2d(hl.OutLineVCompound())

def p2(pt):
    from OCP.gp import gp_Pnt2d
    q = gp_Pnt2d()
    proj.Project(gp_Pnt(*pt), q)
    return np.array([q.X(), q.Y()])

# ---------- Zeichnen ----------
fig, axp = plt.subplots(figsize=(8.27, 8.0))
for e in vis:
    axp.plot(e[:, 0], e[:, 1], color='black', lw=0.55, solid_capstyle='round')
for a, b in axis_lines:
    pa, pb = p2(a), p2(b)
    axp.plot([pa[0], pb[0]], [pa[1], pb[1]], color='0.35', lw=0.45, ls=(0, (8, 2, 1.5, 2)))

def bez(p0, p1, p2, p3, n=60):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return (1-t)**3*p0 + 3*(1-t)**2*t*p1 + 3*(1-t)*t**2*p2 + t**3*p3
E_BOARD = 40
cab = []
for k, kind, port in ((LED_K, 'led', 'ch1'), (SEN_K, 'sensor', 'ch3')):
    c0 = P(0, D_FRONT - 1.5 + E_BOARD, ZA + BOARD_H / 2 + 1.5, k)
    c1 = np.array(P(0, D_FRONT - 1.5 + E_BOARD, ZA + BOARD_H / 2 + 22, k)) + np.array([0, -18 if kind == 'sensor' else 0, 0])
    hp, sy = HUB_PORTS[port]
    cab.append(bez(c0, c1, (hp[0], hp[1] + sy * 20, hp[2] + 8), hp))
hp, sy = HUB_PORTS['in']
cab.append(bez(hp, (hp[0], hp[1] - 10, hp[2]), (hp[0] - 2, hp[1] - 18, hp[2]), (hp[0] - 4, hp[1] - 30, hp[2])))
QS = []
for c in cab:
    q = np.array([p2(p) for p in c]); QS.append(q)
    axp.plot(q[:, 0], q[:, 1], color='white', lw=3.2, solid_capstyle='round', zorder=3)
    axp.plot(q[:, 0], q[:, 1], color='black', lw=1.4, solid_capstyle='round', zorder=4)
pend = p2(cab[-1][-1])
d_ = QS[-1][-1] - QS[-1][-6]; d_ = d_ / np.linalg.norm(d_)
axp.annotate('', xy=pend + 4 * d_, xytext=pend, arrowprops=dict(arrowstyle='->', lw=1.0), zorder=4)
axp.text(pend[0] + 4 * d_[0] - 1, pend[1] + 4 * d_[1] - 2, 'zum PyBadge', fontsize=8, family='Liberation Sans', ha='right', va='top')
a_hub = (HUB_C[0] + 12.65, HUB_C[1] - 4, 1.6)
a_cab = cab[1][25]

pts = np.vstack(vis + QS + [pend[None, :] + np.array([[-30, -10]])])
xmin, ymin = pts.min(0); xmax, ymax = pts.max(0)

def balloon(num, anchor, dx, dy):
    p = p2(anchor); q = p + np.array([dx, dy])
    axp.plot([p[0], q[0]], [p[1], q[1]], color='black', lw=0.5)
    axp.plot(*p, marker='o', ms=2.2, color='black')
    axp.add_patch(plt.Circle(q, 3.0, fill=True, fc='white', ec='black', lw=0.7, zorder=5))
    axp.text(q[0], q[1], str(num), ha='center', va='center', fontsize=8.5, zorder=6,
             family='Liberation Sans', weight='bold')

B = [
    (1, (-22, -10, 5.0), 6, -20),
    (2, a_led['carrier'], -8, 16),
    (3, a_led['board'], 6, -24),
    (4, a_sen['board'], 10, -18),
    (5, a_led['filter'], -2, 22),
    (6, a_led['screw'], 2, 20),
    (7, a_sen['insert'], 14, -14),
    (8, a_hmag, 10, 8),
    (8, a_sen['cmag'], 12, 12),
    (9, a_hub, 16, -6),
    (10, a_cab, 12, 10),
]
for n, a, dx, dy in B:
    balloon(n, a, dx, dy)

axp.set_aspect('equal'); axp.axis('off')
TY = ymax + 14
axp.text((xmin + xmax) / 2, TY + 9, 'Universal-Küvettenhalter 10 × 10 mm mit Magnethalterung', ha='center', va='bottom',
         fontsize=12.5, weight='bold', family='Liberation Sans')
axp.text((xmin + xmax) / 2, TY + 2.5, 'für Photometrie, Fluorometrie und Nephelometrie · dargestellt: Photometrie (LED und Sensor AS7343 gegenüber, 180°)',
         ha='center', va='bottom', fontsize=8.5, family='Liberation Sans')
pad = 18
axp.set_xlim(xmin - pad, xmax + pad); axp.set_ylim(ymin - pad, TY + 20)
plt.subplots_adjust(0, 0, 1, 1)
LEG = [('1', 'Halter (Küvettentasche 10 × 10 mm, vier gleiche Seiten)'),
       ('2', 'Träger mit Zunge, Magnettaschen und Gewindeeinsätzen'),
       ('3', 'LED-Platine (IO Rodeo, 25,4 × 20 mm)'),
       ('4', 'Sensorplatine AS7343 (Adafruit, 1,0 × 0,7″)'),
       ('5', 'Filter 10 × 10 mm (LED- und/oder Sensorseite)'),
       ('6', 'Linsenkopfschraube ISO 7380 M2,5 × 6'),
       ('7', 'Einschmelzmutter M2,5 × 5,7 (ruthex)'),
       ('8', 'Neodym-Magnet 6 × 3 mm (Halter: N außen, Träger: S innen)'),
       ('9', 'I²C-Multiplexer PCA9546, 4 Kanäle (Adafruit 5664)'),
       ('10', 'STEMMA-QT/Qwiic-Kabel (JST SH 4-polig), je Platine ein Kanal')]
y0 = ymin - 14
import os
NOLEG = os.environ.get('NOLEG') == '1'
if NOLEG: LEG = []
for i, (n, t) in enumerate(LEG):
    col, row = i % 2, i // 2
    x = xmin + col * (xmax - xmin) * 0.52
    y = y0 - row * 7.5
    axp.add_patch(plt.Circle((x + 2.4, y), 2.4, fill=False, ec='black', lw=0.6))
    axp.text(x + 2.4, y, n, ha='center', va='center', fontsize=7.5, weight='bold', family='Liberation Sans')
    axp.text(x + 6.5, y, t, ha='left', va='center', fontsize=7.5, family='Liberation Sans')
axp.set_ylim((y0 - 4 * 7.5 - 6) if not NOLEG else ymin - 14, TY + 20)
for ext in ('svg', 'pdf', 'png'):
    plt.savefig(f"{os.environ.get('OUT','explosion')}.{ext}", dpi=300 if ext == 'png' else None, bbox_inches='tight', pad_inches=0.1)
print('fertig')
