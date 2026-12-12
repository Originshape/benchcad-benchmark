# x4_conrod_ibeam (case19): derivation audit

Never shown to models. For every feature and dimension in `provenance/reference.py`, how the brief
(`spec.md`) fixes it. Kinds: STATED, STD (standard), REL (relation), RULE, ARI (arithmetic).

## Frame mapping

The brief gives no coordinates. Taking origin on A in B, +X along C toward the small end, +Z out of
the front (counterbored) face, the brief's view "square onto the front face, small end to the
right" has +X right and the viewer on +Z, so "up" is +Y = Z × X. That is the reference frame
exactly: counterbores on +Z, squirt hole on +Y. The brief's two symmetry statements (about B except
the counterbores; about the plane through C normal to B except the squirt hole) match the
reference's two mirror planes z = 0 and y = 0 and their stated exceptions.

## Parameters of reference.py

| reference.py | value | how the brief fixes it | kind |
|---|---|---|---|
| `L` | 150 | "C … 150 long" | STATED |
| `R1` | 34 (Ø68) | "Big end Ø68" | STATED |
| `R2` | 18 (Ø36) | "Small end Ø36" | STATED |
| `T_BIG` | 26, z ±13 | "26 thick" + symmetric about B | STATED + REL |
| `T_SMALL` | 24, z ±12 | "24 thick" + symmetric about B | STATED + REL |
| `T_SHANK` | 18, z ±9 | "Shank. 18 thick" + symmetric about B | STATED + REL |
| `D_BIG_BORE` | 48 | "bore Ø48" (on A) | STATED |
| `D_SMALL_BORE` | 22 | "bore Ø22" (on the small-end axis, parallel to A, 150 along C) | STATED + REL |
| `WALL` | 6 | "its sides run 6 inside the flanks" (land 6) | STATED |
| `RP1` | 40 | pocket end "concentric with the eyes, 6 out from each eye's outer cylinder": 34 + 6 = 40 | REL + ARI |
| `RP2` | 24 | same rule at the small end: 18 + 6 = 24 | REL + ARI |
| `POCKET_DEPTH` | 5 (floors z ±4) | web 8 between the floors, shank 18, symmetric: (18 − 8)/2 = 5; floors at ±4 | ARI + REL |
| `POCKET_CORNER_R` | 6 | "four plan corners are rounded R6, tangent to both sides" | STATED |
| `POCKET_FLOOR_R` | 3 | "floor meets the walls in an R3 round all the way round" | STATED |
| `BOSS_X` | −10 | "10 behind A (away from the small end)" | STATED |
| `BOSS_Y` | ±40 | "40 either side of C" | STATED |
| `BOSS_R` | 10 (Ø20) | "Two Ø20 bosses" | STATED |
| boss height | z ±13 | "as thick as the big-end eye" + symmetric about B | REL |
| `BOLT_D` | 9 | "M8 medium clearance hole (ISO 273)": ISO 273 for M8 gives fine 8.4, medium 9, coarse 10; reference 9.0 matches medium exactly. Through, coaxial with the boss ("through it on its axis") | STD + REL |
| `CB_D` | 14 | "counterbored Ø14" | STATED |
| `CB_DEPTH` | 3 (floor z = 10) | "× 3 deep on the front face only": 13 − 3 = 10 | STATED + ARI |
| `BOSS_FILLET` | 3 | "the four vertical re-entrant edges where the bosses meet the big-end eye are filleted R3" | RULE |
| `PAD_X0` | −42 | "flat end face, normal to C, lies 42 from A", on the side away from the small end | STATED |
| `PAD_X1` | −30 | not needed: "inward it runs into the eye". Any inner end between x = −30.984 (= −√(34² − 14²), where the pad's corners at y = ±14 enter the eye) and x = −24 (the bore) gives the same solid, because that part of the pad lies inside the eye, which is thicker (±13 vs ±9). The check build uses −29.98 and scores 1.0 | REL (free but invisible) |
| `PAD_HALF_Y` | 14 | "28 wide", "on C" (symmetric about the plane through C) | STATED + REL |
| pad height | z ±9 | "as thick as the shank" + symmetric about B | REL |
| `CH_BIG`, `CH_SMALL` | 2 × 45° | "Both ends of both bores are chamfered 2 × 45°" | RULE |
| `GROOVE_D` | 54 | "3 deep" in the Ø48 bore: 48 + 2 × 3 = 54 | ARI |
| `GROOVE_W` | 5, z ±2.5 | "5 wide" + symmetric about B | STATED + REL |
| `SQUIRT_D` | 4 | "A single Ø4 squirt hole" | STATED |
| `SQUIRT_ANG` | 45°, direction (1, 1, 0) | "axis lies in B, passes through A at 45° to C, leans toward the small end (+X) and exits the upper flank (+Y)" | STATED + chirality |
| squirt extent | from the bore outward only | "runs from the bore … exits the upper flank"; "single" excludes the opposite direction | REL |
| `OIL_D` | 5 | "A single Ø5 radial hole" | STATED |
| oil hole axis/extent | X axis, x 150 → 168 | "on C, from the small-end bore out through the crown of the eye (its point farthest from the big end)": breaks out at 150 + 18 = 168 | REL + ARI |

## Derived geometry the model must work out

**Shank flanks (external tangents).** "Convex hull of the two eye circles; flanks on the two
external tangent lines." For circles r1 = 34 at (0, 0) and r2 = 18 at (150, 0), the upper external
tangent has unit normal n = (sin α, cos α) with sin α = (r1 − r2)/L = 16/150 = 0.106667,
cos α = √(1 − sin²α) = 0.994295. The line is n · p = 34 (distance 34 from the big centre; distance
34 − 0.106667 × 150 = 18 from the small centre). Tangent points: big circle r1 n = (3.627, 33.806);
small circle (150, 0) + r2 n = (151.920, 17.897). The lower flank is the mirror in the plane through
C (y → −y). Reference: `T1u`, `T2u` identical.

**Pocket outline.**
- Sides: the flank moved 6 inward, n · p = 34 − 6 = 28 (and its mirror).
- Big-end arc: R = 34 + 6 = 40 about A, on the side facing the small end. Intersection with the
  side line: 40 sin(t + α) = 28, with α = asin 0.106667 = 6.123°; t + α = asin 0.7 = 44.427°, so
  t = 38.304°, point (31.389, 24.793).
- Small-end arc: R = 18 + 6 = 24 about (150, 0), on the side facing the big end:
  0.106667 × 150 + 24 sin(t + α) = 28, so sin(t + α) = 0.5. The branch facing the big end is
  t + α = 150°, t = 143.877°, point (130.614, 14.149).
- Corners: the four line–arc corners are rounded R6 tangent to both pieces. Then the floor edge is
  rounded R3 all round, the corner rounds included. Depth 5, so 2 of vertical wall remains above
  the R3.
- Check that the pockets stay off the eyes: the end arcs sit 6 outside the eye cylinders by
  construction.

These match the full description's points (31.389, 24.793) and (130.614, 14.149).

**Squirt-hole breakout.** The axis y = x in B meets the upper flank 0.106667 x + 0.994295 y = 34 at
x = y = 34 / 1.100962 = 30.882. That is the full description's (30.882, 30.882, 0). The hole runs at
z 0 ± 2, inside the web (floors at ±4), so it never opens into a pocket. It crosses the oil groove
(Ø54) on the way out.

**Boss–eye fillet edges.** Boss centre (−10, 40), d = √(10² + 40²) = 41.231, at bearing
104.036°. The eye circle (R34) and boss circle (R10) intersect where
cos φ = (34² + d² − 10²)/(2 · 34 · d) = 2756/2803.7 = 0.98298, so φ = 10.585°. The edges are at
bearings 93.451° and 114.621°: (−2.047, 33.938) and (−14.165, 30.909), and their mirrors in y. That
makes four vertical concave edges over z ±13, as the full description says. The bosses do not
reach the shank. The boss centre is 0.106667 × (−10) + 0.994295 × 40 − 34 = 4.705 outside the
flank line, but the boss spans only x ≤ 0, and the flank starts at x = 3.627. The bosses do not
reach the pad either (the pad is |y| ≤ 14, the bosses |y| ≥ 30). So "the four … re-entrant edges"
is unambiguous.

**Counterbore clearance.** The Ø14 counterbore on a boss at 41.231 from A reaches 41.231 − 7 =
34.231 from A, just outside the eye cylinder (34). It stays inside the boss (radius 7 < 10), so it
does not touch the fillets.

**Overall extents (consequence, not stated).** x −42 (pad face) to 168 (small-end crown); y ±50
(40 + 10, bosses); z ±13.

## Standards relied on

- ISO 273 clearance holes, M8: fine 8.4 / medium 9 / coarse 10. The reference has 9.0, so it
  matches "medium" exactly. This is the only standard cited.
- Not cited: the Ø14 × 3 counterbore. An ISO 4762 M8 head is 8 tall, so a 3-deep counterbore is a
  spot face, not a head counterbore. The DIN 974-1 M8 value (about 15) is unverified and differs.
  Both values are stated.

## Stated values that admit no derivation

150, Ø68 × 26, Ø36 × 24, Ø48, Ø22, 18, web 8, land 6, R6, R3 (pocket floor), Ø20 bosses at 40 / 10,
Ø14 × 3, R3 (boss fillets), pad 28 wide and 42 from A, groove 3 × 5, Ø4 at 45°, Ø5, chamfer 2 × 45°.
Each is a free design choice in the reference, with no standard or proportion rule that
reproduces it. The research notes found that the textbook I-section proportions (B = 4t, H = 5t)
do not match this reference.

## Checks run

- `check_x4_conrod_ibeam.py` builds the part from the brief's statements, deriving the tangent
  points, pocket ends and fillet edges as above. Scored with
  `uv run python tools/text2part/gate.py <ref> <rebuild> x4_conrod_ibeam`:
  score 1.0, iou_term 1.0, topology 1.0, identical by tessellation. Volume 141567.199; bbox
  (−42, −50, −13) to (168, 50, 13); 74 faces, 175 edges.
- Chirality probe: the same build mirrored in y = 0 (squirt hole on the wrong flank, counterbores
  kept) scores 0.9985. A handedness slip alone would still pass the gate.
- Research measurement (`variants/19_nocosmetic`): leaving out the boss fillets, the pocket corner
  R6, the floor R3 and the bore chamfers scores 0.9767 (fails). Hence the "Edge breaks" rules and
  the pocket-round sentence.
