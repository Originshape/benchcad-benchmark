# x3_gearbox_housing: derivation (never shown to models)

Case18, gearbox housing. Reference: `examples/task7/cases/case18/provenance/reference.py`.
The brief's frame for this audit is the reference's: origin at the centre of the underside, +X toward
the drain end, Y across the width, Z up. The brief itself names no axes. It states one mirror plane
(the longitudinal centre plane, y = 0), and an arrangement given only by relations ("the drain is at
the secondary shaft's end"). Because the part has a mirror plane, its mirror image is a proper
rotation of it (reflection about x = 0 composed with the y = 0 symmetry is a 180 deg turn about Z),
so the scorer's rule against mirrors does not bite. What must be fixed is the arrangement of the
features, and the brief fixes it by relations.

Legend: **S** stated, **STD** standard, **REL** relation, **RULE** single rule, **ARI** arithmetic.

## Body and shell

| Reference | Value | How the brief fixes it |
|---|---|---|
| `L, W, H` | 200, 140, 120 | S |
| `BOX_R` | 10 (vertical outer corners, full height) | S ("vertical outside corners R10") |
| `WALL`, `FLOOR` | 8, 10, so cavity x ±92, y ±62, z 10..120 | S. "sharp-cornered rectangular pocket" fixes the plain box cavity (no shell offset of the R10 corners) and the sharp floor edges |
| Top is one flat ring at z 120 | | REL: the flange is flush with the joint face, which is the box's top |

## Flange

| Reference | Value | How the brief fixes it |
|---|---|---|
| `FL_T` | 12, z 108..120 | S + REL (flush with the joint face) |
| `FL_L, FL_W` | 240 × 180 | ARI: 200 + 2·20, 140 + 2·20 |
| `FL_R` | 20, centres (±100, ±70) | REL: the true offset of a sharp rectangle has arcs of the offset radius about its corners; the brief also says "corner arcs centred on the box corners". R = 20. (It is NOT the offset of the R10 box, which would give R30; the research notes flag this) |
| `FL_CHAMFER` | 3 × 45° on the outer top edge loop, arcs included | S ("outer top edge chamfered 3 × 45° all round"); the cavity edge is not "outer" |
| `FL_HOLE_D` | 11 | STD: ISO 273 medium clearance for M10 = 11.0 (fine 10.5, coarse 12; Albany County Fasteners reproduction of ISO 273, cited in the research notes Q3) |
| Hole y on long sides | ±80 | REL: overhang mid-line = 70 + 20/2 |
| Hole x on long sides | −75, −25, 25, 75 | ARI: box length 200 in 4 bays of 50; bay centres −100 + 25 + 50k |
| Hole x on ends | ±110 | REL: 100 + 20/2 |
| Hole y on ends | ±35 | ARI: width 140 in 2 bays of 70; centres −70 + 35, 35 |
| Hole count | 12 | S (and 4 + 4 + 2 + 2 from the bays) |

## Gussets

| Reference | Value | How the brief fixes it |
|---|---|---|
| `GUSSET_T` | 8 | REL: "as thick as the wall" |
| `GUSSET_LEG` | 20 horizontal, 20 vertical | REL + ARI: the upper leg spans the flange underside from wall to edge = overhang 20; 45° hypotenuse makes the vertical leg 20 too (z 108 down to 88) |
| Right angle at wall / flange underside | | REL: "fill the angle under the flange", "square to [the wall]" |
| Long-wall gusset plane x = 10 (x 6..14) | | REL + ARI: main boss rim at x = −40 + 40 = 0, secondary rim at 50 − 30 = 20 (see bearings); midway across the gap = 10 |
| End-wall gusset plane y = 0 (y −4..4) | | REL: on the centre plane |

## Bearing axes, bosses, bores

| Reference | Value | How the brief fixes it |
|---|---|---|
| Axes parallel to Y | | REL: "square to the long walls" |
| `MAIN_Z = SEC_Z` | 60 | REL: half the box height, 120/2 |
| `MAIN_BORE` | 52 | STD: 6205 deep-groove ball bearing, 25 × 52 × 15 (ISO 15 / DIN 625; igus and Miki Pulley tables in research Q3); bore = bearing OD, plain |
| `SEC_BORE` | 35 | STD: 6202, 15 × 35 × 11; bore = OD |
| Bores through y −82..82 | | S ("through both walls"; the bosses are on the bores) |
| `MAIN_D`, `SEC_D` | 80, 60 | S |
| `BOSS_Y_IN, BOSS_Y_OUT` | 54, 82 | S + ARI: 12 proud of the outer face (70 + 12 = 82), 8 proud of the inner face (62 − 8 = 54). The inner part stays in the cavity (stated "8 inside") |
| `MAIN_X` | −40 | REL + ARI: main boss rim 12 short of the inside face of the −X end wall: −92 + 12 + 80/2 = −40 |
| `SEC_X` | 50 | REL + ARI: 92 − 12 − 60/2 = 50. Cross-check stated in the brief: 50 − (−40) = 90 |
| Main at −X, secondary at +X | | REL: "toward opposite ends"; the absolute side is free (mirror plane), and the drain/sight are tied to it by "at the secondary shaft's end" |
| Flat end faces perpendicular to Y | | S ("flat-faced boss coaxial with each bore") |

## Cover screw holes (blind, flat bottom, outer boss faces, both sides)

| Reference | Value | How the brief fixes it |
|---|---|---|
| `MAIN_HOLE_D`, `SEC_HOLE_D` | 7, 6 | S. Neither is an M-thread tap drill (M8 6.8, M6 5.0), so no standard is cited |
| `MAIN_HOLE_DEPTH` | 14, y 82 → 68 | RULE: twice the diameter, 2 × 7 |
| `SEC_HOLE_DEPTH` | 12, y 82 → 70 | RULE: 2 × 6 |
| `MAIN_HOLE_R` | 33 | RULE + ARI: hole edge half a diameter in from the rim, so centre radius = R − d/2 − d/2 = R − d = 40 − 7 = 33 |
| `SEC_HOLE_R` | 24 | same rule: 30 − 6 = 24. (The "midway between bore and rim" rule gives 23.75 here and is not used; it does give 33 for the main boss) |
| `MAIN_HOLE_ANG` | 0, 90, 180, 270 from +X toward +Z | S: "on the horizontal and vertical lines through the axis" → (−7, 60), (−40, 93), (−73, 60), (−40, 27) |
| `SEC_HOLE_ANG` | 90, 210, 330 | S: "one directly above the axis, the others 120° either side" → (50, 84), (29.215, 48), (70.785, 48). Symmetric about the vertical, so no handedness |
| Count | 4 per main boss, 3 per secondary, both walls | S |

## Ribs

| Reference | Value | How the brief fixes it |
|---|---|---|
| `RIB_T`, `RIB_DEPTH` | 6, 10 | S |
| Rib base z 10 | | REL: stand on the floor |
| `RIB_TOP` | 96 | S + ARI: 24 below the joint face, 120 − 24 |
| Side ribs at x = 10 (x 7..13), y ±62 → ±52 | | REL: in the plane of that wall's gusset (x = 10, derived above); against the inner wall face, 10 deep |
| End ribs at y = ±35 (y 32..38 etc.), x ±92 → ±82 | | REL: in line with that end's flange holes (y = ±35, derived above) |
| Count 6 | | S |

## Feet

| Reference | Value | How the brief fixes it |
|---|---|---|
| `FOOT_T` | 14, z 0..14 | S + REL (flush with the underside) |
| `FOOT_HALF` | segment x −50..50 on the wall face y = ±70 | S (100 long) + REL (centred on the box's mid-length, x = 0) |
| `FOOT_R` | 18 | S |
| `FOOT_CY` | ±100 | REL + ARI: 10 beyond the flange edge: 70 + 20 + 10 = 100, on the same centre line x = 0 |
| Outline | convex hull; tangent points (±13.573, 111.822) | S ("convex hull") + ARI: from (50, 70) to the circle (0, 100) r 18: d = √(50² + 30²) = 58.310; tangent angle about the circle centre = atan2(−30, 50) + acos(18/58.310) = −30.96° + 72.02° = 41.06°, point (18 cos 41.06°, 100 + 18 sin 41.06°) = (13.573, 111.822) |
| `FOOT_HOLE_D` | 16, concentric | S + REL. Not ISO 273 (M14 coarse 16.5, M16 fine 17), so stated |

## Drain and sight

| Reference | Value | How the brief fixes it |
|---|---|---|
| Drain on +X end wall | | REL: at the secondary shaft's end (secondary axis x = 50) |
| `DRAIN_Y`, `SIGHT_Y` | 0 | REL: on the centre plane |
| `DRAIN_D`, `DRAIN_LEN` | 28, 12 (x 100..112) | S |
| `DRAIN_Z` | 24 | REL + ARI: underside level with the floor top: 10 + 28/2 = 24. (The research's "drain axis at floor level" variant, z 17, scores 0.9943; the tangent relation gives the reference value exactly) |
| `DRAIN_HOLE_D` | 14, x 112 → 92 | S + REL (through boss and wall into the cavity) |
| Sight on −X end wall | | REL: "at the other end" |
| `SIGHT_D`, `SIGHT_LEN`, `SIGHT_Z` | 36, 6 (x −106..−100), 50 | S |
| `SIGHT_HOLE_D` | 20, x −106 → −92 | S + REL |

## Edges

"Edges sharp unless stated" plus the three stated breaks: R10 box corners (S), R20 flange corners
(REL, the offset arcs), 3 × 45° flange top outer chamfer (S). The research measured that dropping the
chamfer alone costs 0.2 % and dropping all three costs 0.8 % (0.9919), so all are stated.

## Values stated that I would rather have left to reasoning

Box 200 × 140 × 120, R10, wall 8, floor 10, flange 12 thick and 20 overhang, chamfer 3, boss Ø80
and Ø60, projections 12 and 8, rim clearance 12, screw holes Ø7 and Ø6 (not tap drills), rib 6, 10
and drop 24, foot 14 thick, 100 segment, R18, 10 beyond the flange edge, foot hole Ø16 (not ISO
273), drain Ø28 × 12 with Ø14 hole, sight Ø36 × 6 at height 50 with Ø20 hole. No gearbox-housing
standard exists (research Q3), so these are free design choices.

## Counts

- Brief: 492 words in the file (489 body words after the title line); 27 numbers by the benchmark
  regex `(?<![\w.])\d+(?:\.\d+)?`. The regex skips numbers glued to a letter (R10, M10, Ø80 ...);
  counting every digit group gives 39.
- Full description: 2,293 words, 367 numbers. 27 / 367 = 7.4 % (39 / 367 = 10.6 %).

## Check build

`check_x3_gearbox_housing.py` derives every position from the brief's values (bays, offset with
`offset2D(..., "arc")`, rim clearance, R − d, 2d, 10 + 14, 70 + 20 + 10) rather than copying the
reference. Result: volume 1,252,425.602 (reference 1,252,425.602), bbox (−120, −118, 0)–(120, 118,
120), 147 faces and 344 edges, both identical to the reference. Gate
(`tools/text2part/gate.py ref/ . x3_gearbox_housing`): score 1.0, iou_term 1.0, topology 1.0,
identical_by surface.
