# Hydraulic manifold block with a cartridge-valve cavity

A hydraulic manifold made as one solid rectangular block, with a 45 degree chamfer on all twelve
outer edges. Five counterbored ports are cut into it: two in the top face, two in the front face
and one in the right face. The right-face port has a four-hole flange bolt pattern around it. A
stepped cavity for a two-way cartridge valve goes down from the top face. Straight, flat-bottomed
drilled galleries run inward from the ports and meet each other or the cavity, forming two
separate fluid circuits:

- the pressure port P (front) feeds the cavity's middle step (the valve's side port). A gauge port
  MP (top) taps into the P gallery.
- the work port A (right) is drilled into the cavity's bottom step (the valve's nose port). So P
  and MP reach A only through the valve cavity.
- the tank port T (front) and the second tank port T2 (top) are joined by two galleries that meet
  at a corner. This circuit does not touch the other one.

Four counterbored mounting holes pass from the top face to the bottom face, and the bottom face has
two blind dowel holes. All dimensions are in millimetres. Every hole, gallery, counterbore and
cavity step in this part is a plain cylinder with a flat bottom (no drill-point cones), and every
step between two diameters is a flat shoulder square to the hole axis, unless a chamfer is stated.

## Coordinate system

- Origin: the bottom-front-left corner of the block (the corner of the block before the edge
  chamfers are cut).
- +X: to the right, along the 130 length. The left face is x = 0 and the right face is x = 130.
- +Y: from the front face toward the back, along the 100 depth. The front face is y = 0 and the
  back face is y = 100.
- +Z: up, along the 70 height. The bottom face is z = 0 and the top face is z = 70.

Positions on the top and bottom faces are given as (x, y). Positions on the front face are given
as (x, z). Positions on the right face are given as (y, z). Every depth is measured from the face
the feature enters.

## Features

1. **Block**: a rectangular block, x = 0 to 130, y = 0 to 100, z = 0 to 70.
2. **Edge chamfers**: all twelve outer edges of the block have a 2 x 45 degree chamfer, 2
   measured along each of the two faces that meet at the edge. At each of the eight corners, the
   three chamfers meet in a small triangular corner face.
3. **Cartridge cavity**: a stepped blind bore going down from the top face. Its axis is parallel
   to Z through (x, y) = (65, 60). It has three diameters, from the top down:
   - diameter 32, from the top face to depth 20 (z = 70 to 50)
   - diameter 25, from depth 20 to depth 38 (z = 50 to 32)
   - diameter 20, from depth 38 to depth 54 (z = 32 to 16)

   The steps are flat shoulders. The bottom is flat, at z = 16.
4. **Cavity mouth chamfer**: the edge where the diameter-32 bore meets the top face has a
   2 x 45 degree chamfer. So the mouth is 36 in diameter at z = 70, narrowing to 32 at z = 68.
5. **Port P (pressure)**: on the front face at (x, z) = (65, 41), axis parallel to Y. Counterbore
   diameter 26, depth 2. Port bore diameter 16, depth 18.
6. **Gallery P**: diameter 10, coaxial with port P, drilled from the front face in the +Y
   direction to depth 60. It ends at y = 60, on the cavity axis. It passes through the side of the
   cavity's diameter-25 step (it spans z = 36 to 46, inside z = 32 to 50) and ends inside the
   cavity.
7. **Port T (tank)**: on the front face at (x, z) = (30, 30), axis parallel to Y. Counterbore
   diameter 26, depth 2. Port bore diameter 16, depth 18.
8. **Gallery T**: diameter 10, coaxial with port T, drilled from the front face in the +Y
   direction to depth 70. It ends at y = 70, on the axis of gallery T2.
9. **Port MP (pressure gauge)**: on the top face at (x, y) = (65, 26), axis parallel to Z.
   Counterbore diameter 20, depth 2. Port bore diameter 12, depth 14.
10. **Gallery MP**: diameter 6, coaxial with port MP, drilled from the top face in the -Z
    direction to depth 29. It ends at z = 41, on the axis of gallery P, which it meets at
    (65, 26, 41).
11. **Port T2 (second tank port)**: on the top face at (x, y) = (30, 70), axis parallel to Z.
    Counterbore diameter 26, depth 2. Port bore diameter 16, depth 18.
12. **Gallery T2**: diameter 10, coaxial with port T2, drilled from the top face in the -Z
    direction to depth 40. It ends at z = 30, on the axis of gallery T. Galleries T and T2 meet in
    a corner at (30, 70, 30). Each one ends with its flat bottom on the other's axis.
13. **Port A (work port)**: on the right face at (y, z) = (60, 24), axis parallel to X. Counterbore
    diameter 26, depth 2. Port bore diameter 16, depth 18.
14. **Gallery A**: diameter 10, coaxial with port A, drilled from the right face in the -X
    direction to depth 65. It ends at x = 65, on the cavity axis. It passes through the side of the
    cavity's diameter-20 step (it spans z = 19 to 29, inside z = 16 to 32) and ends inside the
    cavity.
15. **Port A flange bolt holes**: four blind holes in the right face, with their axes parallel to
    X. Each is 6.8 in diameter and 14 deep (to x = 116). They lie on a circle of diameter 40 centred
    on the port A axis, at 45, 135, 225 and 315 degrees, measured in the right face from +Y toward
    +Z. Their centres in (y, z) are (74.142, 38.142), (45.858, 38.142), (45.858, 9.858) and
    (74.142, 9.858).
16. **Mounting holes**: four holes of diameter 9, through the full height from the top face to the
    bottom face, with axes parallel to Z, at (x, y) = (12, 12), (118, 12), (12, 88) and (118, 88).
17. **Mounting counterbores**: each mounting hole is counterbored from the top face with diameter
    15, depth 9. The floors are at z = 61.
18. **Dowel holes**: two blind holes in the bottom face, diameter 6 and depth 10 (to z = 10),
    with axes parallel to Z, at (x, y) = (40, 12) and (90, 88).

The block has no other openings. The left face (x = 0) and the back face (y = 100) are plain.

## Connections (these follow from the coordinates above)

- P to MP: gallery MP meets gallery P at (65, 26, 41).
- P to cavity: gallery P enters the cavity's diameter-25 step.
- A to cavity: gallery A enters the cavity's diameter-20 step.
- So P, MP and A form one connected passage network, joined through the cavity.
- T to T2: galleries T and T2 meet at (30, 70, 30). This network does not meet the first one.

## Key parameters

- block = 130 x 100 x 70 mm (x, y, z)
- outer edge chamfer = 2 mm x 45 degrees, all 12 edges
- cavity axis = (x, y) = (65, 60)
- cavity step 1 = diameter 32 mm, depth 0 to 20 mm
- cavity step 2 = diameter 25 mm, depth 20 to 38 mm
- cavity step 3 = diameter 20 mm, depth 38 to 54 mm (bottom at z = 16)
- cavity mouth chamfer = 2 mm x 45 degrees
- ports P, T, T2, A: counterbore = diameter 26 mm x 2 mm deep, bore = diameter 16 mm x 18 mm deep
- port MP: counterbore = diameter 20 mm x 2 mm deep, bore = diameter 12 mm x 14 mm deep
- port P = front face (x, z) = (65, 41); gallery diameter 10 mm, depth 60 mm
- port T = front face (x, z) = (30, 30); gallery diameter 10 mm, depth 70 mm
- port MP = top face (x, y) = (65, 26); gallery diameter 6 mm, depth 29 mm
- port T2 = top face (x, y) = (30, 70); gallery diameter 10 mm, depth 40 mm
- port A = right face (y, z) = (60, 24); gallery diameter 10 mm, depth 65 mm
- flange holes = 4 x diameter 6.8 mm, 14 mm deep, on a 40 mm circle round port A, at 45/135/225/315 degrees
- mounting holes = 4 x diameter 9 mm through, counterbore diameter 15 mm x 9 mm deep, at (12, 12), (118, 12), (12, 88), (118, 88)
- dowel holes = 2 x diameter 6 mm, 10 mm deep, in the bottom face at (40, 12) and (90, 88)
