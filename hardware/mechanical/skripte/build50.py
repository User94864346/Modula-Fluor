import sys; sys.path.insert(0,'.')
from cadlib import *
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
L_KUEVETTE = float(sys.argv[1]) if len(sys.argv) > 1 else 54.0   # Außenmaß der Küvette in Lichtrichtung (mm)
SPIEL = 0.1                                                         # wie beim Original (12,6 für 12,5)
D = L_KUEVETTE + SPIEL - 12.6
P = load('ThroughHoleLedPocket.step')
A = common(P, box(-40, 40, -40, 0, -1, 50))
B = common(P, box(-40, 40, 0, 40, -1, 50))
faces = []
e = TopExp_Explorer(A, TopAbs_FACE)
while e.More():
    f = TopoDS.Face_s(e.Current()) if hasattr(TopoDS,'Face_s') else TopoDS.Face(e.Current())
    s = BRepAdaptor_Surface(f)
    if s.GetType() == GeomAbs_Plane:
        pl = s.Plane(); n = pl.Axis().Direction(); o = pl.Location()
        if abs(abs(n.Y()) - 1) < 1e-9 and abs(o.Y()) < 1e-6:
            faces.append(f)
    e.Next()
print('Schnittflächen bei y=0:', len(faces))
R = fuse(A, move(B, dy=D))
for f in faces:
    R = fuse(R, prism(f, (0, D, 0)))
R = clean(R); info(R, f'50-mm-Halter (Küvette {L_KUEVETTE} mm, Tasche {L_KUEVETTE+SPIEL:.1f} x 12,6 mm)')
save(R, 'Kuevettenhalter_50mm_Absorbanz.step', 'Kuevettenhalter_50mm_Absorbanz')
