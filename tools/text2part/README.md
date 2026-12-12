# Making T7 (text2part) cases

How `examples/task7/cases` was made, and how to add more the same way. Source:
gNucleus' Parametric CAD Bench, `gnucleus-ai/cad-gen-freecad` on Hugging Face
(100 rows, Apache-2.0): each row has a `description`, `key_parameters` in mm and
a FreeCAD file.

1. **Rows.** The datasets-server API returns all 100 as JSON:
   `https://datasets-server.huggingface.co/rows?dataset=gnucleus-ai/cad-gen-freecad&config=default&split=train&offset=0&length=100`
2. **Pick candidates** whose text reads as one part. Gears, flanges, shafts and
   nuts mostly do; anything with "e.g.", "etc." standing in for a size, or a
   placement the text never states, usually does not.
3. **Rebuild from the text alone**, before opening the reference: add an
   `r_<id>()` to `rebuilds.py`, then
   `uv run python tools/text2part/rebuilds.py <rebuild dir> <ids...>`.
4. **Convert the references.** Download `fcstd/<id>.FCStd`, check that its
   `Document.xml` holds no `FeaturePython` or `Proxy` (opening one would run
   code), then export each Body with FreeCAD's own interpreter. The paths are
   passed in the environment because `freecadcmd` takes no script arguments:
   ```sh
   FC_IN_DIR=<fcstd dir> FC_OUT_DIR=<step dir> FC_IDS="<ids...>" \
     /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd tools/text2part/fcstd2step.py
   ```
5. **Gate:** `uv run python tools/text2part/gate.py <step dir> <rebuild dir> <ids...>`
   scores each rebuild with part_v1 (orientation free) and writes `gate.json`.
   Below 0.99, the text admits more than one part: drop the row, and don't edit
   its text to make it pass.
6. **Write the cases**, giving each its tier (see "Difficulty tiers" below):
   ```sh
   uv run python tools/text2part/make_cases.py --rows rows.json --steps <step dir> \
     --gate <rebuild dir>/gate.json --out examples/task7/cases \
     --tier <id>=easy <id>=medium ... -- <ids in case order...>
   ```
   This writes `input/spec.md`, `gt/gt.step`, `provenance/source.json`,
   `case.json` (the gate under `gates.text_rebuild`, the tier under `difficulty`,
   the measured numbers under `complexity`) and `expected.json`.
   Cases are numbered from `case01`, replacing any directory of the same name;
   `--first 26` appends to the twenty-five here.
7. **Check:** `uv run python tools/check_cases.py examples/task7`, then
   `uv run python harness/run.py --model mock/oracle --cases examples/task7 --rounds 1`.

These rows are public, so cases made from them belong to an open split. For a
held-out split, write new text and new reference solids that have never been
online, and admit them through the same rebuild gate.

## Difficulty tiers

Every T7 case carries a `difficulty`. The tier is assigned by what the text asks of the
model, not computed. `case.json` records measured numbers beside it under `complexity`:
the reference's B-rep faces and edges, its surface kinds, and the count of numbers and
words in the spec. `tools/text2part/complexity.py` prints them for any case, and
`--set caseNN=<tier>` records a tier.

| Tier | The text asks for |
|---|---|
| easy | One profile extruded or revolved, or coaxial primitives stacked on one axis; at most a uniform shell. Nothing placed off the main axis. |
| medium | Easy, plus placed features: holes or studs at coordinates, a bolt circle, a grid, or a polygon given by its across-flats. All features in one direction. |
| hard | Features in two directions (a cross hole, a side boss), or a computed profile (involute teeth, tangent-line outlines, cam lobes). 8–15 distinct features. |
| extreme | 15 or more distinct features in three directions or more, with at least two of: tangent outlines, off-axis polar patterns, intersecting internal passages, a shell with internal ribs, angled features. |

The 25 shipped cases measure as follows:

| Tier | B-rep faces | Spec words |
|---|---|---|
| easy | 5–14 | 40–134 |
| medium | 8–39 | 81–159 |
| hard | 44–185 | 158–1,434 |
| extreme | 74–147 | 1,547–2,293 |
| extreme brief | 74–147 | 470–507 |

Face count does not order the tiers. 45 gear teeth make 185 faces but are one feature. The
length of the text a model must hold and honour orders the tiers much better.

A pattern counts as one feature. A case sits in the highest tier whose description fits.
`tools/bench.py --difficulty`, `--detail`, `--per-tier` and `--limit` pick cases by tier, and
the leaderboard gives each tier's mean beside the overall one, with a tier's briefs as a
group of their own.

## Parts written for this repository (hard and extreme)

The dataset has few parts above medium, so the hard and extreme tiers are mostly parts
written for this repository. Each part has three files in its folder:
- `spec.md` in the dataset's form: title, description, then "Coordinate system",
  "Features" and "Key parameters" sections, all in mm.
- `reference.py`: a CadQuery program that leaves the part in `result`.
- `reference.step`: exported from `reference.py`.

The admission gate is the same as for dataset rows, and stricter in one way. The rebuild
is written by someone who has never seen `reference.py` or its STEP, from `spec.md` alone,
and must score at least 0.99. A rebuild below that means the spec leaves something open.
The spec is then fixed, and a fresh rebuild by someone else is gated again.

```sh
uv run python tools/text2part/gate.py <reference STEP dir> <rebuild STEP dir> <ids...>
uv run python tools/text2part/make_cases.py --authored <parts dir> --gate <gate.json> \
  --out examples/task7/cases --first 13 --tier <id>=hard ... -- <ids in case order...>
```

`provenance/reference.py` keeps the reference program with the case. Like everything else
under `provenance/`, it is never staged to a model.

## Briefs (detail: brief)

A full spec gives every coordinate, so it tests whether a model can carry long, exact text
into code as much as whether it understands the part. A **brief** describes the same part
the way an engineer briefs a designer: what the part does and what mates with it, the few
dimensions that matter, and the standards, relations and rules the rest follows from. The
model has to work the geometry out. The reference solid stays the same, so the brief and
its full case are one part asked two ways, and the leaderboard's **brief gap** is the
difference between the two scores.

A brief must still fix the part: the gate is unchanged. So a value may be left out only
when one of these recovers it exactly:
1. **A named public standard the reference matches**: bearing boundary dimensions, ISO 273
   clearance holes, DIN 6885-1 keys, EN 1092-1 flanges, metric tap drills. Check the
   reference against the table first. Where it departs, state the value.
2. **A stated relation**: concentric, tangent, symmetric about a named plane, equally
   spaced, flush, midway, a uniform wall or land, "each gallery ends on the axis it meets".
3. **One stated rule for many features**: "every internal corner R3".
4. **Short arithmetic or geometry from stated values**: a tangent line between two eye
   circles, a hole circle that puts a hole's edge on a diameter.

Everything a designer would choose freely is stated once. So are handedness, where each
pattern starts about its axis, modelling conventions (a tapped hole modelled at tap-drill
size), and every edge break. Leaving the small fillets and chamfers out scores below 0.99
on the connecting rod, the manifold and the motor bracket. A brief has no coordinate
lists, no tables of positions and no modelling recipe. It aims for about 450 words and
15–40 numbers.

Admission is stricter than for a full spec. Two rebuilds by two different models, each
from the brief alone, must both score at least 0.99. A brief is never edited after a
rebuild has been scored: an edited brief goes to two fresh rebuilds. Each brief's
`provenance/derivation.md` goes through every value in the reference program and says how
the brief fixes it (stated, standard, relation, rule or arithmetic). Like the rest of
`provenance/`, it is never staged to a model.

```sh
uv run python tools/text2part/make_cases.py --briefs <briefs dir> --gate <gate.json> \
  --out examples/task7/cases --first 21 --pair <id>=case16 ... -- <ids in case order...>
```

`--pair` names each brief's full case. The brief takes that case's `gt/gt.step`, reference
program and tier, and its `case.json` says `detail: brief` and `pair: <full case>`. The
gate file gives the lower of the two rebuild scores, with both under `rebuilds`.
