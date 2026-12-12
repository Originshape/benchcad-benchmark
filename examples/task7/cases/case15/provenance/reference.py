"""Reference part h3_camshaft: a four-lobe camshaft along X, one solid."""
import math
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters --
DRIVE_D, DRIVE_X = 24.0, (0.0, 30.0)              # drive end stub
KEY_W, KEY_BOTTOM_Z, KEY_X = 8.0, 8.0, (5.0, 25.0)  # closed keyway, full-radius ends, +Z side
JOURNAL_D = 40.0
JOURNAL_X = [(30.0, 50.0), (130.0, 150.0), (230.0, 250.0)]
CORE_D, CORE_X = 26.0, (50.0, 260.0)              # plain shaft between the features
BASE_R, NOSE_R, CENTRE_DIST = 18.0, 10.0, 16.0    # cam lobe: convex hull of the two circles
LOBE_X = [(64.0, 80.0), (100.0, 116.0), (164.0, 180.0), (200.0, 216.0)]
LOBE_ANGLE = [0.0, 90.0, 180.0, 270.0]            # 0 = +Z, 90 = +Y, 180 = -Z, 270 = -Y
FLANGE_D, FLANGE_X = 70.0, (260.0, 270.0)
BOLT_N, BOLT_D, BOLT_PCD = 6, 8.0, 50.0           # first hole on +Z, every 60 deg
SPIGOT_D, SPIGOT_X = 30.0, (270.0, 278.0)
CHAMFER = 3.0                                     # 45 deg, drive end edge and spigot end outer edge
OIL_D, OIL_X = 6.0, 140.0                         # cross hole along Y through journal 2
BORE_D, BORE_DEPTH = 10.0, 25.0                   # flat-bottomed axial hole in the spigot end


def yz(angle_deg, u, v):
    """A point given in the lobe frame (u along the nose direction, v at +90 deg)
    as (Y, Z). The nose direction for angle a is (Y, Z) = (sin a, cos a)."""
    a = math.radians(angle_deg)
    uy, uz = math.sin(a), math.cos(a)
    vy, vz = math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)
    return (u * uy + v * vy, u * uz + v * vz)


def cylinder_x(d, x0, x1):
    return cq.Workplane("YZ").workplane(offset=x0).circle(d / 2).extrude(x1 - x0)


def lobe(angle_deg, x0, x1):
    cos_phi = (BASE_R - NOSE_R) / CENTRE_DIST
    sin_phi = math.sqrt(1 - cos_phi ** 2)
    t1p = yz(angle_deg, BASE_R * cos_phi, BASE_R * sin_phi)
    t2p = yz(angle_deg, CENTRE_DIST + NOSE_R * cos_phi, NOSE_R * sin_phi)
    tip = yz(angle_deg, CENTRE_DIST + NOSE_R, 0.0)
    t2m = yz(angle_deg, CENTRE_DIST + NOSE_R * cos_phi, -NOSE_R * sin_phi)
    t1m = yz(angle_deg, BASE_R * cos_phi, -BASE_R * sin_phi)
    heel = yz(angle_deg, -BASE_R, 0.0)
    return (cq.Workplane("YZ").workplane(offset=x0)
            .moveTo(*t1p).lineTo(*t2p).threePointArc(tip, t2m)
            .lineTo(*t1m).threePointArc(heel, t1p).close()
            .extrude(x1 - x0))


def build():
    body = cylinder_x(DRIVE_D, *DRIVE_X)
    body = body.union(cylinder_x(CORE_D, *CORE_X))
    for xs in JOURNAL_X:
        body = body.union(cylinder_x(JOURNAL_D, *xs))
    for a, xs in zip(LOBE_ANGLE, LOBE_X):
        body = body.union(lobe(a, *xs))
    body = body.union(cylinder_x(FLANGE_D, *FLANGE_X))
    body = body.union(cylinder_x(SPIGOT_D, *SPIGOT_X))

    # 45 deg chamfers on the two end edges (before the end-face hole exists)
    body = body.faces("<X").edges().chamfer(CHAMFER)
    body = body.faces(">X").edges().chamfer(CHAMFER)

    # closed keyway on the +Z side of the drive stub, full-radius ends
    key_len = KEY_X[1] - KEY_X[0]
    key = (cq.Workplane("XY").workplane(offset=KEY_BOTTOM_Z)
           .center((KEY_X[0] + KEY_X[1]) / 2, 0).slot2D(key_len, KEY_W).extrude(DRIVE_D))
    body = body.cut(key)

    # flange bolt holes, parallel to X, first hole on +Z
    for i in range(BOLT_N):
        a = math.radians(i * 360.0 / BOLT_N)
        y, z = BOLT_PCD / 2 * math.sin(a), BOLT_PCD / 2 * math.cos(a)
        hole = (cq.Workplane("YZ").workplane(offset=FLANGE_X[0] - 1).center(y, z)
                .circle(BOLT_D / 2).extrude(FLANGE_X[1] - FLANGE_X[0] + 2))
        body = body.cut(hole)

    # oil cross hole along Y through journal 2, through the axis
    oil = (cq.Workplane("XZ").workplane(offset=-JOURNAL_D).center(OIL_X, 0)
           .circle(OIL_D / 2).extrude(2 * JOURNAL_D, both=False))
    body = body.cut(oil)

    # flat-bottomed axial hole in the spigot end
    bore = (cq.Workplane("YZ").workplane(offset=SPIGOT_X[1] - BORE_DEPTH)
            .circle(BORE_D / 2).extrude(BORE_DEPTH + 1))
    body = body.cut(bore)
    return body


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
