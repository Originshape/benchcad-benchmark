"""Reference solid for h1_pillow_block: a cast pillow-block bearing housing.

Origin at the centre of the base's bottom plane; +X along the base length,
+Y along the bore axis, +Z up. Millimetres.
"""
import math
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
BASE_L, BASE_W, BASE_T = 180.0, 50.0, 20.0      # base plate (X, Y, Z)
BASE_CORNER_CH = 6.0                            # chamfer on the 4 vertical base corners
RELIEF_L, RELIEF_D = 80.0, 4.0                  # underside relief channel (X length, depth)
SLOT_X, SLOT_LEN, SLOT_W = 70.0, 24.0, 14.0     # slot centres x = +-70, overall length, width
AXIS_Z = 65.0                                   # bore axis height
HOUSING_R, HOUSING_LEN = 40.0, 60.0             # housing outer radius, length along Y
WEB_FOOT_X, WEB_W = 50.0, 50.0                  # web foot points (+-50, 20), web width in Y
BORE_D = 47.0
GROOVE_D, GROOVE_IN, GROOVE_W = 56.0, 4.0, 5.0  # seal grooves: dia, start depth from end face, width
BORE_CH = 2.0                                   # chamfer on the bore entrance edges
HOUSING_CH = 2.0                                # chamfer on the housing's outer end edges
BOSS_D, BOSS_TOP = 22.0, 110.0                  # spot-face boss
GREASE_D = 6.0

HL = HOUSING_LEN / 2


def tangent_point(px, pz, cx, cz, r):
    """Outer tangent point (larger x for px > 0) from P to the circle (C, r)."""
    dx, dz = px - cx, pz - cz
    d = math.hypot(dx, dz)
    phi = math.atan2(dz, dx)
    a = math.acos(r / d)
    t = phi + a
    return cx + r * math.cos(t), cz + r * math.sin(t)


def cyl(r, h, pnt, d):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, h, cq.Vector(*pnt), cq.Vector(*d)))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().add(
        cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0)))


# base plate with its four vertical corner edges chamfered
base = box(-BASE_L / 2, BASE_L / 2, -BASE_W / 2, BASE_W / 2, 0, BASE_T)
base = base.edges("|Z").chamfer(BASE_CORNER_CH)

# housing cylinder, axis along Y at (x=0, z=AXIS_Z)
housing = cyl(HOUSING_R, HOUSING_LEN, (0, -HL, AXIS_Z), (0, 1, 0))

# web: quadrilateral between the foot points and the outer tangent points
tx, tz = tangent_point(WEB_FOOT_X, BASE_T, 0.0, AXIS_Z, HOUSING_R)
web_pts = [(-WEB_FOOT_X, BASE_T), (WEB_FOOT_X, BASE_T), (tx, tz), (-tx, tz)]
web = (cq.Workplane(cq.Plane(origin=(0, WEB_W / 2, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))
       .polyline(web_pts).close().extrude(WEB_W))

# spot-face boss: vertical cylinder from the axis height up to its flat top
boss = cyl(BOSS_D / 2, BOSS_TOP - AXIS_Z, (0, 0, AXIS_Z), (0, 0, 1))

part = base.union(web).union(housing).union(boss)

# underside relief channel across the full width
part = part.cut(box(-RELIEF_L / 2, RELIEF_L / 2, -BASE_W, BASE_W, -1, RELIEF_D))

# two slotted mounting holes, elongated along X
for sx in (-SLOT_X, SLOT_X):
    c = (SLOT_LEN - SLOT_W) / 2  # half distance between the end-arc centres
    slot = (box(sx - c, sx + c, -SLOT_W / 2, SLOT_W / 2, -1, BASE_T + 1)
            .union(cyl(SLOT_W / 2, BASE_T + 2, (sx - c, 0, -1), (0, 0, 1)))
            .union(cyl(SLOT_W / 2, BASE_T + 2, (sx + c, 0, -1), (0, 0, 1))))
    part = part.cut(slot)

# bore along Y
part = part.cut(cyl(BORE_D / 2, HOUSING_LEN + 2, (0, -HL - 1, AXIS_Z), (0, 1, 0)))

# seal grooves: from GROOVE_IN to GROOVE_IN + GROOVE_W inside each end face
part = part.cut(cyl(GROOVE_D / 2, GROOVE_W, (0, HL - GROOVE_IN - GROOVE_W, AXIS_Z), (0, 1, 0)))
part = part.cut(cyl(GROOVE_D / 2, GROOVE_W, (0, -HL + GROOVE_IN, AXIS_Z), (0, 1, 0)))

# grease hole: from the boss top down to the bore axis
part = part.cut(cyl(GREASE_D / 2, BOSS_TOP - AXIS_Z + 1, (0, 0, AXIS_Z), (0, 0, 1)))


# chamfer the two bore entrance edges (circles of the bore diameter on y = +-HL)
def _is_bore_entrance(e):
    if e.geomType() != "CIRCLE":
        return False
    c = e.Center()
    return abs(abs(c.y) - HL) < 1e-6 and abs(e.radius() - BORE_D / 2) < 1e-6


bore_edges = [e for e in part.edges().vals() if _is_bore_entrance(e)]
assert len(bore_edges) == 2, len(bore_edges)
part = part.newObject(bore_edges).chamfer(BORE_CH)


# chamfer the two outer circular edges of the housing end faces (radius 40 on y = +-HL)
def _is_housing_rim(e):
    if e.geomType() != "CIRCLE":
        return False
    c = e.Center()
    return abs(abs(c.y) - HL) < 1e-6 and abs(e.radius() - HOUSING_R) < 1e-6


rim_edges = [e for e in part.edges().vals() if _is_housing_rim(e)]
assert len(rim_edges) == 2, len(rim_edges)
part = part.newObject(rim_edges).chamfer(HOUSING_CH)

result = part

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    solid = result.val()
    assert solid.isValid()
    assert len(result.solids().vals()) == 1
    cq.exporters.export(result, str(here / "reference.step"))
    bb = solid.BoundingBox()
    print("tangent point", round(tx, 3), round(tz, 3),
          "angle", round(math.degrees(math.atan2(tz - AXIS_Z, tx)), 3))
    print("volume", round(solid.Volume(), 1))
    print("bbox", (round(bb.xmin, 3), round(bb.ymin, 3), round(bb.zmin, 3)),
          (round(bb.xmax, 3), round(bb.ymax, 3), round(bb.zmax, 3)))
    print("faces", len(result.faces().vals()), "edges", len(result.edges().vals()))
