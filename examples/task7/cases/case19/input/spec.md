# One-piece I-beam connecting rod

An engine connecting rod made as one solid, with no split cap. It has a big-end eye and a smaller
small-end eye, joined by a tapered shank whose plan outline is the two eye circles and their two
external tangent lines. The eyes are thicker than the shank. Both faces of the shank carry a
pocket, so the shank has an I-section. The big end has a bore with chamfered edges and an internal
oil groove. It also has two cylindrical bolt bosses, one on each side, with bolt holes parallel to
the bore and counterbores on one face, plus a rectangular balance pad on the end away from the
small end. An angled squirt hole runs from the big-end bore out through one side of the shank. The
small end has a chamfered bore and a radial oil hole through its top, on the rod axis. The vertical
edges where the bolt bosses meet the big-end eye are filleted. All dimensions are in millimetres.

## Coordinate system

- Origin: the centre of the big-end bore, on the rod's mid-plane (the plane halfway between the two
  faces of the rod).
- +X: along the rod's long axis, from the big-end centre toward the small-end centre. The
  small-end centre is at (150, 0, 0).
- +Z: normal to the plane of the rod, toward the face that carries the bolt counterbores (the
  "+Z face").
- +Y: completes a right-handed system (+Y = +Z x +X). The squirt hole is on the +Y side.

The part is its own mirror image in the plane z = 0, except for the counterbores (feature 14). It is
its own mirror image in the plane y = 0, except for the squirt hole (feature 15). "Plan" below
means the view along Z.

## Features

1. **Big-end eye**: a cylinder with its axis on the Z axis, through (0, 0). Outer diameter 68
   (radius 34). It runs from z = -13 to z = +13 (thickness 26).
2. **Small-end eye**: a cylinder with its axis parallel to Z, through (150, 0). Outer diameter 36
   (radius 18). It runs from z = -12 to z = +12 (thickness 24).
3. **Shank (tangent outline)**: in plan, the region bounded by the big-end circle (radius 34
   centred on (0, 0)), the small-end circle (radius 18 centred on (150, 0)) and their two external tangent
   lines. These are the outer, non-crossing tangents, one on the +Y side and one on the -Y side; the
   region is the convex hull of the two circles. This region is a slab from z = -9 to z = +9
   (thickness 18). So the big-end eye stands 4 proud of each shank face, and the small-end eye
   stands 3 proud of each shank face. The +Y tangent line is the line 0.106667 x + 0.994295 y = 34.
   It lies at distance 34 from (0, 0) and distance 18 from (150, 0), with both centres on its -Y
   side. It touches the big-end circle at (3.627, 33.806) and the small-end circle at
   (151.920, 17.897). The -Y tangent line is its mirror image in y = 0. The two flat side faces of
   the shank lie on these lines and meet the eye cylinders tangentially.
4. **Bolt bosses**: two cylinders with their axes parallel to Z. Each is 20 in diameter (radius
   10), centred at (-10, +40) and (-10, -40). Each runs from z = -13 to z = +13, the same as the
   big-end eye, and merges with the big-end eye.
5. **Boss fillets**: each boss cylinder meets the big-end eye cylinder along two straight,
   concave edges parallel to Z, which run the full height from z = -13 to z = +13. There are four
   such edges in total: in plan, at (-2.047, +33.938), (-14.165, +30.909), (-2.047, -33.938) and
   (-14.165, -30.909). Each of these four edges is filleted with radius 3. No other edge is
   filleted.
6. **Balance pad**: a rectangular block on the end of the big end away from the small end. It
   spans x = -42 to x = -30, y = -14 to y = +14 and z = -9 to z = +9. Its inner end lies inside
   the big-end eye, with which it merges. Its exposed end face is the plane x = -42.
7. **I-section pockets**: a flat-floored pocket 5 deep in each shank face. The pocket in the
   z = +9 face has its floor at z = +4. The pocket in the z = -9 face has its floor at z = -4. A
   web 8 thick (z = -4 to +4) remains between them. Both pockets have the same plan outline, a
   closed curve of four pieces:
   - the line 0.106667 x + 0.994295 y = 28. This is the +Y tangent line moved 6 toward the rod
     axis, so the shank flanges are 6 wide. The piece runs from (31.389, 24.793) to
     (130.614, 14.149).
   - the arc of the circle of radius 24 centred on the small-end centre (150, 0), on the side facing the big end.
     It runs from (130.614, 14.149) through (126, 0) to (130.614, -14.149).
   - the mirror line 0.106667 x - 0.994295 y = 28, from (130.614, -14.149) to (31.389, -24.793).
   - the arc of the circle of radius 40 centred on the big-end centre (0, 0), on the side facing the small end.
     It runs from (31.389, -24.793) through (40, 0) back to (31.389, 24.793).

   The pocket lies inside this curve. Each of its four corners is rounded in plan with radius 6,
   by an arc tangent to the two pieces that meet there. The pocket side walls are vertical. The
   edge between each pocket floor and its side wall is rounded with radius 3 all the way round.
   The pockets do not reach the eyes. A flat land of the shank face, 6 wide, is left between each
   pocket's end arc and the eye.
8. **Big-end bore**: diameter 48, through all, on the Z axis.
9. **Small-end bore**: diameter 22, through all, with its axis parallel to Z through (150, 0).
10. **Big-end bore chamfers**: both edges of the big-end bore (on z = +13 and on z = -13) have a
    2 x 45 degree chamfer. The chamfer is 2 measured radially on the face and 2 measured along
    the bore.
11. **Small-end bore chamfers**: both edges of the small-end bore (on z = +12 and on z = -12) have
    a 2 x 45 degree chamfer.
12. **Big-end oil groove**: a circumferential groove of rectangular section, cut into the wall of
    the big-end bore. Its outer diameter is 54, so it is 3 deep radially. It is 5 wide, from
    z = -2.5 to z = +2.5, centred on the mid-plane.
13. **Bolt holes**: a 9 diameter hole through each boss, coaxial with it (axes parallel to Z
    through (-10, +40) and (-10, -40)). Each runs the full height from z = -13 to z = +13.
14. **Bolt counterbores**: on the +Z face only, each bolt hole has a counterbore of diameter 14,
    3 deep, coaxial with the hole. Its floor is at z = +10. The -Z face has no counterbores.
15. **Squirt hole**: a straight hole of diameter 4. Its axis lies in the mid-plane z = 0 and
    passes through the big-end centre (0, 0, 0), in the direction (1, 1, 0), that is, 45 degrees
    from +X toward +Y. It starts at the big-end bore, passing through the oil groove, and runs
    outward through the eye and the shank. It breaks out through the +Y flat side face of the
    shank; its axis meets that face at (30.882, 30.882, 0). There is no hole in the opposite
    direction.
16. **Small-end oil hole**: a straight hole of diameter 5. Its axis is the X axis (y = 0, z = 0).
    It runs from the small-end bore outward through the top of the small-end eye, the point of
    the eye farthest from the big end, and breaks out of the eye's outer surface at x = 168.

## Key parameters

- centre distance, big end to small end = 150 mm
- big-end eye outer diameter = 68 mm, thickness = 26 mm (z = -13 to +13)
- small-end eye outer diameter = 36 mm, thickness = 24 mm (z = -12 to +12)
- shank thickness = 18 mm (z = -9 to +9)
- shank outline = convex hull of the two eye circles (external tangents; +Y tangent touches at (3.627, 33.806) and (151.920, 17.897))
- big-end bore diameter = 48 mm
- small-end bore diameter = 22 mm
- bore chamfers = 2 mm x 45 degrees, both ends of both bores
- oil groove = diameter 54 mm, width 5 mm, z = -2.5 to +2.5
- I-section pocket depth = 5 mm per face (floors at z = +4 and z = -4; web 8 mm)
- pocket flange (inset) width = 6 mm
- pocket end arcs = radius 40 mm centred on (0, 0) and radius 24 mm centred on (150, 0)
- pocket plan corner radius = 6 mm
- pocket floor-to-wall round = 3 mm
- bolt boss diameter = 20 mm, centres (-10, +40) and (-10, -40), z = -13 to +13
- boss-to-eye fillet radius = 3 mm (four vertical edges)
- bolt hole diameter = 9 mm, through
- bolt counterbore = diameter 14 mm, depth 3 mm, +Z face only
- balance pad = x -42 to -30, y -14 to +14, z -9 to +9
- squirt hole diameter = 4 mm, axis through (0, 0, 0) along (1, 1, 0), in z = 0
- small-end oil hole diameter = 5 mm, on the X axis, from the bore out through x = 168
- overall extents = x -42 to 168, y -50 to 50, z -13 to 13
