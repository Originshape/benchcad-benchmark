# T7 dev samples: written specification -> part

Twenty-five open cases for `t7_text2part`: five in each difficulty tier, and five briefs
of the extreme parts (below). The model gets one file, `spec.md`, whose text is also in
its first message: a description of a part and its dimensions in mm. It writes a CadQuery program that builds the part, and the solid is
scored against `gt/gt.step` with `part_v1` exactly as T1 scores a part (orientation free).
No image is shown on this task, so a text-only model and a vision model take the same task.

| case | tier | part | what it exercises | text-only rebuild | reference (round trip) | floor |
|---|---|---|---|---|---|---|
| case01 | easy | five-tiered front step | one extruded side profile | 1.0 | 1.0 | 0.2 |
| case02 | easy | smooth shaft | six coaxial cylinders | 1.0 | 1.0 | 0.2 |
| case03 | easy | connecting rod | a 2-D outline with two holes, extruded | 1.0 | 1.0 | 0.022 |
| case04 | easy | rectangular drawer | a box shelled from the top | 1.0 | 1.0 | 0.2 |
| case05 | easy | water cup | a cylinder shelled from the top | 1.0 | 1.0 | 0.2 |
| case06 | medium | round mounting flange | bore and a bolt circle | 1.0 | 1.0 | 0.006 |
| case07 | medium | high-profile external-hex flange nut | hexagon from across-flats, on a flange, through hole | 1.0 | 1.0 | 0.05 |
| case08 | medium | socket weld flange | raised face, neck, stepped bore, bolt circle | 1.0 | 1.0 | 0.006 |
| case09 | medium | lego brick | shelled body, stud and tube arrays | 1.0 | 1.0 | 0.2 |
| case11 | medium | hex nut | hexagon from across-flats, through hole | 1.0 | 1.0 | 0.05 |
| case10 | hard | spur gear | 45 involute teeth, hub, bore | 0.9985 | 1.0 | 0.05 |
| case12 | hard | shaft with spur gear | 20 involute teeth on a stepped shaft | 0.9997 | 1.0 | 0.2 |
| case13 | hard | pillow-block bearing housing | tangent-line web, slots, seal grooves, grease hole: two directions | 1.0 | 1.0 | 0.008 |
| case14 | hard | NEMA 23 motor bracket | L-bracket, gussets, motor pattern, counterbored slots, window | 1.0 | 1.0 | 0.0017 |
| case15 | hard | camshaft | four tangent-hull lobes phased 90°, journals, keyway, flange holes, oil hole | 1.0 | 1.0 | 0.0031 |
| case16 | extreme | flanged three-way valve body | sphere, three flanged ports at 45° bolt circles, intersecting bores, ribbed pad | 1.0 | 1.0 | 0.0005 |
| case17 | extreme | closed pump impeller | seven backward-leaning blades, shroud, hub, keyway, balancing holes, pump-out vanes | 1.0 | 1.0 | 0.0007 |
| case18 | extreme | gearbox housing | shelled box, flange, bearing bosses with bolt patterns, ribs, tangent feet, drain | 1.0 | 1.0 | 0.0005 |
| case19 | extreme | I-beam connecting rod | tangent outline, I-section pockets, bolt bosses, angled squirt hole, oil holes | 1.0 | 1.0 | 0.0041 |
| case20 | extreme | hydraulic manifold block | stepped cartridge cavity, ports on three faces, intersecting galleries | 1.0 | 1.0 | 0.0025 |
| case21 | extreme brief | case16's valve body | flange sizes from the EN 1092-1 row, bores from DN, sphere from the neck wall, pad outline from its holes | 0.9997 | 1.0 | 0.0005 |
| case22 | extreme brief | case17's impeller | blade lines from start radius and wrap, DIN 6885-1 keyway, balancing-hole circle and phase | 1.0 | 1.0 | 0.0007 |
| case23 | extreme brief | case18's gearbox housing | bores from the 6205 and 6202 bearings, ISO 273 holes, shaft and rib positions from relations | 1.0 | 1.0 | 0.0005 |
| case24 | extreme brief | case19's connecting rod | tangent flanks, pocket outline from a uniform land, web depth, hole exits | 1.0 | 1.0 | 0.0041 |
| case25 | extreme brief | case20's manifold block | port heights from the cavity steps, gallery depths from where axes meet, tap-drill and screw sizes | 1.0 | 1.0 | 0.0025 |

The tiers follow the rubric in [`tools/text2part/README.md`](../../tools/text2part/README.md).
Each `case.json` records its tier under `difficulty`, and the measured numbers behind it
(faces, edges, surface kinds, spec length) under `complexity`. A run can take a subset:
`tools/bench.py --difficulty hard,extreme`, `--detail brief`, `--per-tier 2` or `--limit 8`.
For case21–25 the "what it exercises" column says what the model must work out.

The columns:

- **Text-only rebuild:** the admission check below.
- **Reference (round trip):** what `mock/oracle` gets. Measured through the
  harness and sandbox on 2026-12-12: 1.0 on all twenty-five.
- **Floor:** a solid block of the reference's bounding box. It is 0.2 wherever
  the part has no through-hole, because the topology term then matches a
  block. A model's score on those cases means little until it is well
  above 0.2. On the hard and extreme parts the block gets almost nothing.

`expected.json` in each case holds these numbers with their columns.

## Running them

```sh
uv run python harness/run.py --model mock/oracle --cases examples/task7 --rounds 1   # must give 1.0 on all twenty-five
uv run python harness/run.py --model <provider/model> --cases examples/task7
uv run python tools/verify_case.py examples/task7/cases/case06 my.step                 # score one STEP
```

Beside the headline, every record carries `volume_ratio` and `extent_ratios`
(candidate / reference; extents sorted smallest first). `part_v1` normalises
each shape on its own bounding box, so a part built at the wrong size can
still score 1.0; these two columns show it.

## Where they come from

**case01 to case12** are rows of gNucleus' **Parametric CAD Bench** dataset
(`gnucleus-ai/cad-gen-freecad` on Hugging Face), © gNucleus AI, Inc., released
under the Apache License 2.0 (`LICENSE-Apache-2.0.txt` here). Each case's
`provenance/source.json` names its row. Changes made:

- `input/spec.md` is the row's `name`, `description` and `key_parameters`,
  copied verbatim under a title and a "Key parameters" heading.
- `gt/gt.step` is the row's FreeCAD file (`fcstd/<id>.FCStd`): the PartDesign
  Body's saved shape exported to STEP with FreeCAD 1.1.4, without recomputing.

**case13 to case20**, the hard and extreme parts, were written for this
repository, because the dataset has almost nothing above medium. Each has a
spec in the dataset's form, with added "Coordinate system" and "Features"
sections. Its reference is a CadQuery program, kept in
`provenance/reference.py` and never shown to a model, and the program's
solid is `gt/gt.step`.

**case21 to case25** are briefs of case16 to case20 (next section), written for
this repository. Each shares its full case's `gt/gt.step` and reference program.

`tools/text2part/` holds the steps (README there).

**Admission: the text has to fix the part.** Each part was rebuilt in
CadQuery from its text alone and scored against the reference; a case is
admitted at 0.99 or above. Each case's `case.json` records the score under
`gates.text_rebuild`.

- **Dataset rows:** the rebuild was written before the reference was opened
  (`tools/text2part/rebuilds.py`). Ten of the twelve scored 1.0. The spur gear
  scored 0.9985 and the shaft with spur gear 0.9997: their tooth
  constructions differ slightly from the references'.
- **Parts written here:** a separate builder rebuilt each one, seeing only
  `spec.md` and never the reference program or its STEP. All eight rebuilds
  scored 1.0. Both rebuilds and references are CadQuery programs written by
  AI agents, so the gate shows that the text fixes the part. It does not
  show that the part is hard: that is what the model runs measure.
- **Briefs:** two rebuilds by two different models, each from the brief
  alone, must both reach 0.99. All ten scored 1.0 except one valve-body
  rebuild at 0.9997. `gates.text_rebuild.rebuilds` keeps both scores.
- **One correction after the gate:** in the impeller (case17), one
  restated hole coordinate was wrong by 0.002 mm (34.487 for 34.485). The
  text already defines that position, as radius 36 at 16.68°, so the
  correction changes no geometry.

Two dataset rows were turned down:

- a disc spring, 0.948: its text leaves open what "perpendicular thickness"
  means for the section;
- a drive shaft, 0.851: its reference puts the flanges outside the stated
  shaft length, and the text does not say so.

## Briefs: the same part, asked the way an engineer would

The full specs of case16–20 give every coordinate, so they test carrying long, exact text
into code as much as understanding a part. case21–25 describe the same five parts as a
brief: what the part does and what mates with it, the dimensions that matter, and the
standards, relations and rules the rest follows from. The reference solid is the same, so
a model that understands the part gets the same score either way.

| part | full: words / numbers | brief: words / numbers |
|---|---|---|
| valve body (case16 / case21) | 1,577 / 218 | 507 / 32 |
| impeller (case17 / case22) | 1,732 / 217 | 485 / 23 |
| gearbox housing (case18 / case23) | 2,293 / 367 | 492 / 39 |
| connecting rod (case19 / case24) | 1,661 / 248 | 493 / 32 |
| manifold block (case20 / case25) | 1,547 / 255 | 470 / 43 |

Numbers count every numeral, including those in Ø40, M10 and R5.

**What a brief leaves out.** Only values that something exact recovers:
- a named standard the reference follows: EN 1092-1 flanges, 62xx bearings, ISO 273
  clearance holes, DIN 6885-1 keys, metric tap drills, ISO 4762 heads;
- a relation: tangent, concentric, midway, flush, a uniform land or wall, "each gallery
  ends on the axis it meets";
- arithmetic from stated values.

It always states free design choices, handedness, where each pattern starts, and every
edge break. `provenance/derivation.md` in each brief goes through every value of the
reference program and says how the brief fixes it.

**One brief was clarified during admission.** The valve body's first two rebuilds both
scored 1.0, but one of them noted a risk. A reader who takes the standard's flange
thickness to include the raised face would build each flange 3 mm thinner. The brief now
says the raised face stands proud of that thickness. It also describes the ribs as right
triangles. Two fresh rebuilds then scored 1.0 and 0.9997.

**How to read the brief gap.** `tools/bench.py` reports a `brief gap` column: the mean of
(full score − brief score) over the parts a model was scored on both ways.
- **What it means.** A gap near 0 means the model does as well when it has to work the
  geometry out. A large gap means it needs every dimension spelled out.
- **It can be negative.** A brief is also shorter to carry into code, so a model weak at
  long text can do better on the brief.
- **What it does not measure.** It is not open design: a brief leaves no free choices,
  so it measures engineering inference, not taste.
- **It rests on five pairs.** Read it part by part in the per-case table, not as a fine
  ranking.
- **The headline mean.** A run over all twenty-five counts these five parts twice. For a
  mean comparable with the other tiers, run `--detail full` and read the briefs beside it.

**The scorer sees some slips more than others.** The brief writers built and scored the
likeliest misreadings:

| misreading | score |
|---|---|
| impeller blades swept the wrong way | 0.8218 |
| valve flange raised face 2 high instead of 3 | 0.9577 |
| manifold port depth measured from the face, not the counterbore floor | 0.9897 |
| impeller balancing holes midway between blade roots, not blade mid-lines | 0.9913 |

The balancing-hole slip would still pass the 0.99 admission gate. So a score just under 1.0 can hide one wrong derivation. The per-case table and the size
columns help tell them apart.

## What these scores can and cannot say

The dataset rows have been public since May 2026, so a model may have seen
them. The parts written here are public from the moment this repository is.
Twenty-five cases is a smoke test, not a ranking. Use them to set up and compare runs.
A score worth publishing needs held-out cases: new text and new reference
solids that have never been online, admitted through the same text-only
rebuild check.

**The specs differ in style across sources.** The dataset rows are short
prose with a parameter list. The full specs of the parts written here spell
out every coordinate in 1,300–2,300 words. Within the hard tier, case10 and
case12 are terse and case13–15 are long. A model that struggles with long,
exact text and one that struggles with geometry fail in different places. The
per-case table of a bench run shows which, and on the extreme parts the brief
gap separates the two directly.

**The briefs and their checks are AI-written too.** Two different models rebuilt each
brief, but both are from one vendor, and the briefs were written by a third agent of the
same kind. Engineers from outside, or rebuilds by other vendors' models, would be a
stronger test that the briefs pin the parts down.
