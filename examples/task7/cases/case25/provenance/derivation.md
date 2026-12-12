# x5_manifold_block (case20): derivation audit

How `spec.md` fixes every value in `examples/task7/cases/case20/provenance/reference.py`.
Frame (used below only, not in the brief): origin at the bottom-front-left corner, +X left to right,
+Y front to back, +Z up. Tags: **S** stated, **STD** standard, **REL** relation, **RULE** rule,
**ARI** arithmetic.

## Counts

| | words (body) | numbers (regex in BRIEF.md) | numbers counting the ones after Ø |
|---|---|---|---|
| full description | 1,539 | 245 | 245 |
| brief | 462 | 22 | 33 |

The regex treats `Ø` as a word character, so it does not count `Ø32`, `Ø25` and so on. Counting
them too gives 33, which is 13 % of 245.

## Envelope and edges

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| `LX, LY, LZ` | 130, 100, 70 | "130 long (left to right), 100 deep (front to back) and 70 high" | S |
| Handedness | right-handed | "Facing the front face, the right face is on your right and the top face is up". This fixes which side is right, so the part cannot be mirrored. | S |
| `EDGE_CH` | 2 × 45° on all 12 block edges | "All twelve outer edges of the block and the cavity mouth are chamfered 2 × 45°" | RULE (one rule covers both chamfers) |
| `CAV_MOUTH_CH` | 2 × 45° at the cavity mouth (Ø36 at z 70 to Ø32 at z 68) | the same rule | RULE |
| Everything else sharp, flat-bottomed, square shoulders, no drill points, axes normal to their faces | — | "Everything else is sharp; every bore is a flat-bottomed cylinder square to its face, with square shoulders." | RULE |

## Cartridge cavity

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| `CAV_XY[0]` | x = 65 | "its axis in the block's mid-length plane": 130 / 2 = 65 | REL + ARI |
| `CAV_XY[1]` | y = 60 | "60 from the front face" | S |
| `CAV_STEPS` | (Ø32, depth 20), (Ø25, depth 38), (Ø20, depth 54) | "From the top: Ø32 for 20, Ø25 for 18, then Ø20 for 16 to a flat floor". Depths are the running sums 20, 20 + 18 = 38 and 38 + 16 = 54. Step boundaries are at z = 70, 50, 32 and 16. | S + ARI |

The cavity is not checked against ISO 7368 or ISO 7789; the research could not obtain those tables. All
three diameters and lengths are stated.

## Ports (form)

The reference port form is **not** ISO 6149-1. For M16 × 1.5 that standard gives a spot face of at least 28
(wide) or 24 (narrow), d3 = 9 and L2 ≥ 15.5. A variant rebuilt toward those values scored 0.956. So the
brief states the counterbore and gallery diameters and gives the bore by a convention plus a rule.

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| Counterbore depth, all 5 ports | 2 | "a counterbore 2 deep" | S |
| Counterbore Ø, P/T/T2/A | 26 | "Ø26 on the M16 ports" | S |
| Counterbore Ø, MP | 20 | "Ø20 on MP" | S |
| Bore Ø, P/T/T2/A | 16 | "M16 ports … thread modelled as a plain bore at its major diameter": M16 major Ø = 16 | modelling convention (S) + STD (thread designation) |
| Bore Ø, MP | 12 | M12 major Ø = 12 | same |
| Bore depth, P/T/T2/A | 18 | "ending one thread diameter below the counterbore floor": 2 + 16 = 18 | RULE + ARI |
| Bore depth, MP | 14 | 2 + 12 = 14 | RULE + ARI |
| Gallery Ø, P/T/T2/A | 10 | "Ø10 from the M16 ports" | S |
| Gallery Ø, MP | 6 | "Ø6 from MP" | S |
| Gallery axis | coaxial with port, normal to the face | "Each gallery is coaxial with its port"; "square to its face" | REL |

## Ports (positions) and gallery depths

Two rules do most of the work here. (a) "Each gallery … ends exactly on the axis of the passage it meets:
the axes intersect, and its flat bottom lies on that axis." (b) P and A enter their cavity steps "at
that step's mid-height".

| Reference | Value | Derivation | Tag |
|---|---|---|---|
| P face | front | "P is on the front face" | S |
| P x | 65 | the gallery is parallel to Y and runs "radially" into the cavity, so its axis meets the cavity axis: x = 65 | REL |
| P z | 41 | middle (Ø25) step spans z = 50 to 32, mid-height (50 + 32) / 2 = 41 | REL + ARI |
| P gallery depth | 60 | ends on the cavity axis at y = 60: depth 60 from the front face | REL (a) |
| A face | right | "A (right face)" | S |
| A y | 60 | radial to the cavity ("the same way"): y = cavity y = 60 | REL |
| A z | 24 | bottom (Ø20) step spans z = 32 to 16, mid-height 24 | REL + ARI |
| A gallery depth | 65 | ends on the cavity axis at x = 65: 130 − 65 = 65 | REL (a) + ARI |
| MP face | top | "MP (top face)" | S |
| MP x | 65 | "directly above the P gallery": x = P x = 65 | REL |
| MP y | 26 | "26 from the front face" | S |
| MP gallery depth | 29 | "drops onto it", ends on the P axis at z = 41: 70 − 41 = 29 | REL (a) + ARI |
| T face, T2 face | front, top | "T (front face) and T2 (top face)" | S |
| Tank corner | (30, 70, 30) | "a corner 30 from the left, back and bottom faces": x = 30, y = 100 − 30 = 70, z = 30 | S (one number) + ARI |
| T position | (x, z) = (30, 30) | the T gallery is parallel to Y and passes through the corner | REL |
| T gallery depth | 70 | ends on T2's axis at y = 70 | REL (a) |
| T2 position | (x, y) = (30, 70) | the T2 gallery is parallel to Z and passes through the corner | REL |
| T2 gallery depth | 40 | ends on T's axis at z = 30: 70 − 30 = 40 | REL (a) + ARI |

Checks of the drilling against the full description:
- P (Ø10, z 36–46) lies inside the Ø25 step (z 32–50).
- A (Ø10, z 19–29) lies inside the Ø20 step (z 16–32).
- MP meets P at (65, 26, 41).
- T and T2 meet at (30, 70, 30), and that circuit does not touch the pressure circuit.

## Flange holes round A

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| `FL_D` | 6.8 | "M8 tapped holes, modelled at tap-drill diameter". The ISO 2306 tap drill for M8 × 1.25 is 6.8 (common rule d − P = 6.75; table drill 6.8; research notes, Q3). A reader who uses 6.75 still scores 1.0000 (measured below). | STD + modelling convention (S) |
| `FL_DEPTH` | 14 | "14 deep" | S |
| `FL_PCD` | 40 | "a Ø40 circle centred on A" | S + REL |
| Angular positions | 45/135/225/315° | "on the diagonals (45° to the block's edges)". The pattern is symmetric under 90° steps and mirrors, so no handedness is needed. Centres (60 ± 14.142, 24 ± 14.142), with 14.142 = 20 / √2. | REL + ARI |

## Mounting holes

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| `MOUNT_PTS` | (12, 12), (118, 12), (12, 88), (118, 88) | "one at each corner, each axis 12 from the two nearest vertical faces": 130 − 12 = 118, 100 − 12 = 88 | S (one number) + REL |
| `MOUNT_D` | 9 | "M8 medium clearance holes (ISO 273)". ISO 273 medium series, M8 = 9.0 (fine 8.4, coarse 10; Albany County Fasteners ISO 273 chart, research notes Q3). | STD |
| Through | full height | "through the block" | S |
| `MOUNT_CB_D` | 15 | ISO 4762 M8 head dk max = 13 (DIN EN ISO 4762 table at fasten.it/norms/norm/din_en_iso_4762, checked for this brief). "1 mm of clearance all round": 13 + 2 × 1 = 15 | STD + REL + ARI |
| `MOUNT_CB_DEPTH` | 9 (floors at z = 61) | ISO 4762 M8 head k max = 8 (same table). "sink it 1 mm below the top face": 8 + 1 = 9 | STD + REL + ARI |
| Counterbore side | top | "Top counterbores", and the screws hold the block "down through its top" | S |

## Dowel holes

| Reference | Value | How the brief fixes it | Tag |
|---|---|---|---|
| `DOWEL_D`, `DOWEL_DEPTH` | 6, 10 | "Two Ø6 holes, 10 deep, in the bottom face" | S |
| `DOWEL_PTS` | (40, 12), (90, 88) | "on the mounting-hole lines" gives y = 12 and y = 88; "one on the front line 40 from the left face" gives (40, 12); "the other on the back line 40 from the right face" gives (130 − 40, 88) = (90, 88). The diagonal choice is stated, because the other diagonal would be a mirror. | S (one number) + REL + ARI |

## Values stated although reasoning would be preferred

These are free design choices with no rule behind them in the reference:
- block 130 × 100 × 70;
- chamfer 2 × 45°;
- cavity position y 60, and all six cavity numbers;
- port counterbore depth 2 and diameters 26 and 20 (not ISO 6149-1);
- gallery diameters 10 and 6 (not ISO 6149-1 d3);
- MP y 26;
- tank corner inset 30;
- flange PCD 40 and depth 14;
- mounting inset 12;
- dowel Ø6, depth 10, end distance 40;
- the "1 mm" head clearance and sink, which together with ISO 4762 give 15 × 9.

## Check build and sensitivity

`check_x5_manifold_block.py` builds the part from the brief. It computes every derived position from the
stated values, as listed above, and exports `rebuild/x5_manifold_block.step`.
- Volume is 822,698.538, with 84 faces and 152 edges. All three equal the reference exactly.
- Gate: `uv run python tools/text2part/gate.py ref rebuild x5_manifold_block` gave
  `{"score": 1.0, "iou_term": 1.0, "topology": 1.0, "iou24": 1.0, "identical_by": "tessellation"}`.

Plausible misreadings, scored with `misreads/run_misreads.py` (output in `misreads/misreads.json`):

| Misreading | part_v1 |
|---|---|
| Head clearance taken on the diameter: counterbore Ø14 instead of Ø15 | 0.9907 (passes, barely) |
| Thread bore "one diameter" measured from the face: depth 16 / 12 instead of 18 / 14 | 0.9897 (fails) |
| Tap drill 6.75 instead of 6.8 | 1.0000 |

Two measurements from the research (`variants/log.txt`) also bear on the brief:
- Leaving out the edge breaks (block chamfers and mouth chamfer) scores 0.9831.
- Rebasing the ports toward ISO 6149-1 scores 0.9556.

So the chamfer rule and the stated port form are both necessary.
