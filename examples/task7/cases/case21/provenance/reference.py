"""Reference solid for x1_valve_body: a flanged three-way (tee) valve body.

Origin at the centre of the spherical body, where the run axis (X) and the
branch axis (Z) cross. +X along the run, +Z along the branch, +Y towards the
side gauge port; the mounting pad is on the -Z side. Millimetres.
"""
import math
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
BODY_R = 60.0                     # spherical body, diameter 120
NECK_R = 30.0                     # run and branch necks, OD 60
FLANGE_R, FLANGE_T = 75.0, 18.0   # flanges OD 150, thickness 18
FACE = 125.0                      # flange front faces at x = +-125 and z = 125
RF_R, RF_H = 44.0, 3.0            # raised faces OD 88, 3 high
BC_R, BOLT_R = 55.0, 9.0          # bolt circle dia 110, bolt holes dia 18
RUN_BORE_R = 20.0                 # run bore dia 40
BRANCH_BORE_R = 16.0              # branch bore dia 32
PORT_BOSS_R, PORT_FACE = 15.0, 80.0   # side port boss dia 30, face at y = 80
PORT_HOLE_R = 6.0                 # side port hole dia 12
STEM_R = 25.0                     # mounting stem dia 50
PAD_X, PAD_Y = 110.0, 80.0        # mounting pad outline
PAD_TOP, PAD_BOT = -80.0, -95.0   # mounting pad top / bottom
PAD_CORNER_R = 15.0               # pad vertical corner rounding
PAD_HOLE_X, PAD_HOLE_Y = 40.0, 25.0   # pad hole centres (+-40, +-25)
PAD_HOLE_R = 5.5                  # pad holes dia 11
CBORE_R, CBORE_D = 10.0, 3.0      # pad hole counterbores dia 20, 3 deep (from pad top)
NECK_FILLET = 5.0                 # neck-to-flange-back fillets
RIM_CH = 2.0                      # chamfer on the outer edge of each flange front face
RIB_T, RIB_FOOT, RIB_APEX = 10.0, 35.0, -10.0   # stem ribs: thickness, foot radius, apex z
BORE_CH = 2.0                     # port bore entrance chamfers

BACK = FACE - FLANGE_T            # flange back faces at 107
TIP = FACE + RF_H                 # raised-face tops at 128
B = BC_R * math.cos(math.radians(45))  # 38.891: bolt hole offsets at 45 deg


def cyl(r, h, pnt, d):
    return cq.Workplane().add(cq.Solid.makeCylinder(r, h, cq.Vector(*pnt), cq.Vector(*d)))


# ------------------------------------------------------------------- bosses --
body = cq.Workplane().add(cq.Solid.makeSphere(BODY_R, angleDegrees1=-90, angleDegrees2=90))

run_neck = cyl(NECK_R, 2 * FACE, (-FACE, 0, 0), (1, 0, 0))
run_flange_p = cyl(FLANGE_R, FLANGE_T, (BACK, 0, 0), (1, 0, 0))
run_flange_n = cyl(FLANGE_R, FLANGE_T, (-FACE, 0, 0), (1, 0, 0))
run_rf_p = cyl(RF_R, RF_H, (FACE, 0, 0), (1, 0, 0))
run_rf_n = cyl(RF_R, RF_H, (-TIP, 0, 0), (1, 0, 0))

branch_neck = cyl(NECK_R, FACE, (0, 0, 0), (0, 0, 1))
branch_flange = cyl(FLANGE_R, FLANGE_T, (0, 0, BACK), (0, 0, 1))
branch_rf = cyl(RF_R, RF_H, (0, 0, FACE), (0, 0, 1))

port_boss = cyl(PORT_BOSS_R, PORT_FACE, (0, 0, 0), (0, 1, 0))

stem = cyl(STEM_R, -PAD_TOP, (0, 0, PAD_TOP), (0, 0, 1))
pad = (cq.Workplane("XY").workplane(offset=PAD_BOT)
       .rect(PAD_X, PAD_Y).extrude(PAD_TOP - PAD_BOT)
       .edges("|Z").fillet(PAD_CORNER_R))

# four ribs between the stem and the pad top, in the planes y = 0 (+-X) and x = 0 (+-Y)
ribs = []
for sgn in (-1, 1):
    tri = [(0, PAD_TOP), (sgn * RIB_FOOT, PAD_TOP), (0, RIB_APEX)]
    # XZ plane: local (u, v) -> (x, z), extruded along Y from y = -5 to 5
    ribs.append(cq.Workplane(cq.Plane(origin=(0, RIB_T / 2, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))
                .polyline(tri).close().extrude(RIB_T))
    # YZ plane: local (u, v) -> (y, z), extruded along X from x = -5 to 5
    ribs.append(cq.Workplane(cq.Plane(origin=(-RIB_T / 2, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)))
                .polyline(tri).close().extrude(RIB_T))

part = body
for s in (run_neck, run_flange_p, run_flange_n, run_rf_p, run_rf_n,
          branch_neck, branch_flange, branch_rf, port_boss, stem, pad, *ribs):
    part = part.union(s)


# fillets where each neck meets the back face of its flange (circles r = 30)
def _is_neck_flange_edge(e):
    if e.geomType() != "CIRCLE" or abs(e.radius() - NECK_R) > 1e-6:
        return False
    c = e.Center()
    on_run = abs(abs(c.x) - BACK) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6
    on_branch = abs(c.z - BACK) < 1e-6 and abs(c.x) < 1e-6 and abs(c.y) < 1e-6
    return on_run or on_branch


fillet_edges = [e for e in part.edges().vals() if _is_neck_flange_edge(e)]
assert len(fillet_edges) == 3, len(fillet_edges)
part = part.newObject(fillet_edges).fillet(NECK_FILLET)


# chamfers on the outer circular edge of each flange front face (r = 75)
def _is_flange_rim(e):
    if e.geomType() != "CIRCLE" or abs(e.radius() - FLANGE_R) > 1e-6:
        return False
    c = e.Center()
    on_run = abs(abs(c.x) - FACE) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6
    on_branch = abs(c.z - FACE) < 1e-6 and abs(c.x) < 1e-6 and abs(c.y) < 1e-6
    return on_run or on_branch


rim_edges = [e for e in part.edges().vals() if _is_flange_rim(e)]
assert len(rim_edges) == 3, len(rim_edges)
part = part.newObject(rim_edges).chamfer(RIM_CH)

# ------------------------------------------------------------------- bores --
part = part.cut(cyl(RUN_BORE_R, 2 * TIP + 2, (-TIP - 1, 0, 0), (1, 0, 0)))
part = part.cut(cyl(BRANCH_BORE_R, TIP + 1, (0, 0, 0), (0, 0, 1)))
part = part.cut(cyl(PORT_HOLE_R, PORT_FACE + 1, (0, 0, 0), (0, 1, 0)))

# --------------------------------------------------------------- bolt holes --
for sy in (-1, 1):
    for sz in (-1, 1):
        # run flanges: holes along X at (y, z) = (+-B, +-B)
        part = part.cut(cyl(BOLT_R, FLANGE_T + 2, (BACK - 1, sy * B, sz * B), (1, 0, 0)))
        part = part.cut(cyl(BOLT_R, FLANGE_T + 2, (-FACE - 1, sy * B, sz * B), (1, 0, 0)))
for sx in (-1, 1):
    for sy in (-1, 1):
        # branch flange: holes along Z at (x, y) = (+-B, +-B)
        part = part.cut(cyl(BOLT_R, FLANGE_T + 2, (sx * B, sy * B, BACK - 1), (0, 0, 1)))

# ---------------------------------------------------------- pad holes --
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * PAD_HOLE_X, sy * PAD_HOLE_Y
        part = part.cut(cyl(PAD_HOLE_R, PAD_TOP - PAD_BOT + 2, (x, y, PAD_BOT - 1), (0, 0, 1)))
        part = part.cut(cyl(CBORE_R, CBORE_D + 1, (x, y, PAD_TOP - CBORE_D), (0, 0, 1)))


# ------------------------------------------- chamfers on the port bore entrances --
def _is_port_entrance(e):
    if e.geomType() != "CIRCLE":
        return False
    c, r = e.Center(), e.radius()
    run = abs(abs(c.x) - TIP) < 1e-6 and abs(r - RUN_BORE_R) < 1e-6
    branch = abs(c.z - TIP) < 1e-6 and abs(r - BRANCH_BORE_R) < 1e-6
    return run or branch


ch_edges = [e for e in part.edges().vals() if _is_port_entrance(e)]
assert len(ch_edges) == 3, len(ch_edges)
part = part.newObject(ch_edges).chamfer(BORE_CH)

result = part

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    solid = result.val()
    assert solid.isValid()
    assert len(result.solids().vals()) == 1
    cq.exporters.export(result, str(here / "reference.step"))
    bb = solid.BoundingBox()
    print("bolt offset", round(B, 3))
    print("volume", round(solid.Volume(), 1))
    print("bbox", (round(bb.xmin, 3), round(bb.ymin, 3), round(bb.zmin, 3)),
          (round(bb.xmax, 3), round(bb.ymax, 3), round(bb.zmax, 3)))
    print("faces", len(result.faces().vals()), "edges", len(result.edges().vals()))
