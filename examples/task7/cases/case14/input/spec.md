# NEMA 23 motor mounting bracket

An L-shaped mounting bracket for a NEMA 23 stepper motor, made as one solid. A horizontal base
plate carries four counterbored mounting slots and a rectangular relief window. A vertical upright
plate stands along the back edge of the base plate; it carries the NEMA 23 pattern: a pilot hole for
the motor's centring boss, chamfered on the motor side, and four bolt holes on a 47.14 mm square. Two
triangular gussets, one at each side, join the upright to the base plate. The concave inside corner
between the two plates is rounded, the two free top corners of the upright are rounded, and the four
corners of the base plate are rounded. The motor body sits on the inner side of the upright, above
the base plate and between the gussets. All edges not named in the features below are sharp.

## Coordinate system

Right-handed, millimetres. The origin is at the middle of the outer corner line of the L, where the
bottom face of the base plate meets the back face of the upright. +X runs along that corner line
(across the width of the bracket); the part is mirror-symmetric with respect to the plane x = 0. +Y points
horizontally from the upright toward the free front edge of the base plate. +Z points up. The bottom
face of the base plate is z = 0 and the back face of the upright is y = 0.

## Features

1. **Base plate**: a rectangular plate, x from −60 to 60, y from 0 to 75, z from 0 to 8
   (120 × 75 mm, 8 mm thick). Its top face is z = 8, its bottom face z = 0, its back edge face y = 0,
   its front edge face y = 75, its side faces x = ±60.
2. **Upright plate**: a rectangular plate, x from −40 to 40, y from 0 to 6, z from 0 to 90
   (80 mm wide, 6 mm thick, 90 mm tall measured from the bottom face of the base plate). It overlaps
   the base plate where y is from 0 to 6 and z is from 0 to 8, so its back face (y = 0) is flush with
   the back edge face of the base plate. Its inner face is y = 6, its top face z = 90, its side faces
   x = ±40.
3. **Gussets**: two identical right-triangular plates, each 6 mm thick in X. The +X gusset occupies
   x from 34 to 40, so its outer face is flush with the upright side face x = 40; the −X gusset
   occupies x from −40 to −34, flush with x = −40. Seen along X, each gusset is the triangle with
   vertices (y, z) = (6, 8), (56, 8) and (6, 58): one 50 mm leg lies on the top face of the base plate
   (z = 8) from y = 6 to y = 56, the other 50 mm leg lies on the inner face of the upright (y = 6) from
   z = 8 to z = 58, and the hypotenuse is the straight line from (y, z) = (56, 8) to (6, 58).
4. **Inside corner fillet**: the concave edge parallel to X where the top face of the base plate
   (z = 8) meets the inner face of the upright (y = 6) is rounded with radius 6 mm along its whole
   exposed length between the two gussets (x from −34 to 34). The fillet surface is a quarter cylinder
   of radius 6 with its axis on the line y = 12, z = 14; it is tangent to the base top face along
   y = 12 and to the upright inner face along z = 14. The edges where the gussets meet the plates are
   sharp.
5. **Upright top corner rounds**: the two edges parallel to Y at the top outer corners of the upright,
   at (x, z) = (40, 90) and (−40, 90), are rounded with radius 10 mm. Seen along Y, each top corner is a
   quarter circle of radius 10 centred at (x, z) = (±30, 80).
6. **Base plate corner rounds**: the four vertical edges (parallel to Z) at the corners of the base
   plate, at (x, y) = (±60, 0) and (±60, 75), are rounded with radius 10 mm through the full plate
   thickness. Seen from above, each corner is a quarter circle of radius 10 centred at
   (x, y) = (±50, 10) or (±50, 65).
7. **Pilot hole**: a through hole of diameter 38.5 mm in the upright, axis parallel to Y through
   x = 0, z = 50 (the motor axis).
8. **Pilot hole chamfer**: the circular edge where the pilot hole meets the inner face of the upright
   (y = 6) has a 1.5 mm × 45° chamfer, so the hole opens to diameter 41.5 mm at y = 6 and the conical
   chamfer ends at y = 4.5. The pilot hole edge on the back face (y = 0) is sharp.
9. **Motor bolt holes**: four through holes of diameter 5.2 mm in the upright, axes parallel to Y,
   at the corners of a 47.14 mm square centred on the pilot hole axis with its sides parallel to X and
   Z: centres at (x, z) = (23.57, 73.57), (−23.57, 73.57), (−23.57, 26.43) and (23.57, 26.43).
10. **Mounting slots**: four straight through slots in the base plate, running parallel to Y, each
   6.6 mm wide with semicircular ends of radius 3.3 mm. Each slot is the set of points within 3.3 mm of
   a straight segment parallel to Y (the slot centre line). The four centre-line segments are: x = 50
   from y = 15 to y = 27; x = 50 from y = 48 to y = 60; x = −50 from y = 15 to y = 27; x = −50 from
   y = 48 to y = 60.
11. **Slot counterbores**: each mounting slot is counterbored from the top face of the base plate
   (z = 8): the counterbore is the set of points within 5.5 mm of the same centre-line segment
   (11 mm wide, semicircular ends of radius 5.5 mm), 4 mm deep, with a flat floor at z = 4. Below the
   floor the slot keeps its 6.6 mm width down to the bottom face (z = 0).
12. **Relief window**: a rectangular through window in the base plate, x from −20 to 20 and y from 25
   to 60 (40 × 35 mm), cut through the full thickness. Its four vertical corners are rounded with
   radius 5 mm (quarter circles centred at (x, y) = (±15, 30) and (±15, 55)).

## Key parameters

- base plate size = 120 (X) × 75 (Y) × 8 (Z) mm, x from −60 to 60, y from 0 to 75, z from 0 to 8
- upright plate size = 80 (X) × 6 (Y) × 90 (Z) mm, x from −40 to 40, y from 0 to 6, z from 0 to 90
- motor axis = parallel to Y through x = 0, z = 50
- pilot hole diameter = 38.5 mm
- pilot hole chamfer = 1.5 mm × 45°, on the inner face y = 6
- motor bolt hole diameter = 5.2 mm
- motor bolt square = 47.14 mm (hole centres at x = ±23.57, z = 50 ± 23.57)
- gusset thickness = 6 mm (x from 34 to 40 and from −40 to −34)
- gusset legs = 50 mm along the base top face and 50 mm up the upright inner face
- inside corner fillet radius = 6 mm
- upright top corner radius = 10 mm
- base plate corner radius = 10 mm
- slot width = 6.6 mm, slot centre lines x = ±50, y from 15 to 27 and from 48 to 60
- slot counterbore width = 11 mm, depth = 4 mm (floor at z = 4)
- relief window = x from −20 to 20, y from 25 to 60, corner radius 5 mm
