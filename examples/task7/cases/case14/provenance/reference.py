"""Reference solid for h2_motor_bracket: L-shaped NEMA 23 motor mounting bracket.

Frame: origin at the middle of the outer corner line of the L (base bottom z = 0
meets upright back face y = 0); +X along that line, +Y from the upright toward the
free end of the base plate, +Z up.
"""
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
BASE_W, BASE_L, BASE_T = 120.0, 75.0, 8.0      # base plate: X width, Y length, Z thickness
UP_W, UP_T, UP_H = 80.0, 6.0, 90.0             # upright: X width, Y thickness, Z height (from z = 0)
MOTOR_Z = 50.0                                 # motor axis: x = 0, z = 50, parallel to Y
PILOT_D = 38.5
PILOT_CHAMFER = 1.5                            # 45 deg, on the inner face (y = 6)
BOLT_D = 5.2
BOLT_SQ = 47.14                                # bolt square side, centred on the pilot
R_INSIDE = 6.0                                 # inside corner fillet
R_UP_CORNER = 10.0                             # upright top corners
R_BASE_CORNER = 10.0                           # base plate corners
GUSSET_T = 6.0                                 # gussets flush with the upright side faces
GUSSET_LEG = 50.0                              # both legs, from the inside corner line (y = 6, z = 8)
SLOT_W = 6.6
SLOT_X = 50.0                                  # slot centre lines at x = +-50
SLOT_ARCS = [(15.0, 27.0), (48.0, 60.0)]       # y of the two end-arc centres, per slot
CB_W = 11.0                                    # slot counterbore width (same arc centres)
CB_DEPTH = 4.0                                 # from the top face z = 8: floor at z = 4
WIN_X = 20.0                                   # relief window: x in [-20, 20]
WIN_Y = (25.0, 60.0)                           #                y in [25, 60]
WIN_R = 5.0                                    # window corner radius

EPS = 1e-6


def near(a, b, tol=1e-4):
    return abs(a - b) < tol


def edges_where(shape, pred):
    return [e for e in shape.Edges() if pred(e)]


def is_line_along(e, axis):
    if e.geomType() != "LINE":
        return False
    d = e.endPoint() - e.startPoint()
    comps = {"X": abs(d.x), "Y": abs(d.y), "Z": abs(d.z)}
    return comps[axis] > 1e-6 and all(v < 1e-6 for k, v in comps.items() if k != axis)


# ------------------------------------------------------------------ plates ---
base = cq.Solid.makeBox(BASE_W, BASE_L, BASE_T, cq.Vector(-BASE_W / 2, 0, 0))
upright = cq.Solid.makeBox(UP_W, UP_T, UP_H, cq.Vector(-UP_W / 2, 0, 0))
body = base.fuse(upright).clean()

# inside corner (concave edge y = 6, z = 8, x in [-40, 40])
inside = edges_where(body, lambda e: is_line_along(e, "X")
                     and near(e.Center().y, UP_T) and near(e.Center().z, BASE_T))
assert len(inside) == 1, inside
body = body.fillet(R_INSIDE, inside)

# upright top corners: edges parallel to Y at x = +-40, z = 90
top_corners = edges_where(body, lambda e: is_line_along(e, "Y")
                          and near(abs(e.Center().x), UP_W / 2) and near(e.Center().z, UP_H))
assert len(top_corners) == 2, top_corners
body = body.fillet(R_UP_CORNER, top_corners)

# base plate corners: edges parallel to Z at x = +-60, y = 0 and y = 75
base_corners = edges_where(body, lambda e: is_line_along(e, "Z")
                           and near(abs(e.Center().x), BASE_W / 2)
                           and (near(e.Center().y, 0.0) or near(e.Center().y, BASE_L)))
assert len(base_corners) == 4, base_corners
body = body.fillet(R_BASE_CORNER, base_corners)

# ----------------------------------------------------------------- gussets ---
# right triangle in the YZ plane: (y, z) = (6, 8), (56, 8), (6, 58)
tri = [(UP_T, BASE_T), (UP_T + GUSSET_LEG, BASE_T), (UP_T, BASE_T + GUSSET_LEG)]
for x0 in (UP_W / 2 - GUSSET_T, -UP_W / 2):
    pts = [cq.Vector(x0, y, z) for y, z in tri]
    face = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    gusset = cq.Solid.extrudeLinear(face, cq.Vector(GUSSET_T, 0, 0))
    body = body.fuse(gusset).clean()

# ------------------------------------------------------- holes in the upright ---
Y_AX = cq.Vector(0, 1, 0)
pilot = cq.Solid.makeCylinder(PILOT_D / 2, UP_T + 2, cq.Vector(0, -1, MOTOR_Z), Y_AX)
body = body.cut(pilot)
pilot_edge = edges_where(body, lambda e: e.geomType() == "CIRCLE"
                         and near(e.radius(), PILOT_D / 2) and near(e.Center().y, UP_T))
assert len(pilot_edge) == 1, pilot_edge
body = body.chamfer(PILOT_CHAMFER, None, pilot_edge)

h = BOLT_SQ / 2
for sx in (-1, 1):
    for sz in (-1, 1):
        bolt = cq.Solid.makeCylinder(BOLT_D / 2, UP_T + 2,
                                     cq.Vector(sx * h, -1, MOTOR_Z + sz * h), Y_AX)
        body = body.cut(bolt)

# ------------------------------------------------------- cuts in the base plate ---
Z_AX = cq.Vector(0, 0, 1)
def slot_solid(x, y1, y2, width, z0, z1):
    s = cq.Solid.makeBox(width, y2 - y1, z1 - z0, cq.Vector(x - width / 2, y1, z0))
    for yc in (y1, y2):
        s = s.fuse(cq.Solid.makeCylinder(width / 2, z1 - z0, cq.Vector(x, yc, z0), Z_AX))
    return s.clean()


for sx in (-1, 1):
    for y1, y2 in SLOT_ARCS:
        x = sx * SLOT_X
        body = body.cut(slot_solid(x, y1, y2, SLOT_W, -1, BASE_T + 1))
        body = body.cut(slot_solid(x, y1, y2, CB_W, BASE_T - CB_DEPTH, BASE_T + 1))

win = cq.Solid.makeBox(2 * WIN_X, WIN_Y[1] - WIN_Y[0], BASE_T + 2, cq.Vector(-WIN_X, WIN_Y[0], -1))
win = win.fillet(WIN_R, edges_where(win, lambda e: is_line_along(e, "Z")))
body = body.cut(win).clean()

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
