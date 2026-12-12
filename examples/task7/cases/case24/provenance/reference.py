"""x4_conrod_ibeam: one-piece engine connecting rod with an I-section shank.

Frame: origin at the big-end bore centre on the rod's mid-plane; +X along the
rod axis toward the small end; +Z normal to the rod plane (the face with the
bolt counterbores); +Y = Z x X (the side the squirt hole points to).
"""
import math
from pathlib import Path

import cadquery as cq

# ---- parameters (mm) -------------------------------------------------------
L = 150.0            # centre distance big end -> small end
R1 = 34.0            # big-end eye outer radius (OD 68)
R2 = 18.0            # small-end eye outer radius (OD 36)
T_BIG = 26.0         # big-end eye thickness (z = +-13)
T_SMALL = 24.0       # small-end eye thickness (z = +-12)
T_SHANK = 18.0       # shank thickness (z = +-9)
D_BIG_BORE = 48.0
D_SMALL_BORE = 22.0
WALL = 6.0           # I-section flange width (pocket inset from the side faces)
RP1 = 40.0           # pocket end arc radius about the big-end centre
RP2 = 24.0           # pocket end arc radius about the small-end centre
POCKET_DEPTH = 5.0   # from each shank face (floor at z = +-4)
POCKET_CORNER_R = 6.0  # plan-view radius at the pocket's four corners
POCKET_FLOOR_R = 3.0   # round between pocket floor and pocket side walls
BOSS_X, BOSS_Y, BOSS_R = -10.0, 40.0, 10.0   # bolt bosses at (-10, +-40), OD 20
BOLT_D = 9.0
CB_D, CB_DEPTH = 14.0, 3.0                   # counterbores on the +Z face
BOSS_FILLET = 3.0
PAD_X0, PAD_X1, PAD_HALF_Y = -42.0, -30.0, 14.0   # balance pad, z = +-9
CH_BIG = 2.0         # 45 deg chamfer, big-end bore edges
CH_SMALL = 2.0       # 45 deg chamfer, small-end bore edges
GROOVE_D, GROOVE_W = 54.0, 5.0               # oil groove in the big-end bore
SQUIRT_D, SQUIRT_ANG = 4.0, 45.0             # squirt hole, in z = 0, 45 deg from +X to +Y
OIL_D = 5.0          # small-end oil hole along +X

# ---- tangent geometry --------------------------------------------------------
s = (R1 - R2) / L
c = math.sqrt(1.0 - s * s)
n_up = (s, c)                                 # unit normal of the upper tangent line
T1u = (R1 * s, R1 * c)                        # tangent point on big circle (upper)
T2u = (L + R2 * s, R2 * c)                    # tangent point on small circle (upper)
T1d = (T1u[0], -T1u[1])
T2d = (T2u[0], -T2u[1])

# ---- shank: outline (two circles + external tangents) ----------------------
# The outline's circular parts lie inside the (thicker) eye hubs, so the union
# below equals the full outline extruded to T_SHANK; building only the part
# between the tangent points avoids coincident cylinder faces.
shank = (
    cq.Workplane("XY").workplane(offset=-T_SHANK / 2)
    .polyline([T1u, T2u, T2d, T1d]).close()
    .extrude(T_SHANK)
)

big_hub = cq.Workplane("XY").workplane(offset=-T_BIG / 2).circle(R1).extrude(T_BIG)
small_hub = (cq.Workplane("XY").workplane(offset=-T_SMALL / 2)
             .center(L, 0).circle(R2).extrude(T_SMALL))
bosses = (cq.Workplane("XY").workplane(offset=-T_BIG / 2)
          .pushPoints([(BOSS_X, BOSS_Y), (BOSS_X, -BOSS_Y)]).circle(BOSS_R).extrude(T_BIG))
pad = (cq.Workplane("XY").workplane(offset=-T_SHANK / 2)
       .center((PAD_X0 + PAD_X1) / 2, 0)
       .rect(PAD_X1 - PAD_X0, 2 * PAD_HALF_Y).extrude(T_SHANK))

body = shank.union(big_hub).union(small_hub).union(bosses).union(pad)

# ---- fillets: vertical concave edges where each boss meets the big-end eye --
d = math.hypot(BOSS_X, BOSS_Y)
phi_c = math.atan2(BOSS_Y, BOSS_X)
phi = math.acos((R1 ** 2 + d ** 2 - BOSS_R ** 2) / (2 * R1 * d))
targets = []
for sy in (1, -1):
    for a in (phi_c - phi, phi_c + phi):
        targets.append((R1 * math.cos(a), sy * R1 * math.sin(a)))


def _is_target(e):
    if e.geomType() != "LINE":
        return False
    p = e.Center()
    return any(math.hypot(p.x - tx, p.y - ty) < 0.05 for tx, ty in targets)


fillet_edges = [e for e in body.edges().vals() if _is_target(e)]
assert len(fillet_edges) == 4, len(fillet_edges)
body = body.newObject(fillet_edges).fillet(BOSS_FILLET)

# ---- I-section pockets on both shank faces ----------------------------------
dw = R1 - WALL                                   # inset upper line: n_up . p = dw
def y_on(line_c, x):
    return (line_c - s * x) / c


TOOL_H = POCKET_DEPTH + 3.0                     # tool rises 3 mm above the shank face
strip = (cq.Workplane("XY")
         .polyline([(0.0, y_on(dw, 0.0)), (L, y_on(dw, L)),
                    (L, -y_on(dw, L)), (0.0, -y_on(dw, 0.0))]).close()
         .extrude(TOOL_H))
strip = (strip.cut(cq.Workplane("XY").circle(RP1).extrude(TOOL_H))
         .cut(cq.Workplane("XY").center(L, 0).circle(RP2).extrude(TOOL_H)))
assert len(strip.edges("|Z").vals()) == 4
strip = strip.edges("|Z").fillet(POCKET_CORNER_R)        # plan-view corner rounds
strip = strip.faces("<Z").edges().fillet(POCKET_FLOOR_R)  # floor-to-wall rounds
pocket_top = strip.translate((0, 0, T_SHANK / 2 - POCKET_DEPTH))
pocket_bot = strip.mirror("XY").translate((0, 0, -(T_SHANK / 2 - POCKET_DEPTH)))
body = body.cut(pocket_top).cut(pocket_bot)

# ---- bores, chamfers, groove -------------------------------------------------
big_bore = (cq.Workplane("XY").workplane(offset=-T_BIG / 2 - 1)
            .circle(D_BIG_BORE / 2).extrude(T_BIG + 2))
small_bore = (cq.Workplane("XY").workplane(offset=-T_SMALL / 2 - 1)
              .center(L, 0).circle(D_SMALL_BORE / 2).extrude(T_SMALL + 2))
body = body.cut(big_bore).cut(small_bore)


def bore_chamfer_cone(cx, r_bore, ch, z_face, up):
    """Cone removing a 45-degree chamfer of size ch at a bore edge on face z_face."""
    sgn = 1 if up else -1
    return cq.Solid.makeCone(r_bore + ch + 1.0, r_bore - 1.0 + 0.0, ch + 2.0,
                             cq.Vector(cx, 0, z_face + sgn * 1.0),
                             cq.Vector(0, 0, -sgn))


for cx, rb, ch, half in ((0.0, D_BIG_BORE / 2, CH_BIG, T_BIG / 2),
                         (L, D_SMALL_BORE / 2, CH_SMALL, T_SMALL / 2)):
    body = body.cut(cq.Workplane().add(bore_chamfer_cone(cx, rb, ch, half, True)))
    body = body.cut(cq.Workplane().add(bore_chamfer_cone(cx, rb, ch, -half, False)))

groove = (cq.Workplane("XY").workplane(offset=-GROOVE_W / 2)
          .circle(GROOVE_D / 2).circle(D_BIG_BORE / 2 - 1).extrude(GROOVE_W))
body = body.cut(groove)

# ---- bolt holes and counterbores --------------------------------------------
pts = [(BOSS_X, BOSS_Y), (BOSS_X, -BOSS_Y)]
bolt = (cq.Workplane("XY").workplane(offset=-T_BIG / 2 - 1)
        .pushPoints(pts).circle(BOLT_D / 2).extrude(T_BIG + 2))
cb = (cq.Workplane("XY").workplane(offset=T_BIG / 2 - CB_DEPTH)
      .pushPoints(pts).circle(CB_D / 2).extrude(CB_DEPTH + 1))
body = body.cut(bolt).cut(cb)

# ---- squirt hole: z = 0, 45 deg from +X toward +Y, bore -> side face --------
a = math.radians(SQUIRT_ANG)
squirt = cq.Solid.makeCylinder(SQUIRT_D / 2, 60.0, cq.Vector(0, 0, 0),
                               cq.Vector(math.cos(a), math.sin(a), 0))
body = body.cut(cq.Workplane().add(squirt))

# ---- small-end oil hole: along +X on the rod axis, bore -> top of small end --
oil = cq.Solid.makeCylinder(OIL_D / 2, R2 + 5.0, cq.Vector(L, 0, 0), cq.Vector(1, 0, 0))
body = body.cut(cq.Workplane().add(oil))

result = body.clean()

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    cq.exporters.export(result, str(here / "reference.step"))
    sol = result.val()
    bb = sol.BoundingBox()
    print("valid", sol.isValid(), "solids", len(result.solids().vals()))
    print("volume", round(sol.Volume(), 3))
    print("bbox", [round(v, 3) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)])
    print("faces", len(result.faces().vals()), "edges", len(result.edges().vals()))
