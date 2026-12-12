# x2_impeller (case17): derivation of every reference value from the brief

Frame used below (the reference's): z = 0 on the back plate's rear face, +z toward the eye,
+x along the keyway centre line, polar angle θ counter-clockwise seen from +z. The brief fixes this
frame by its datums (axis, rear face, keyway centre line) and by "seen looking into the eye, the
impeller turns counter-clockwise" (so +θ is the rotation sense and "behind" is −θ).

Tags: **S** stated in the brief, **STD** named standard, **REL** stated relation, **RULE** one rule
covering several features, **ARI** arithmetic or geometry from stated quantities.

## Envelope and walls

| reference.py | value | how the brief fixes it | tag |
|---|---|---|---|
| `R_OUT` | 80 | "impeller diameter 160" → 160/2 | S + ARI |
| rim flush (plate, blade tips, shroud) | r 80 | "back plate, blade tips and shroud flush at the rim" | REL |
| `BP_Z` | 0 … 6 | rear face is the datum; "back plate … 6 thick" | RULE (walls 6) |
| `BL_Z` | 6 … 26 | "passages 20 wide between back plate and shroud": 6 + 20 | S + ARI |
| `SH_Z` | 26 … 32 | shroud 6 thick on top of the passage: 26 + 6 | RULE + ARI |
| `EYE_R` | 40 | "eye is half the impeller diameter": 160/2 = 80 → r 40 | REL + ARI |
| `NECK_R` | 46 | neck continues the eye (inner r 40), wall 6: 40 + 6 | REL + RULE + ARI |
| `NECK_TOP` | 44 | "front end 12 beyond the shroud's front face": 32 + 12 | S + ARI |
| coaxiality of plate, hub, nose, bore, shroud, eye, neck | | "every disc, tube and bore is coaxial with the rotation axis" | REL |

## Hub, bore, keyway, set screw

| reference.py | value | how the brief fixes it | tag |
|---|---|---|---|
| `BORE_R` | 12.5 | "keyed to a Ø25 shaft"; the shaft bore is the shaft size | S |
| `HUB_R` | 25 | "hub boss of twice the bore diameter": 2 × 25 = Ø50 → r 25 | REL + ARI |
| `HUB_Z0` | −30 | "projects 30 rearward from the back plate" (from the rear face, z 0) | S |
| `NOSE_R` | 20 | "Ø40 hub nose" | S |
| `NOSE_TOP` | 16 | "10 proud of the plate's front face": 6 + 10 | S + ARI |
| bore length | z −30 … 16 | "runs through boss, plate and nose" | REL |
| `KEY_W` | 8 | DIN 6885-1, shaft over 22 to 30 mm: key 8 × 7, b = 8 | STD (matches) |
| `KEY_DEPTH` | 3.3 (floor at x = 15.8) | DIN 6885-1, same row: hub groove depth t2 = 3.3 (shaft t1 = 4.0); dimension over bore and groove d + t2 = 28.3, so the flat floor is 28.3 − 12.5 = 15.8 from the axis. The reference's keyway has sharp floor corners; the brief's "all other edges sharp" covers DIN's small groove radius. | STD (matches) + RULE |
| keyway length | z −30 … 16 | "over its full length" | REL |
| keyway angular position | θ = 0 | it defines the keyway-centre-line datum | datum |
| `SET_D` | 6.8 | "M8 … tapped hole, modelled plain at tap-drill size": M8 × 1.25 coarse, tap drill 8 − 1.25 = 6.75 → standard drill 6.8 (ISO 2306 / every metric tap-drill chart) | STD (matches) + stated convention |
| `SET_Z` | −15 | "at mid-length of the boss": (0 + (−30))/2 | REL + ARI |
| set-screw direction and extent | axis y = 0, +x side, r 25 → keyway floor | "on the keyway centre line … from the boss's outside into the keyway only"; function: "bears on the key" | REL |

## Blades

| reference.py | value | how the brief fixes it | tag |
|---|---|---|---|
| `N` | 7 | "seven equally spaced": θk = k · 360°/7 | S + REL |
| `BL_R1` | 30 | "mid-line … starts at radius 30" | S |
| `BL_SWEEP` | 30 | "reaches the rim at a polar angle 30° behind its start, counted against the rotation" | S |
| sweep sense | θk − 30° | rotation CCW seen looking into the eye; "behind … against the rotation (backward-swept)" → clockwise going outward, seen from +z | chirality, S |
| phase | blade 0 at θ = 0 | "one blade starts on the keyway centre line" | REL |
| `BL_T` | 4, centred | "4 thick", "centred on a straight mid-line" | S |
| inner end | square to mid-line through A | "cut square to the mid-line at radius 30" | S |
| outer end | trimmed by r 80 | "trimmed by the rim" | REL |
| blade height | z 6 … 26, faces ∥ z | "span the passage", "parallel to the axis"; exposed inside the eye | REL |

Blade geometry the model has to derive (blade 0):
- A = (30, 0). B = (80 cos(−30°), 80 sin(−30°)) = (69.282, −40.000).
- AB = (39.282, −40.000), |AB| = 56.063, unit u = (0.70068, −0.71348), normal n = (0.71348, 0.70068).
- Side faces at ±2 along n. Inner-end corners A ± 2n = (31.427, 1.401) and (28.573, −1.401), at
  r = 31.458 and 28.607 (the full description quotes 31.46 and 28.61).
- The resulting blade angle from the tangent is 44.48° at the inlet (r 30) and 74.48° where the
  mid-line meets the rim. This is why the brief gives the wrap angle and not an outlet angle: the
  reference's 74.5° is far outside the usual 17–40° (KSB), so no "typical β2" would reproduce it, and
  neither angle is a round number. The check script prints these values.

## Rear face: pump-out vanes and balancing holes

| reference.py | value | how the brief fixes it | tag |
|---|---|---|---|
| vane count and phase | 7 on θk | "each centred on the radial line through a blade's inner end" (inner ends at θk) | REL |
| `VANE_W`, `VANE_H` | 5, 4 (z −4 … 0) | "5 wide, 4 tall", on the rear face | S |
| `VANE_R` | 32 … 76 | "from radius 32 to 4 short of the rim": 80 − 4 = 76; square ends ⊥ the ray | S + ARI |
| `BAL_D` | 8 | "Ø8" | S |
| `BAL_R` | 36 | "the circle that puts each hole's outer edge on the eye diameter": 40 − 8/2 | REL + ARI |
| `BAL_PHI` | 16.68° | "midway between the mid-lines of its two neighbouring blades where they cross that circle" | REL + ARI |
| hole depth | z 0 … 6 | "pierce the back plate" | REL |

Balancing-hole angle (k = 0):
- Point on blade 0's mid-line at radius 36: A + s u with s² + 2(A·u)s + |A|² − 36² = 0,
  A·u = 30 × 0.70068 = 21.020, so s = −21.020 + √(21.020² + 396) = 7.925.
  Point (35.553, −5.655), polar angle −9.037°.
- Blade 1's mid-line at r 36 is at −9.037 + 51.429 = 42.392°.
- Midway: (−9.037 + 42.392)/2 = 16.677°. The reference uses 16.68 (0.003° apart, 0.002 mm at r 36).
  Hole 0 centre (36 cos 16.68°, 36 sin 16.68°) = (34.485, 10.333).
- Clearances (not stated, follow from the above): hole to vane side ≥ 36 sin 16.68° − 2.5 − 4 = 3.8;
  hole edge to the nearest blade face 4.4 (blade k, trailing side) and 8.7 (blade k + 1), measured
  square to the faces; hole edge r 32 … 40, clear of the hub-root fillet (r 28).

## Edge breaks

One rule per kind ("every fillet R3, every chamfer 2 × 45°"), with the edges named:

| reference.py | edge | brief wording |
|---|---|---|
| `HUB_FILLET` 3 | r 25 / z 0, concave | "the hub-boss root" |
| `NECK_FILLET` 3 | r 46 / z 32, concave | "the eye-neck root" |
| `RIM_FILLET` 3 | r 80 / z 32, convex | "the shroud's outer front edge" |
| `HUB_CHAMFER` 2 | r 25 / z −30 | "outer edge of the boss's rear end" |
| `NOSE_CHAMFER` 2 | r 20 / z 16 | "outer edge … of the nose's front end" |
| `NECK_CHAMFER` 2 | r 40 / z 44 | "inner edge of the neck's front end" |
| every other edge sharp | nose root (r 20 / z 6), both back-plate rim edges, shroud rear rim edge, eye edge at z 26, blade and vane edges, bore, keyway, holes | "All other edges sharp; no draft." |

## Values stated although I would rather have left them to reasoning

No standard or relation in the reference fixes these, so they are stated once each: impeller
diameter 160; wall thickness 6 (one rule for plate, shroud and neck wall); passage width 20; neck
height 12; hub length 30; nose Ø40 and its 10 projection; blade inner radius 30, wrap 30° and
thickness 4; vane 5 × 4, start radius 32 and the 4 rim margin; balancing hole Ø8; R3 and 2 × 45°.

## Counts

- Full description: 1,727 words of body text, 215 numbers (regex in the authoring brief).
- Brief: 480 words of body text, 18 numbers by the regex (8.4 % of 215). The regex skips values
  glued to a letter (Ø25, Ø40, Ø8, R3, M8); counting those too gives 23 (10.7 %).

## Check build and scorer measurements (`check_x2_impeller.py`, built from the brief's values)

| build | part_v1 | iou24 |
|---|---|---|
| as briefed (`gate_check/x2_impeller.step`) | 1.0000 (identical by surface; volume 312127.116, 99 faces, 264 edges, same as gt.step) | 1.0000 |
| blades swept forward (mirror-image sweep) | 0.8218 | 0.8338 |
| whole pattern turned half a pitch from the keyway | 0.9927 | 0.9932 |
| balancing holes bisecting the blade roots (θk + 25.71°) instead of the mid-lines at r 36 | 0.9913 | 0.9919 |
| research notes: all edge breaks dropped | 0.9902 | 0.9909 |

Scored with `uv run python tools/text2part/gate.py <briefs/x2_impeller/gate_ref> <dir> x2_impeller`,
where `gate_ref/x2_impeller.step` is a copy of `examples/task7/cases/case17/gt/gt.step`.
