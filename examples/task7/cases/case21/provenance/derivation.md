# x1_valve_body (case16): how the brief fixes every value in reference.py

Frame used below: the same as reference.py. The origin is the body centre, +X is along the run, +Z is up the branch, +Y is towards the gauge boss, and the pad is on −Z.
Sources: **STATED** in the brief; **STD** from a named standard (table value and source given); **REL** a stated relation; **RULE** a stated rule covering several edges; **ARI** arithmetic from the above.

## Flanges: EN 1092-1 PN40 DN40, type 11 table (connection dimensions only)

Checked against the Wermac EN 1092-1 PN40 type 11 table (https://wermac.org/din/dim_wn_flg_pn40.html, fetched 2026-12-12). The DN40 row reads: OD 150, bolt circle 110, 4 holes Ø18 (M16), flange thickness 18, raised face Ø88 × 3, neck at flange 64, pipe 48.3 × 2.6, corner radius 6. The research-notes table agrees. The raised-face height is 2 for DN ≤ 32 and 3 for DN40–250.

| reference.py | value | source |
|---|---|---|
| FLANGE_R | 75 (OD 150) | STD, D = 150 |
| FLANGE_T | 18 | STD, type 11 thickness = 18 (the brief names the type 11 table explicitly) |
| RF_R, RF_H | 44, 3 (Ø88 × 3) | STD, d1 = 88, f1 = 3 |
| BC_R | 55 (PCD 110) | STD, K = 110 |
| BOLT_R | 9 (Ø18), 4 per flange | STD, L = 18, 4 × M16 |
| Not taken from the standard | hub Ø64, hub length, R6 hub radius, bore 43.1 | The brief says "nothing else" and "plain cylindrical neck (no hub taper)". The neck, bore and fillet are set separately (below). |

## Axial positions of the flanges

| reference.py | value | source |
|---|---|---|
| TIP | 128 | STATED: each raised face is 128 from the body centre (256 face-to-face across the run). "The three flanged ports are identical" gives the branch the same 128. |
| FACE | 125 | ARI: 128 − f1 = 128 − 3 |
| BACK | 107 | ARI: 125 − C = 125 − 18 |
| run flanges x = ±(107…125), branch z = 107…125 | | ARI + "identical" |
| raised faces x = ±(125…128), z = 125…128 | | ARI |

The raised-face top is pinned rather than the flange front face, because that is the valve's face-to-face datum (gasket faces). It is also the less sensitive choice (see the variant scores).

## Necks, body and bores

| reference.py | value | source |
|---|---|---|
| RUN_BORE_R | 20 (Ø40) | STATED as a convention ("run bore equals its DN"), DN40 → 40 |
| NECK_R | 30 (Ø60) | REL + ARI: one OD for both necks, with a 10 wall around the run bore, so 40 + 2 × 10 = 60. (The type-11 hub would be 64. That variant scores 0.949 in the research notes, hence the explicit "no hub taper".) |
| BODY_R | 60 (Ø120) | REL + ARI: the sphere is twice the neck diameter, 2 × 60 = 120, centred where the axes cross |
| BRANCH_BORE_R | 16 (Ø32) | REL: "the next smaller DN" in the DN series (… 25, 32, 40, 50 …) after 40 is 32, so the bore is 32 |
| branch bore z = 0…128 | | REL: from the raised face, "stops where it opens into the run bore". Any end depth with \|z\| ≤ 12 gives the same solid, because 16² + 12² = 20². |
| run neck x = −125…125; branch neck z = 0…125 | | REL: the neck joins the body to the flange. The inner start is hidden in the sphere: at r = 30 the sphere surface is at √(60² − 30²) = 51.96 < 107. |
| bolt-hole offset B = 38.891 at (±B, ±B) | | REL + ARI: "straddle the centre lines, 45° off both body centre planes containing the flange axis", so 55 · cos 45° = 38.891. For the run flanges that is (y, z) = (±B, ±B); for the branch flange (x, y) = (±B, ±B). |
| bolt holes span the flange thickness only | | STATED: "pass through the flange only". A through-all cut along X would hit the sphere, because a line 55 from the axis enters a R60 sphere. |

## Gauge port

| reference.py | value | source |
|---|---|---|
| PORT_BOSS_R | 15 (Ø30) | STATED |
| PORT_FACE | 80 | STATED: face 80 from the run axis. The axis passes through the body centre, square to the run and the branch, so it is the Y axis. |
| boss starts at y = 0 | | hidden inside the sphere (at r = 15 the sphere surface is at y = 58.09) |
| PORT_HOLE_R | 6 (Ø12) | STATED |
| hole y = 0…80 | | REL: "runs into the run bore". Any end with \|y\| ≤ √(20² − 6²) = 19.08 is the same. |
| side (+Y vs −Y) | | Immaterial. The part is mirror-symmetric about x = 0, so its mirror image across y = 0 equals R_z(180°) of the part. The brief says only "on one side". |

## Mounting stem, pad, holes, ribs

| reference.py | value | source |
|---|---|---|
| STEM_R | 25 (Ø50) | STATED, on the branch axis, from the body down to the pad |
| PAD_BOT | −95 | STATED: underside 95 below the run axis |
| PAD_TOP | −80 | ARI: −95 + 15 (pad 15 thick, STATED) |
| PAD_HOLE_X, PAD_HOLE_Y | 40, 25 | ARI: 80 × 50 rectangle centred under the stem, 80 along the run (STATED), so ±40, ±25 |
| PAD_X, PAD_Y | 110, 80 | ARI: the outline is offset 15 from the hole centres, so 80 + 2·15 = 110 and 50 + 2·15 = 80 |
| PAD_CORNER_R | 15 | REL: the corners are concentric with the holes, at an offset of 15, so R15 |
| PAD_HOLE_R | 5.5 (Ø11) | STD: ISO 273 medium series for M10 is 11 (fine 10.5, coarse 12) |
| CBORE_R, CBORE_D | 10, 3 (Ø20 × 3) | STATED; "into the pad's upper face" (z = −80 … −83). Not the DIN 974 / ISO 4762 value (Ø18 for M10), so it is stated. |
| RIB_T | 10 | STATED |
| rib planes y = 0 (±X ribs) and x = 0 (±Y ribs) | | REL: centred on the vertical planes through the run axis (y = 0) and the gauge axis (x = 0), one on each side |
| RIB_FOOT | 35 | ARI: the rib runs 10 out from the stem along the pad, so 25 + 10 = 35 |
| RIB_APEX | −10 | ARI: in the centre plane the rib meets the stem 20 up, at (r, z) = (25, −60). Its flat top runs through (35, −80) and (25, −60), a slope of 2 per 1. Produced to r = 0, that line gives z = −80 + 2 · 35 = −10. The reference's triangle (0, −80), (35, −80), (0, −10) is this line. The part inside the stem merges with it. |

If a builder starts the triangle at the stem surface (r = 25) instead of the axis, the slivers between the cylinder and the plane r = 25 at the rib sides are missing (about 34 mm³ per rib). That scores 0.9997 (variant below).

## Edge breaks (RULE, each stated once)

| reference.py | value | source |
|---|---|---|
| NECK_FILLET | R5 on the 3 neck/flange-back circles (r 30 at x = ±107, z = 107) | RULE: "each neck meets the back of its flange with an R5 fillet". Not the type 11 R6, which the brief excludes. |
| RIM_CH | 2 × 45° on the 3 outer edges of the flange front faces (r 75 at x = ±125, z = 125) | RULE |
| BORE_CH | 2 × 45° on the run bore mouths (r 20 at x = ±128) and the branch bore mouth (r 16 at z = 128) | RULE ("each run and branch bore mouth in its raised face") |
| everything else sharp, including the gauge hole and raised-face rims | | RULE |

## Values I had to state although reasoning would be nicer

- **Face position 128.** No standard. EN 558 face-to-face for a DN40 PN40 valve does not give 256.
- **Neck wall 10.** It gives the neck Ø60. The reference neck departs from the type 11 hub of Ø64.
- **Sphere relation.** "Twice the neck diameter" is a stated proportion.
- **Branch bore, "next smaller DN".** This is a stated convention, though the model must know the DN series.
- **Run bore "equals its DN".** A stated convention. Type 11 would give the pipe ID 43.1.
- **Gauge boss.** Ø30, face 80, hole Ø12. A G1/4 tap drill is 11.8 and M14×1.5 is 12.5, so no standard matches.
- **Stem Ø50, pad 15 thick, mounting face 95 below the axis.**
- **Hole rectangle 80 × 50 and outline offset 15.**
- **Counterbore Ø20 × 3.**
- **Ribs.** 10 thick, 10 out, 20 up.
- **Edge breaks.** R5 and 2 × 45°.

## Verification

`check_x1_valve_body.py` builds the part from the brief's values by a different modelling route: revolved port profiles with the rim chamfer in the profile, and `Workplane` cuts. Its volume is 2,057,839.8 mm³ against the reference's 2,057,838.1 mm³. The bounding box is identical, (−128, −75, −95) to (128, 80, 128).

Gate: `uv run python tools/text2part/gate.py <ref dir> <check dir> x1_valve_body`.

| build | part_v1 | iou_term | note |
|---|---|---|---|
| brief as written (`check/`) | **1.0000** | 1.0000 | identical_by surface |
| rib drawn from the stem surface (`var_rib_from_stem/`) | 0.9997 | 0.9996 | alternative reading, harmless |
| neck fillet R6, the type 11 radius (`var_r6/`) | 0.9990 | 0.9987 | harmless |
| flange thickness 16 instead of 18 (`var_thick16/`) | 0.9842 | 0.9803 | **fails**: wrong standard row |
| raised face 2 high instead of 3, raised face kept at 128 (`var_rf2/`) | 0.9577 | 0.9472 | **fails**: the DN32 f1 |
| raised face 2 high, flange front kept at 125 (`var_rf2_front/`) | 0.9343 | 0.9179 | worse; this is why the brief pins the raised face |

The flange table values carry the risk. A model must read the PN40 DN40 row exactly, including C = 18 and f1 = 3: a 1 mm slip in f1 or a 2 mm slip in C fails the gate. Everything else is stated or follows by short arithmetic.

## Counts

- Brief: 474 words of body text (492 with headings), 21 numbers by `re.findall(r"(?<![\w.])\d+(?:\.\d+)?", text)`. The regex skips numerals glued to a letter (Ø30, DN40, M10, R5, PN40); counting every numeral gives 32.
- Full description: 1,577 words, 218 numbers by the same regex. 21 / 218 = 9.6 %, under the 25 % cap.
