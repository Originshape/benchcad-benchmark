"""Reference part x3_gearbox_housing: a cast, open-top gearbox housing, one solid."""
import math
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
L, W, H = 200.0, 140.0, 120.0          # outer box: x -100..100, y -70..70, z 0..120
WALL, FLOOR = 8.0, 10.0                # cavity: x -92..92, y -62..62, z 10..120 (open top)
BOX_R = 10.0                           # outer vertical corner rounds; the cavity corners stay sharp

FL_L, FL_W, FL_T, FL_R = 240.0, 180.0, 12.0, 20.0   # top flange: x -120..120, y -90..90, z 108..120
FL_CHAMFER = 3.0                                    # 45 deg, on the outer edge loop of the flange top face
GUSSET_T = 8.0                                      # triangular gussets under the flange, 45 deg
GUSSET_LEG = 20.0                                   # wall to flange edge, and down the wall
FL_HOLE_D = 11.0
FL_HOLES = ([(x, y) for y in (-80.0, 80.0) for x in (-75.0, -25.0, 25.0, 75.0)]
            + [(x, y) for x in (-110.0, 110.0) for y in (-35.0, 35.0)])

BOSS_Y_IN, BOSS_Y_OUT = 54.0, 82.0     # every bearing boss spans |y| = 54..82
MAIN_X, MAIN_Z, MAIN_D, MAIN_BORE = -40.0, 60.0, 80.0, 52.0
MAIN_HOLE_D, MAIN_HOLE_R, MAIN_HOLE_DEPTH = 7.0, 33.0, 14.0
MAIN_HOLE_ANG = [0.0, 90.0, 180.0, 270.0]           # from +X toward +Z
SEC_X, SEC_Z, SEC_D, SEC_BORE = 50.0, 60.0, 60.0, 35.0
SEC_HOLE_D, SEC_HOLE_R, SEC_HOLE_DEPTH = 6.0, 24.0, 12.0
SEC_HOLE_ANG = [90.0, 210.0, 330.0]                 # from +X toward +Z

RIB_T, RIB_DEPTH, RIB_TOP = 6.0, 10.0, 96.0         # ribs stand on the floor (z = 10) up to z = 96
SIDE_RIB_X = 10.0                                   # on both long walls (inner faces y = +-62)
END_RIB_Y = (-35.0, 35.0)                           # on both end walls (inner faces x = +-92)

FOOT_T, FOOT_HALF, FOOT_R, FOOT_CY, FOOT_HOLE_D = 14.0, 50.0, 18.0, 100.0, 16.0

DRAIN_Y, DRAIN_Z, DRAIN_D, DRAIN_LEN, DRAIN_HOLE_D = 0.0, 24.0, 28.0, 12.0, 14.0   # on the +X end wall
SIGHT_Y, SIGHT_Z, SIGHT_D, SIGHT_LEN, SIGHT_HOLE_D = 0.0, 50.0, 36.0, 6.0, 20.0    # on the -X end wall


def rounded_box(x0, x1, y0, y1, z0, z1, r):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .edges("|Z").fillet(r).translate((x0, y0, z0)))


def gusset_y(x, sign):
    """Right-triangle plate in the plane x = const (thickness along X), on the long
    wall y = sign*70, under the flange: legs from (y=70, z=108) to (y=90, z=108) and
    from (y=70, z=108) down to (y=70, z=88)."""
    y_w, y_e, z_t = sign * W / 2, sign * (W / 2 + GUSSET_LEG), H - FL_T
    tri = (cq.Workplane("YZ").workplane(offset=x - GUSSET_T / 2)
           .polyline([(y_w, z_t), (y_e, z_t), (y_w, z_t - GUSSET_LEG)]).close()
           .extrude(GUSSET_T))
    return tri


def gusset_x(y, sign):
    """The same triangle on the end wall x = sign*100, in the plane y = const."""
    x_w, x_e, z_t = sign * L / 2, sign * (L / 2 + GUSSET_LEG), H - FL_T
    tri = (cq.Workplane("XZ").workplane(offset=-(y + GUSSET_T / 2))
           .polyline([(x_w, z_t), (x_e, z_t), (x_w, z_t - GUSSET_LEG)]).close()
           .extrude(GUSSET_T))
    return tri


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_y(d, x, z, y0, y1):
    """Cylinder of diameter d on the axis (x, z), parallel to Y, from y0 to y1."""
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, y0, z),
                                                        cq.Vector(0, 1, 0)))


def cyl_x(d, y, z, x0, x1):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, y, z),
                                                        cq.Vector(1, 0, 0)))


def cyl_z(d, x, y, z0, z1):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2, z1 - z0, cq.Vector(x, y, z0),
                                                        cq.Vector(0, 0, 1)))


def foot(sign):
    """Plan outline: convex hull of the wall segment x = -50..50 at y = sign*70
    and the circle r = 18 at (0, sign*100); 14 thick, z = 0..14."""
    cx, cy = 0.0, sign * FOOT_CY
    px, py = FOOT_HALF, sign * W / 2
    d = math.hypot(px - cx, py - cy)
    beta = math.acos(FOOT_R / d)
    phi = math.atan2(py - cy, px - cx)
    # tangent point on the outer side (away from the wall)
    t = phi + sign * beta
    tr = (cx + FOOT_R * math.cos(t), cy + FOOT_R * math.sin(t))
    tl = (-tr[0], tr[1])
    top = (cx, cy + sign * FOOT_R)
    prof = (cq.Workplane("XY").moveTo(-px, py).lineTo(px, py).lineTo(*tr)
            .threePointArc(top, tl).close().extrude(FOOT_T))
    return prof


def build():
    body = rounded_box(-L / 2, L / 2, -W / 2, W / 2, 0, H, BOX_R)

    # top flange plate, rounded vertical corners, chamfered outer top edge
    flange = (cq.Workplane("XY").workplane(offset=H - FL_T).rect(FL_L, FL_W)
              .extrude(FL_T).edges("|Z").fillet(FL_R).faces(">Z").edges().chamfer(FL_CHAMFER))
    body = body.union(flange)

    # gussets under the flange: long walls at x = 10, end walls at y = 0
    for s in (1, -1):
        body = body.union(gusset_y(SIDE_RIB_X, s)).union(gusset_x(0.0, s))

    # bearing bosses, both sides, protruding outside and inside
    for s in (1, -1):
        y0, y1 = sorted((s * BOSS_Y_IN, s * BOSS_Y_OUT))
        body = body.union(cyl_y(MAIN_D, MAIN_X, MAIN_Z, y0, y1))
        body = body.union(cyl_y(SEC_D, SEC_X, SEC_Z, y0, y1))

    # feet, drain boss, sight boss
    body = body.union(foot(1)).union(foot(-1))
    body = body.union(cyl_x(DRAIN_D, DRAIN_Y, DRAIN_Z, L / 2, L / 2 + DRAIN_LEN))
    body = body.union(cyl_x(SIGHT_D, SIGHT_Y, SIGHT_Z, -L / 2 - SIGHT_LEN, -L / 2))

    # the shell: open-top cavity, bosses' inner parts stay
    cavity = box(-L / 2 + WALL, L / 2 - WALL, -W / 2 + WALL, W / 2 - WALL, FLOOR, H + 1)
    bosses_in = cq.Workplane("XY")
    for s in (1, -1):
        y0, y1 = sorted((s * BOSS_Y_IN, s * (W / 2 - WALL)))
        bosses_in = bosses_in.union(cyl_y(MAIN_D, MAIN_X, MAIN_Z, y0, y1))
        bosses_in = bosses_in.union(cyl_y(SEC_D, SEC_X, SEC_Z, y0, y1))
    body = body.cut(cavity.cut(bosses_in))

    # internal vertical ribs, standing on the floor
    iy, ix = W / 2 - WALL, L / 2 - WALL
    for s in (1, -1):
        y0, y1 = sorted((s * iy, s * (iy - RIB_DEPTH)))
        body = body.union(box(SIDE_RIB_X - RIB_T / 2, SIDE_RIB_X + RIB_T / 2, y0, y1, FLOOR, RIB_TOP))
        x0, x1 = sorted((s * ix, s * (ix - RIB_DEPTH)))
        for yc in END_RIB_Y:
            body = body.union(box(x0, x1, yc - RIB_T / 2, yc + RIB_T / 2, FLOOR, RIB_TOP))

    # through bores on the two shaft axes
    body = body.cut(cyl_y(MAIN_BORE, MAIN_X, MAIN_Z, -BOSS_Y_OUT - 1, BOSS_Y_OUT + 1))
    body = body.cut(cyl_y(SEC_BORE, SEC_X, SEC_Z, -BOSS_Y_OUT - 1, BOSS_Y_OUT + 1))

    # blind screw holes in the outer boss faces (polar patterns about each axis)
    for s in (1, -1):
        for a in MAIN_HOLE_ANG:
            x = MAIN_X + MAIN_HOLE_R * math.cos(math.radians(a))
            z = MAIN_Z + MAIN_HOLE_R * math.sin(math.radians(a))
            y0, y1 = sorted((s * (BOSS_Y_OUT - MAIN_HOLE_DEPTH), s * (BOSS_Y_OUT + 1)))
            body = body.cut(cyl_y(MAIN_HOLE_D, x, z, y0, y1))
        for a in SEC_HOLE_ANG:
            x = SEC_X + SEC_HOLE_R * math.cos(math.radians(a))
            z = SEC_Z + SEC_HOLE_R * math.sin(math.radians(a))
            y0, y1 = sorted((s * (BOSS_Y_OUT - SEC_HOLE_DEPTH), s * (BOSS_Y_OUT + 1)))
            body = body.cut(cyl_y(SEC_HOLE_D, x, z, y0, y1))

    # flange bolt holes and foot holes (vertical)
    for x, y in FL_HOLES:
        body = body.cut(cyl_z(FL_HOLE_D, x, y, H - FL_T - 1, H + 1))
    for s in (1, -1):
        body = body.cut(cyl_z(FOOT_HOLE_D, 0.0, s * FOOT_CY, -1, FOOT_T + 1))

    # drain hole and sight hole (along X, through boss and end wall)
    body = body.cut(cyl_x(DRAIN_HOLE_D, DRAIN_Y, DRAIN_Z, L / 2 - WALL - 1, L / 2 + DRAIN_LEN + 1))
    body = body.cut(cyl_x(SIGHT_HOLE_D, SIGHT_Y, SIGHT_Z, -L / 2 - SIGHT_LEN - 1, -L / 2 + WALL + 1))
    return body.clean()


result = build()


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    solid = result.val()
    assert solid.isValid(), "invalid solid"
    assert len(result.solids().vals()) == 1, "not one solid"
    cq.exporters.export(result, str(here / "reference.step"))
    bb = solid.BoundingBox()
    print("volume", round(solid.Volume(), 3))
    print("bbox", [round(v, 3) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)])
    print("faces", len(solid.Faces()), "edges", len(solid.Edges()))
