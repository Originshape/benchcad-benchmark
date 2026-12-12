"""x5_manifold_block: hydraulic manifold block with one 2-way cartridge cavity.

Frame: origin at the bottom-front-left corner. +X to the right (left face
x = 0, right face x = 130), +Y from the front face (y = 0) to the back face
(y = 100), +Z up from the bottom face (z = 0) to the top face (z = 70).

Circuit (all galleries flat-bottomed, drilled coaxially through a port):
  P  (front, x=65 z=41)  -> gallery +Y to y=60 -> cavity middle step (side port)
  MP (top,   x=65 y=26)  -> gallery -Z to z=41 -> meets the P gallery
  A  (right, y=60 z=24)  -> gallery -X to x=65 -> cavity nose step
  T  (front, x=30 z=30)  -> gallery +Y to y=70 -> meets the T2 gallery
  T2 (top,   x=30 y=70)  -> gallery -Z to z=30 -> meets the T gallery
"""
from pathlib import Path

import cadquery as cq

LX, LY, LZ = 130.0, 100.0, 70.0
EDGE_CH = 2.0

# cartridge cavity from the top at (65, 60): (diameter, depth from top) per step
CAV_XY = (65.0, 60.0)
CAV_STEPS = [(32.0, 20.0), (25.0, 38.0), (20.0, 54.0)]
CAV_MOUTH_CH = 2.0

# ports: name, face, (u, v) on the face, counterbore D x depth, bore D x depth,
#        gallery D x depth (all depths measured from the face)
PORTS = [
    ("P",  "front", (65.0, 41.0), (26.0, 2.0), (16.0, 18.0), (10.0, 60.0)),
    ("T",  "front", (30.0, 30.0), (26.0, 2.0), (16.0, 18.0), (10.0, 70.0)),
    ("MP", "top",   (65.0, 26.0), (20.0, 2.0), (12.0, 14.0), (6.0, 29.0)),
    ("T2", "top",   (30.0, 70.0), (26.0, 2.0), (16.0, 18.0), (10.0, 40.0)),
    ("A",  "right", (60.0, 24.0), (26.0, 2.0), (16.0, 18.0), (10.0, 65.0)),
]
# flange bolt holes round port A on the right face: PCD 40, at 45/135/225/315 deg
FL_PCD, FL_D, FL_DEPTH = 40.0, 6.8, 14.0
MOUNT_PTS = [(12.0, 12.0), (118.0, 12.0), (12.0, 88.0), (118.0, 88.0)]
MOUNT_D, MOUNT_CB_D, MOUNT_CB_DEPTH = 9.0, 15.0, 9.0
DOWEL_PTS = [(40.0, 12.0), (90.0, 88.0)]
DOWEL_D, DOWEL_DEPTH = 6.0, 10.0

EPS = 1.0  # tools start this far outside the face


def drill(face, u, v, d, depth):
    """Flat-bottomed cylinder of diameter d entering `face` at (u, v), `depth` deep."""
    r = d / 2.0
    if face == "top":      # u = x, v = y, toward -Z
        return cq.Solid.makeCylinder(r, depth + EPS, cq.Vector(u, v, LZ + EPS), cq.Vector(0, 0, -1))
    if face == "bottom":   # u = x, v = y, toward +Z
        return cq.Solid.makeCylinder(r, depth + EPS, cq.Vector(u, v, -EPS), cq.Vector(0, 0, 1))
    if face == "front":    # u = x, v = z, toward +Y
        return cq.Solid.makeCylinder(r, depth + EPS, cq.Vector(u, -EPS, v), cq.Vector(0, 1, 0))
    if face == "right":    # u = y, v = z, toward -X
        return cq.Solid.makeCylinder(r, depth + EPS, cq.Vector(LX + EPS, u, v), cq.Vector(-1, 0, 0))
    raise ValueError(face)


body = cq.Workplane("XY").box(LX, LY, LZ, centered=False).edges().chamfer(EDGE_CH)

tools = []
# cartridge cavity
for d, depth in CAV_STEPS:
    tools.append(drill("top", CAV_XY[0], CAV_XY[1], d, depth))
r_m = CAV_STEPS[0][0] / 2
tools.append(cq.Solid.makeCone(r_m + CAV_MOUTH_CH + EPS, r_m - EPS, CAV_MOUTH_CH + 2 * EPS,
                               cq.Vector(CAV_XY[0], CAV_XY[1], LZ + EPS), cq.Vector(0, 0, -1)))
# ports and their galleries
for _name, face, (u, v), cbore, bore, gal in PORTS:
    for d, depth in (cbore, bore, gal):
        tools.append(drill(face, u, v, d, depth))
# flange bolt holes round port A
yA, zA = PORTS[4][2]
h = FL_PCD / 2 / 2 ** 0.5
for dy, dz in ((h, h), (-h, h), (-h, -h), (h, -h)):
    tools.append(drill("right", yA + dy, zA + dz, FL_D, FL_DEPTH))
# mounting holes with top counterbores
for x, y in MOUNT_PTS:
    tools.append(drill("top", x, y, MOUNT_D, LZ + EPS))
    tools.append(drill("top", x, y, MOUNT_CB_D, MOUNT_CB_DEPTH))
# dowel holes in the bottom face
for x, y in DOWEL_PTS:
    tools.append(drill("bottom", x, y, DOWEL_D, DOWEL_DEPTH))

cutter = cq.Workplane().add(tools[0])
for t in tools[1:]:
    cutter = cutter.union(cq.Workplane().add(t), clean=False)
result = body.cut(cutter).clean()

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    cq.exporters.export(result, str(here / "reference.step"))
    sol = result.val()
    bb = sol.BoundingBox()
    print("valid", sol.isValid(), "solids", len(result.solids().vals()))
    print("volume", round(sol.Volume(), 3))
    print("bbox", [round(v, 3) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)])
    print("faces", len(result.faces().vals()), "edges", len(result.edges().vals()))
