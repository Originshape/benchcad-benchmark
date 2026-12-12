"""Reference solid for x2_impeller: closed centrifugal pump impeller.

Frame: Z is the axis of rotation, origin at the centre of the rear face of the back
plate, +Z toward the shroud and eye (suction side), +X through the keyway centre,
right-handed. Polar angles are measured from +X toward +Y.
"""
import math
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
R_OUT = 80.0                    # back plate, blade tips and shroud outer radius
BP_Z = (0.0, 6.0)               # back plate
HUB_R, HUB_Z0 = 25.0, -30.0     # hub boss on the rear side, z from -30 to 0
HUB_FILLET = 3.0                # hub boss / back plate rear face
HUB_CHAMFER = 2.0               # hub boss free end, outer edge
NOSE_R, NOSE_TOP = 20.0, 16.0   # hub nose on the front side, z from 6 to 16
NOSE_CHAMFER = 2.0
BORE_R = 12.5
KEY_W, KEY_DEPTH = 8.0, 3.3     # keyway centred on +X; floor at x = 12.5 + 3.3
SET_D, SET_Z = 6.8, -15.0       # radial set-screw hole along +X, into the keyway
N = 7                           # blades, balancing holes, pump-out vanes
BL_R1, BL_SWEEP = 30.0, 30.0    # mid-line from (30, th_k) through (80, th_k - 30 deg)
BL_T = 4.0
BL_Z = (6.0, 26.0)
SH_Z = (26.0, 32.0)             # shroud
EYE_R = 40.0
NECK_R, NECK_TOP = 46.0, 44.0   # eye neck: tube r 40..46, z 32..44
NECK_FILLET = 3.0               # neck outer cylinder / shroud front face
NECK_CHAMFER = 2.0              # neck inner top edge
RIM_FILLET = 3.0                # shroud front face / rim
BAL_R, BAL_D, BAL_PHI = 36.0, 8.0, 16.68   # balancing holes at (36, th_k + 16.68 deg)
VANE_W, VANE_H = 5.0, 4.0       # pump-out vanes on the rear face, z from -4 to 0
VANE_R = (32.0, 76.0)

Z_AX = cq.Vector(0, 0, 1)


def near(a, b, tol=1e-4):
    return abs(a - b) < tol


def circle_edges(shape, r, z):
    return [e for e in shape.Edges() if e.geomType() == "CIRCLE"
            and near(e.radius(), r) and near(e.Center().z, z)
            and near(e.Center().x, 0) and near(e.Center().y, 0)]


def cyl(r, z0, z1):
    return cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(0, 0, z0), Z_AX)


def prism(pts_xy, z0, z1):
    face = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in pts_xy], close=True))
    return cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0))


def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


# ------------------------------------------------- back plate, hub and nose ---
core = cyl(R_OUT, *BP_Z).fuse(cyl(HUB_R, HUB_Z0, 0.0)).fuse(cyl(NOSE_R, BP_Z[1], NOSE_TOP)).clean()
core = core.fillet(HUB_FILLET, circle_edges(core, HUB_R, 0.0))
core = core.chamfer(HUB_CHAMFER, None, circle_edges(core, HUB_R, HUB_Z0))
core = core.chamfer(NOSE_CHAMFER, None, circle_edges(core, NOSE_R, NOSE_TOP))

# ------------------------------------------------------- shroud and eye neck ---
shroud = cyl(R_OUT, *SH_Z).fuse(cyl(NECK_R, SH_Z[1], NECK_TOP)).cut(cyl(EYE_R, SH_Z[0] - 1, NECK_TOP + 1)).clean()
shroud = shroud.fillet(NECK_FILLET, circle_edges(shroud, NECK_R, SH_Z[1]))
shroud = shroud.fillet(RIM_FILLET, circle_edges(shroud, R_OUT, SH_Z[1]))
shroud = shroud.chamfer(NECK_CHAMFER, None, circle_edges(shroud, EYE_R, NECK_TOP))

body = core.fuse(shroud).clean()

# ------------------------------------------------------------------ blades ---
tip_cyl = cyl(R_OUT, *BL_Z)
for k in range(N):
    th = k * 360.0 / N
    p1 = polar(BL_R1, th)
    q = polar(R_OUT, th - BL_SWEEP)
    ux, uy = q[0] - p1[0], q[1] - p1[1]
    length = math.hypot(ux, uy)
    ux, uy = ux / length, uy / length
    nx, ny = -uy, ux
    h = BL_T / 2
    far = length + 10.0                      # run past the rim, then trim at r = 80
    pts = [(p1[0] + h * nx, p1[1] + h * ny),
           (p1[0] - h * nx, p1[1] - h * ny),
           (p1[0] + far * ux - h * nx, p1[1] + far * uy - h * ny),
           (p1[0] + far * ux + h * nx, p1[1] + far * uy + h * ny)]
    blade = prism(pts, *BL_Z).intersect(tip_cyl)
    body = body.fuse(blade)
body = body.clean()

# ------------------------------------------------- bore, keyway, set screw ---
bore = cyl(BORE_R, HUB_Z0 - 1, NOSE_TOP + 1)
key = cq.Solid.makeBox(BORE_R + KEY_DEPTH, KEY_W, NOSE_TOP - HUB_Z0 + 2,
                       cq.Vector(0, -KEY_W / 2, HUB_Z0 - 1))
setscrew = cq.Solid.makeCylinder(SET_D / 2, HUB_R + 5, cq.Vector(0, 0, SET_Z), cq.Vector(1, 0, 0))
body = body.cut(bore).cut(key).cut(setscrew)

# ------------------------------------------------------- balancing holes ---
for k in range(N):
    x, y = polar(BAL_R, k * 360.0 / N + BAL_PHI)
    body = body.cut(cq.Solid.makeCylinder(BAL_D / 2, BP_Z[1] - BP_Z[0] + 2,
                                          cq.Vector(x, y, BP_Z[0] - 1), Z_AX))

# -------------------------------------------------------- pump-out vanes ---
for k in range(N):
    th = math.radians(k * 360.0 / N)
    ex, ey = math.cos(th), math.sin(th)
    px, py = -ey, ex
    w = VANE_W / 2
    pts = [(VANE_R[0] * ex + w * px, VANE_R[0] * ey + w * py),
           (VANE_R[0] * ex - w * px, VANE_R[0] * ey - w * py),
           (VANE_R[1] * ex - w * px, VANE_R[1] * ey - w * py),
           (VANE_R[1] * ex + w * px, VANE_R[1] * ey + w * py)]
    body = body.fuse(prism(pts, -VANE_H, 0.0))
body = body.clean()

result = cq.Workplane("XY").newObject([body])


if __name__ == "__main__":
    solid = result.val()
    assert solid.isValid()
    assert len(result.solids().vals()) == 1
    out = Path(__file__).with_name("reference.step")
    cq.exporters.export(result, str(out))
    bb = solid.BoundingBox()
    print("volume", round(solid.Volume(), 3))
    print("bbox", (round(bb.xmin, 3), round(bb.ymin, 3), round(bb.zmin, 3)),
          (round(bb.xmax, 3), round(bb.ymax, 3), round(bb.zmax, 3)),
          "size", (round(bb.xlen, 3), round(bb.ylen, 3), round(bb.zlen, 3)))
    print("faces", len(solid.Faces()), "edges", len(solid.Edges()))
    print("valid", solid.isValid(), "solids", len(result.solids().vals()))
