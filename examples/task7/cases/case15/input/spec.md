# camshaft

A four-lobe camshaft machined as one solid piece from round bar, lying along the X axis. From the
drive end to the far end it carries: a plain drive-end stub with a closed keyway, a first bearing
journal, two cam lobes, a second bearing journal, two more cam lobes, a third bearing journal, a
round mounting flange with a ring of six bolt holes, and a short spigot with a plain axial hole in
its end. A plain round shaft core joins the journals, lobes and flange. Each cam lobe is a
flat-sided lobe whose outline is the convex hull of a base circle and a nose circle, and the four
lobes point in four directions 90 degrees apart. A radial oil hole crosses the middle journal, and
the two ends of the shaft carry a 45-degree chamfer. Every round section is coaxial with the X
axis. Every change of diameter is a sharp, square shoulder (a flat face perpendicular to X); there
are no fillets anywhere.

## Coordinate system

- Origin: the centre of the drive-end face. The drive-end face is the plane x = 0.
- +X: along the shaft axis, from the drive end toward the flange and spigot end. The shaft occupies
  x = 0 to x = 278.
- +Z: the direction in which the keyway opens and the nose of lobe 1 points.
- +Y: completes a right-handed system (X x Y = Z).
- Angles around the X axis are measured in the YZ plane from +Z toward +Y: 0 degrees = +Z,
  90 degrees = +Y, 180 degrees = -Z, 270 degrees = -Y. Seen from the +X end looking back toward the
  origin, with +Z up, +Y is to the right, so the angles increase clockwise in that view.

## Features

1. **Drive-end stub**: a cylinder of diameter 24 on the X axis, from x = 0 to x = 30.
2. **Keyway**: a closed keyway cut into the +Z side of the drive-end stub. Seen from above (looking
   along -Z), its outline is a slot with two straight parallel sides at y = -4 and y = +4 (width 8)
   joined by two full semicircular ends of radius 4 centred at (x = 9, y = 0) and (x = 21, y = 0),
   so the slot runs from x = 5 to x = 25 (length 20). Its side walls are vertical (parallel to Z).
   Its bottom is flat, in the plane z = 8, which is 4 below the top of the stub (z = 12). It is open
   upward through the cylindrical surface of the stub. Both ends of the keyway are closed: it does
   not reach the end face x = 0 or the shoulder at x = 30.
3. **Bearing journals (3)**: three cylinders of diameter 40 on the X axis, each 20 long: journal 1
   from x = 30 to x = 50, journal 2 from x = 130 to x = 150, journal 3 from x = 230 to x = 250.
   Journal 1 starts directly at the end of the drive-end stub (shoulder at x = 30).
4. **Shaft core**: a cylinder of diameter 26 on the X axis, from x = 50 to x = 260. It fills every
   gap between journal 1, the lobes, journal 2, journal 3 and the flange.
5. **Cam lobes (4)**: four lobes, each a prism with flat end faces perpendicular to X and its side
   surface parallel to X, 16 wide along X. The cross-section of every lobe, in a plane
   perpendicular to X, is the convex hull of two circles:
   - the base circle: radius 18, centred on the shaft axis;
   - the nose circle: radius 10, centred 16 from the shaft axis in the lobe's direction.

   So the outline is: the arc of the base circle on the side away from the nose (the heel), the
   arc of the nose circle around the tip, and the two external (outer) common tangent lines of the
   two circles, one on each side of the lobe's direction, joining the two arcs. The nose tip lies
   26 from the axis, 8 above the base circle. Each tangent line touches the base circle at the
   point 60 degrees either side of the lobe's direction (radius 18 from the axis) and touches the
   nose circle at the point 60 degrees either side of the lobe's direction as seen from the nose
   circle's centre (radius 10 from that centre). Positions and directions:
   - lobe 1: from x = 64 to x = 80, direction 0 degrees (nose toward +Z);
   - lobe 2: from x = 100 to x = 116, direction 90 degrees (nose toward +Y);
   - lobe 3: from x = 164 to x = 180, direction 180 degrees (nose toward -Z);
   - lobe 4: from x = 200 to x = 216, direction 270 degrees (nose toward -Y).
6. **Mounting flange**: a disc of diameter 70 on the X axis, from x = 260 to x = 270.
7. **Flange bolt holes (6)**: six through holes of diameter 8, parallel to X, through the full
   flange thickness (x = 260 to x = 270). Their centres lie on a circle of diameter 50 (radius 25)
   centred on the X axis, the first at 0 degrees (+Z) and then every 60 degrees. Centres as (y, z):
   (0, 25), (21.651, 12.5), (21.651, -12.5), (0, -25), (-21.651, -12.5), (-21.651, 12.5).
8. **Spigot**: a cylinder of diameter 30 on the X axis, from x = 270 to x = 278. Its end face
   x = 278 is the far end of the shaft.
9. **Axial hole**: a blind hole of diameter 10 on the X axis, drilled into the spigot end face
   x = 278, 25 deep, with a flat bottom at x = 253.
10. **Oil cross hole**: a through hole of diameter 6 along Y through journal 2. Its axis is the
    line x = 140, z = 0, so it passes through the shaft axis at the middle of journal 2, and it
    runs through the full journal diameter from y = -20 to y = 20.
11. **End chamfers (2)**: two 45-degree chamfers of size 3 (3 along X and 3 radially):
    - on the circular edge where the drive-end face (x = 0) meets the diameter-24 stub: the
      drive-end face shrinks to a disc of diameter 18, and the chamfer meets the stub cylinder at
      x = 3;
    - on the outer circular edge where the spigot end face (x = 278) meets the diameter-30
      spigot: the end face's outer edge shrinks to diameter 24, and the chamfer meets the spigot
      cylinder at x = 275. The edge of the diameter-10 axial hole is not chamfered.

## Key parameters

- overall length = 278 mm (x = 0 to x = 278)
- drive-end stub diameter = 24 mm, x = 0 to 30 mm
- keyway width = 8 mm, length = 20 mm (x = 5 to 25 mm), end radius = 4 mm, bottom at z = 8 mm (depth 4 mm)
- journal diameter = 40 mm, journal width = 20 mm
- journal 1 = x 30 to 50 mm, journal 2 = x 130 to 150 mm, journal 3 = x 230 to 250 mm
- shaft core diameter = 26 mm, x = 50 to 260 mm
- lobe base circle radius = 18 mm
- lobe nose circle radius = 10 mm
- centre distance, shaft axis to nose-circle centre = 16 mm
- nose tip radius = 26 mm (lift 8 mm)
- lobe width = 16 mm
- lobe 1 = x 64 to 80 mm at 0 degrees (+Z); lobe 2 = x 100 to 116 mm at 90 degrees (+Y)
- lobe 3 = x 164 to 180 mm at 180 degrees (-Z); lobe 4 = x 200 to 216 mm at 270 degrees (-Y)
- flange diameter = 70 mm, x = 260 to 270 mm
- flange bolt holes = 6, diameter 8 mm, bolt circle diameter 50 mm, first at +Z, every 60 degrees
- spigot diameter = 30 mm, x = 270 to 278 mm
- axial hole diameter = 10 mm, depth = 25 mm (flat bottom at x = 253 mm)
- oil cross hole diameter = 6 mm, along Y at x = 140 mm, z = 0
- end chamfers = 3 mm x 45 degrees, on the outer edges at x = 0 and x = 278 mm
