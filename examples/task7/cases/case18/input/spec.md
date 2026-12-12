# gearbox housing

A cast gearbox housing, one solid. The body is a rectangular box with rounded vertical outer
corners, hollowed into an open-top shell with thin walls and a thicker floor. Around the open top
runs an outward mounting flange with rounded corners, a chamfered outer top edge and a ring of
twelve vertical bolt holes; four triangular gussets support the flange from below. Two shaft axes
cross the housing horizontally, parallel to each other: the main axis carries a pair of large
coaxial bearing bosses, one on each long side wall, and the secondary axis carries a pair of
smaller bosses; every boss stands out from its wall both outside and inside, a through bore runs
along each axis, and the outer face of every boss carries a circle of blind screw holes. Inside,
six flat vertical stiffening ribs stand on the floor against the walls. At the bottom, two flat
mounting feet, each with a hole, stand out from the long walls; each foot's plan outline is the
convex hull of a straight segment on the wall and a circle around its hole. One end wall carries a
drain boss low down with a drain hole into the cavity; the other end wall carries a sight boss with
a hole. Unless a feature below says otherwise, every edge is sharp.

## Coordinate system

- Origin: the centre of the underside of the floor. The underside of the floor and of the feet is
  the plane z = 0.
- +Z: up, from the floor toward the open top. The top of the housing is the plane z = 120.
- +X: along the length of the box (200 long), toward the end wall that carries the drain boss.
- +Y: across the width of the box (140 wide), completing a right-handed system (X x Y = Z). The
  two shaft axes are parallel to Y.
- The part is mirror-symmetric in the plane y = 0.

## Features

1. **Box body**: a rectangular block from x = -100 to x = 100, y = -70 to y = 70, z = 0 to
   z = 120. Its four vertical outer corner edges are rounded with radius 10 over the full height,
   the round centres at (x, y) = (90, 60), (-90, 60), (-90, -60), (90, -60). The faces y = 70 and
   y = -70 are the long side walls; the faces x = 100 and x = -100 are the end walls.
2. **Shell (open-top cavity)**: the box is hollow, with an open top. The cavity spans x = -92 to
   x = 92 and y = -62 to y = 62, from the top of the floor at z = 10 up through the top plane
   z = 120. So every wall is 8 thick and the floor is 10 thick. The cavity is a plain rectangular
   pocket: its four vertical corner edges are sharp, and so are the edges where the walls meet the
   floor inside the cavity.
3. **Top flange**: a flat plate 12 thick, from z = 108 to z = 120, around the open top. Its outer
   outline is a rectangle from x = -120 to x = 120 and y = -90 to y = 90 (240 by 180) whose four
   vertical corner edges are rounded with radius 20, the round centres at (+-100, +-70). Its inner
   boundary is the cavity (the cavity passes through it). Its top face is flush with the tops of
   the walls, so the top of the housing is one flat ring face at z = 120 around the opening. The
   flange stands out 20 beyond each outer wall face.
4. **Flange chamfer**: a 45-degree chamfer of size 3 on the whole outer edge loop of the flange top
   face (z = 120): the four straight edges and the four corner arcs. The flat top face ends 3
   inside the flange outline, and the flange's outer side faces run from z = 108 up to z = 117.
   The cavity opening edge is not chamfered.
5. **Flange bolt holes (12)**: twelve vertical through holes of diameter 11 through the flange,
   from z = 108 to z = 120. Centres (x, y):
   - on the two long sides: (-75, 80), (-25, 80), (25, 80), (75, 80), (-75, -80), (-25, -80),
     (25, -80), (75, -80);
   - on the two short sides: (110, 35), (110, -35), (-110, 35), (-110, -35).
6. **Flange gussets (4)**: four triangular plates, 8 thick, under the flange on the outside of the
   walls. Each is a right triangle in a vertical plane perpendicular to its wall, with its right
   angle at the line where the wall face meets the flange underside (z = 108): one leg runs along
   the flange underside out to the flange edge (20 from the wall face), the other runs down the
   wall face to z = 88 (20 down), and the hypotenuse slopes at 45 degrees between them.
   - On the long walls: centred at x = 10 (from x = 6 to x = 14), one on y = 70 (spanning
     y = 70 to 90) and one on y = -70 (spanning y = -70 to -90).
   - On the end walls: centred at y = 0 (from y = -4 to y = 4), one on x = 100 (spanning
     x = 100 to 120) and one on x = -100 (spanning x = -100 to -120).
7. **Main bearing bosses (2)**: two cylinders of diameter 80 on the main axis, the line parallel to
   Y through x = -40, z = 60. One sits on the +Y long wall and spans y = 54 to y = 82: it stands
   12 out from the outer wall face (y = 70) and 8 in from the inner wall face (y = 62). The other
   is its mirror image on the -Y wall, spanning y = -82 to y = -54. Both end faces of each boss
   are flat and perpendicular to Y.
8. **Main bore**: a through hole of diameter 52 on the main axis, through both main bosses and both
   long walls (y = -82 to y = 82).
9. **Main boss screw holes (4 per boss, 8 in all)**: blind holes of diameter 7, parallel to Y,
   14 deep with flat bottoms, drilled into the outer end face of each main boss (into y = 82 down
   to y = 68, and into y = -82 down to y = -68). On each face their centres lie on a circle of
   radius 33 centred on the main axis, at 0, 90, 180 and 270 degrees measured in the XZ plane from +X
   toward +Z. Centres (x, z): (-7, 60), (-40, 93), (-73, 60), (-40, 27). Both faces have the same
   four (x, z) positions.
10. **Secondary bearing bosses (2)**: two cylinders of diameter 60 on the secondary axis, the line
    parallel to Y through x = 50, z = 60, with the same Y spans as the main bosses: y = 54 to
    y = 82 and y = -82 to y = -54 (12 out from the outer wall face, 8 in from the inner wall
    face).
11. **Secondary bore**: a through hole of diameter 35 on the secondary axis, through both
    secondary bosses and both long walls (y = -82 to y = 82).
12. **Secondary boss screw holes (3 per boss, 6 in all)**: blind holes of diameter 6, parallel to
    Y, 12 deep with flat bottoms, drilled into the outer end face of each secondary boss (into
    y = 82 down to y = 70, and into y = -82 down to y = -70). On each face their centres lie on a
    circle of radius 24 centred on the secondary axis, at 90, 210 and 330 degrees measured in the XZ
    plane from +X toward +Z. Centres (x, z): (50, 84), (29.215, 48), (70.785, 48). Both faces have
    the same three (x, z) positions.
13. **Side-wall ribs (2)**: two flat rectangular ribs, one on the inner face of each long wall. Each
    is 6 thick along X (x = 7 to x = 13, centred at x = 10), stands 10 out from the inner wall face
    (y = 62 to y = 52, and y = -62 to y = -52), and rises from the top of the floor (z = 10) to a
    flat horizontal top at z = 96.
14. **End-wall ribs (4)**: four flat rectangular ribs, two on the inner face of each end wall. Each
    is 6 thick along Y, centred at y = 35 (y = 32 to 38) or y = -35 (y = -38 to -32), stands 10 out
    from the inner wall face (x = 92 to x = 82 on the +X wall, x = -92 to x = -82 on the -X wall),
    and rises from the top of the floor (z = 10) to a flat horizontal top at z = 96.
15. **Mounting feet (2)**: two flat plates 14 thick, from z = 0 to z = 14, their undersides flush
    with the floor underside, one standing out from each long wall. In plan (seen along -Z), the
    +Y foot's outline is the convex hull of the line segment from (x, y) = (-50, 70) to (50, 70)
    on the outer face of the +Y wall and the circle of radius 18 centred at (0, 100). So the
    outline is: that segment along the wall; two straight lines from (50, 70) and from (-50, 70),
    each tangent to the circle on the side away from the wall, touching it at (13.573, 111.822)
    and (-13.573, 111.822); and the arc of the circle between those two points around the far
    side, through (0, 118). The -Y foot is its mirror image: the hull of the segment from
    (-50, -70) to (50, -70) and the circle of radius 18 centred at (0, -100).
16. **Foot holes (2)**: a vertical through hole of diameter 16 through each foot (z = 0 to z = 14),
    centred at (x, y) = (0, 100) and (0, -100), concentric with the feet's end circles.
17. **Drain boss**: a cylinder of diameter 28 on the outside of the +X end wall, on the axis
    parallel to X through y = 0, z = 24, from the wall face x = 100 out to a flat end face at
    x = 112.
18. **Drain hole**: a through hole of diameter 14 on the drain boss axis (y = 0, z = 24), through
    the drain boss and the +X end wall, from x = 112 into the cavity at x = 92.
19. **Sight boss**: a cylinder of diameter 36 on the outside of the -X end wall, on the axis
    parallel to X through y = 0, z = 50, from the wall face x = -100 out to a flat end face at
    x = -106.
20. **Sight hole**: a through hole of diameter 20 on the sight boss axis (y = 0, z = 50), through
    the sight boss and the -X end wall, from x = -106 into the cavity at x = -92.

## Key parameters

- box outer size = 200 x 140 x 120 mm (x -100 to 100, y -70 to 70, z 0 to 120)
- box outer vertical corner radius = 10 mm
- wall thickness = 8 mm, floor thickness = 10 mm (floor top at z = 10 mm)
- cavity = x -92 to 92 mm, y -62 to 62 mm, z 10 to 120 mm, all cavity edges sharp
- flange outline = 240 x 180 mm (x -120 to 120, y -90 to 90), corner radius = 20 mm
- flange thickness = 12 mm (z 108 to 120 mm)
- flange top outer edge chamfer = 3 mm x 45 degrees
- flange bolt holes = 12, diameter 11 mm
- gussets = 4, thickness 8 mm, legs 20 mm and 20 mm (45 degrees), at x = 10 mm on the long walls and y = 0 on the end walls
- main axis = parallel to Y through x = -40 mm, z = 60 mm
- main boss diameter = 80 mm, main bore diameter = 52 mm
- secondary axis = parallel to Y through x = 50 mm, z = 60 mm
- secondary boss diameter = 60 mm, secondary bore diameter = 35 mm
- every boss spans |y| = 54 to 82 mm (12 mm outside, 8 mm inside the wall)
- main boss screw holes = 4 per boss, diameter 7 mm, depth 14 mm, radius 33 mm, at 0, 90, 180, 270 degrees from +X toward +Z
- secondary boss screw holes = 3 per boss, diameter 6 mm, depth 12 mm, radius 24 mm, at 90, 210, 330 degrees from +X toward +Z
- rib thickness = 6 mm, rib depth from wall = 10 mm, rib height = z 10 to 96 mm
- side-wall ribs at x = 10 mm; end-wall ribs at y = 35 mm and y = -35 mm
- foot thickness = 14 mm; foot segment = x -50 to 50 mm on the wall; foot circle radius = 18 mm at y = +-100 mm
- foot hole diameter = 16 mm
- drain boss = diameter 28 mm, x 100 to 112 mm, axis y = 0, z = 24 mm; drain hole diameter = 14 mm
- sight boss = diameter 36 mm, x -106 to -100 mm, axis y = 0, z = 50 mm; sight hole diameter = 20 mm
