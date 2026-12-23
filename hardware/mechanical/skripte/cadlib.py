from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir, gp_Trsf, gp_Vec, gp_Ax1
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.Interface import Interface_Static
import math

def load(p):
    r = STEPControl_Reader(); r.ReadFile(p); r.TransferRoots(); return r.OneShape()

def save(s, p, name='Part'):
    Interface_Static.SetCVal_s('write.step.schema', 'AP214')
    Interface_Static.SetCVal_s('write.step.product.name', name)
    w = STEPControl_Writer(); w.Transfer(s, STEPControl_AsIs); return w.Write(p)

def box(x0, x1, y0, y1, z0, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), x1 - x0, y1 - y0, z1 - z0).Shape()

def cyl(p, d, r, h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*p), gp_Dir(*d)), r, h).Shape()

def _op(cls, a, b):
    o = cls(a, b); o.Build(); assert o.IsDone(); return o.Shape()
common = lambda a, b: _op(BRepAlgoAPI_Common, a, b)
cut = lambda a, b: _op(BRepAlgoAPI_Cut, a, b)
fuse = lambda a, b: _op(BRepAlgoAPI_Fuse, a, b)

def clean(s):
    u = ShapeUpgrade_UnifySameDomain(s, True, True, True); u.Build(); return u.Shape()

def move(s, dx=0, dy=0, dz=0):
    t = gp_Trsf(); t.SetTranslation(gp_Vec(dx, dy, dz)); return BRepBuilderAPI_Transform(s, t, True).Shape()

def rotz(s, deg):
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), math.radians(deg))
    return BRepBuilderAPI_Transform(s, t, True).Shape()

def prism(face, v):
    return BRepPrimAPI_MakePrism(face, gp_Vec(*v)).Shape()

def info(s, label=''):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); m, M = b.CornerMin(), b.CornerMax()
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    print(f'{label}: X {m.X():.2f}..{M.X():.2f}  Y {m.Y():.2f}..{M.Y():.2f}  Z {m.Z():.2f}..{M.Z():.2f}  '
          f'Vol {g.Mass():.0f} mm³  gültig={BRepCheck_Analyzer(s).IsValid()}')
