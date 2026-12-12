"""Write T7 (t7_text2part) cases: from rows of gNucleus' Parametric CAD Bench
(huggingface.co/datasets/gnucleus-ai/cad-gen-freecad, Apache-2.0), or from
parts written for this repository (--authored).

    uv run python tools/text2part/make_cases.py --rows rows.json --steps <dir> --gate <gate.json> \
        --out examples/task7/cases --tier id1=easy id2=medium ... -- id1 id2 ...
    uv run python tools/text2part/make_cases.py --authored <dir> --gate <gate.json> \
        --out examples/task7/cases --first 13 --tier x1=extreme ... -- x1 ...
    uv run python tools/text2part/make_cases.py --briefs <dir> --gate <gate.json> \
        --out examples/task7/cases --first 21 --pair x1=case16 ... -- x1 ...

  --rows      the dataset's rows: the datasets-server /rows response, or a JSON list of
              {id, name, description, key_parameters}
  --steps     <id>.step per row: its FCStd's Body exported by fcstd2step.py
  --authored  <id>/spec.md, <id>/reference.py and <id>/reference.step per part
  --briefs    <id>/spec.md per part: a brief of a part that is already a full case
  --pair      with --briefs: the full case of each id, in --out. The brief takes its
              gt, reference program and tier; only the text is new
  --gate      gate.py's gate.json: the text-only rebuild's part_v1 per id (for briefs, the
              lower of two rebuilds' scores, with both under `rebuilds`)
  --tier      the difficulty of each id (README.md here has the rubric)
  ids         the rows or parts to make into cases, in order: case01, case02, ...

Per case:
  input/spec.md            the row's name, description and key_parameters, verbatim, under
                           headings; or the authored spec.md (or brief), byte for byte
  gt/gt.step               the converted (or authored) reference, byte for byte; a brief's
                           is its full case's
  provenance/source.json   where it came from, its licence and what was changed
  provenance/reference.py  an authored part's reference program (never staged to a model)
  case.json                write_manifest, with the gate under `gates`, the tier under
                           `difficulty` and the measured numbers under `complexity`; a
                           brief also has `detail: brief` and its full case under `pair`
  expected.json            what the ruler gives the reference (oracle), the reference
                           re-exported by cadquery (what mock/oracle submits) and a
                           bounding-box block (the floor)

A row whose rebuild scored under GATE does not become a case: its text admits
more than one part, and a model could not be held to the one in the reference.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from envs.common.caseformat import DIFFICULTY, write_manifest  # noqa: E402
from tools.text2part.complexity import measure  # noqa: E402

ENV = "t7_text2part"
GATE = 0.99
DATASET = "gnucleus-ai/cad-gen-freecad"
SOURCE_URL = f"https://huggingface.co/datasets/{DATASET}"


def spec_text(row: dict) -> str:
    return (f"# {row['name'].strip()}\n\n{row['description'].strip()}\n\n"
            f"## Key parameters\n\n{row['key_parameters'].strip()}\n")


def load_rows(path: Path) -> dict[str, dict]:
    d = json.loads(path.read_text())
    rows = [r["row"] for r in d["rows"]] if isinstance(d, dict) else d
    return {r["id"]: r for r in rows}


def _git_head() -> tuple[str, bool]:
    def git(*a):
        return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True).stdout.strip()
    return git("rev-parse", "HEAD"), bool(git("status", "--porcelain", "--untracked-files=no"))


def _measure(case: Path, sub: Path) -> dict:
    from envs.common.score_case import score_case
    t = time.time()
    r = score_case(case, sub)
    cols = {"iou": round(r["iou"], 6)}
    if "volume_ratio" in r:
        cols["volume_ratio"] = round(r["volume_ratio"], 6)
        cols["extent_ratios"] = [round(x, 6) for x in r["extent_ratios"]]
    return {"score": round(r["score"], 6), "columns": cols, "seconds": round(time.time() - t, 1)}


def expected(case: Path) -> dict:
    """The three reference points of a dev sample (examples/README.md)."""
    import cadquery as cq
    from envs.tasks import load
    task = load(ENV)
    gt = case / "gt/gt.step"
    head, dirty = _git_head()
    with tempfile.TemporaryDirectory() as tmp:
        rt = Path(tmp) / "round_trip.step"
        cq.exporters.export(cq.importers.importStep(str(gt)), str(rt))
        bb = cq.importers.importStep(str(gt)).val().BoundingBox()
        block = Path(tmp) / "block.step"
        cq.exporters.export(cq.Workplane("XY").box(bb.xlen, bb.ylen, bb.zlen), str(block))
        oracle, round_trip, baseline = _measure(case, gt), _measure(case, rt), _measure(case, block)
    return {
        "case": case.name, "computed_on": head,
        "computed_with": {"metric": task.metric, "verifier": task.verify_entry, "worktree_dirty": dirty},
        "env": ENV, "kind": "part", "metric": task.metric, "score_key": "score",
        "orientation": task.orientation, "pose_mode": task.pose_mode, "verifier": task.verify_entry,
        "metric_reference": "docs/METRICS.md", "tolerance": 0.0001,
        "oracle": {"submission": "gt/gt.step", **oracle,
                   "note": "the reference itself, submitted as an answer -- the top of this case's scale"},
        "round_trip": {"submission": "gt/gt.step imported and re-exported with cadquery -- what a submitted program necessarily produces",
                       **round_trip,
                       "note": "the number `harness/run.py --model mock/oracle` reproduces on this case"},
        "baseline": {"submission": "a solid block of the reference's bounding box, exported with cadquery", **baseline,
                     "note": "the floor: what the ruler gives an answer that knows only the overall size"},
        "gt_sha256": hashlib.sha256(gt.read_bytes()).hexdigest(),
        "how_to_check": f"uv run python tools/verify_case.py examples/task7/cases/{case.name} <your.step>",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--rows", type=Path)
    ap.add_argument("--steps", type=Path)
    ap.add_argument("--authored", type=Path)
    ap.add_argument("--briefs", type=Path)
    ap.add_argument("--pair", nargs="+", default=[], metavar="ID=CASE")
    ap.add_argument("--gate", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--first", type=int, default=1, help="number of the first case written (11 appends to ten)")
    ap.add_argument("--tier", nargs="+", default=[], metavar="ID=TIER")
    ap.add_argument("ids", nargs="+")
    a = ap.parse_args()
    if sum((bool(a.authored), bool(a.briefs), bool(a.rows and a.steps))) != 1:
        raise SystemExit("give --rows and --steps (dataset rows), --authored (parts written here) "
                         "or --briefs (briefs of parts that are full cases)")
    if bool(a.briefs) != bool(a.pair):
        raise SystemExit("--briefs and --pair go together: each brief names its full case")
    tiers = dict(t.split("=", 1) for t in a.tier)
    pairs = dict(p.split("=", 1) for p in a.pair)
    for rid, full in pairs.items():
        fm = json.loads((a.out / full / "case.json").read_text()) if (a.out / full / "case.json").exists() else {}
        if fm.get("env") != ENV or fm.get("detail", "full") != "full":
            raise SystemExit(f"--pair {rid}={full}: {a.out / full} is not a full {ENV} case")
        tiers[rid] = fm.get("difficulty")
    gate = json.loads(a.gate.read_text())
    for rid in a.ids:
        g = gate.get(rid, {}).get("score")
        if g is None or g < GATE:
            raise SystemExit(f"{rid}: text-only rebuild scored {g} (< {GATE}) -- the text does not fix the part")
        if a.briefs and rid not in pairs:
            raise SystemExit(f"{rid}: --pair {rid}=<its full case> is needed")
        if tiers.get(rid) not in DIFFICULTY:
            raise SystemExit(f"{rid}: --tier {rid}=<{'|'.join(DIFFICULTY)}> is needed")
    if a.authored or a.briefs:
        rows = {rid: authored_row((a.authored or a.briefs) / rid) for rid in a.ids}
    else:
        rows = load_rows(a.rows)
    a.out.mkdir(parents=True, exist_ok=True)
    for n, rid in enumerate(a.ids, a.first):
        row, case = rows[rid], a.out / f"case{n:02d}"
        if case.name in pairs.values():
            raise SystemExit(f"{rid}: would overwrite {case.name}, a full case a brief pairs with")
        if case.exists():
            shutil.rmtree(case)
        for sub in ("input", "gt", "provenance"):
            (case / sub).mkdir(parents=True)
        if a.briefs:
            write_brief(a.briefs / rid, case, row, a.out / pairs[rid])
        elif a.authored:
            write_authored(a.authored / rid, case, row)
        else:
            write_row(a.steps / f"{rid}.step", case, rid, row)
        gate_row = gate[rid]
        how = BRIEF_HOW.format(pair=pairs[rid]) if a.briefs else AUTHORED_HOW if a.authored else ROW_HOW
        written = a.authored or a.briefs
        write_manifest(case, id=case.name, env=ENV, kind="part",
                       source={"repo": "text", "split": "example"},
                       generator={"tool": "tools/text2part/make_cases.py"},
                       difficulty=tiers[rid], complexity=measure(case),
                       **({"detail": "brief", "pair": pairs[rid]} if a.briefs else {}),
                       gates={"text_rebuild": {
                           "metric": "part_v1", "orientation": "free", "score": round(gate_row["score"], 6),
                           **({"rebuilds": {k: round(v, 6) for k, v in gate_row["rebuilds"].items()}}
                              if "rebuilds" in gate_row else {}),
                           "admit_at": GATE, "how": how}},
                       redaction={"status": "clean",
                                  "note": ("Written for this repository; provenance/source.json says how."
                                           if written else
                                           "Public dataset text and geometry; provenance/source.json names the row.")},
                       notes=(f"{row['name'].strip()}: the brief of {pairs[rid]}, the same part. Text written "
                              f"for this repository: see provenance/ and examples/task7/README.md." if a.briefs else
                              f"{row['name'].strip()}. Text and reference written for this repository: "
                              f"see provenance/ and examples/task7/README.md." if a.authored else
                              f"{row['name'].strip()}. Text and reference from an Apache-2.0 dataset: "
                              f"see provenance/source.json and examples/task7/README.md."))
        (case / "expected.json").write_text(json.dumps(expected(case), indent=1) + "\n")
        e = json.loads((case / "expected.json").read_text())
        print(f"{case.name}  {rid}  {row['name']:<40s} {tiers[rid]:<8s} gate {gate_row['score']:.4f}  "
              f"oracle {e['oracle']['score']}  round trip {e['round_trip']['score']}  "
              f"floor {e['baseline']['score']}", flush=True)
    return 0


ROW_HOW = ("an independent CadQuery rebuild from input/spec.md alone, written before the reference was "
           "opened (tools/text2part/rebuilds.py), scored against gt/gt.step")
AUTHORED_HOW = ("an independent CadQuery rebuild from input/spec.md alone, by an author who never saw the "
                "reference program or its STEP, scored against gt/gt.step")
BRIEF_HOW = ("two independent CadQuery rebuilds from input/spec.md (the brief) alone, by two different "
             "models, neither of which saw the reference program, its STEP or {pair}'s full text, each "
             "scored against gt/gt.step; the score is the lower of the two")


def authored_row(src: Path) -> dict:
    spec = (src / "spec.md").read_text()
    if not spec.startswith("# "):
        raise SystemExit(f"{src}/spec.md: must start with '# <part name>'")
    return {"name": spec.splitlines()[0][2:].strip()}


def write_authored(src: Path, case: Path, row: dict) -> None:
    shutil.copyfile(src / "spec.md", case / "input/spec.md")
    shutil.copyfile(src / "reference.step", case / "gt/gt.step")
    shutil.copyfile(src / "reference.py", case / "provenance/reference.py")
    (case / "provenance/source.json").write_text(json.dumps({
        "source": "written for this repository", "name": row["name"],
        "license": "the repository's own terms", "files": {"reference_program": "provenance/reference.py"},
        "changes": ["gt/gt.step: provenance/reference.py's `result`, exported to STEP by cadquery"],
    }, indent=1) + "\n")


def write_brief(src: Path, case: Path, row: dict, full: Path) -> None:
    """A brief: its own text, and the gt and reference program of its full case.
    <src>/derivation.md, when there, is the audit of how the brief fixes each
    value of the reference (stated, standard, relation, rule or arithmetic)."""
    shutil.copyfile(src / "spec.md", case / "input/spec.md")
    shutil.copyfile(full / "gt/gt.step", case / "gt/gt.step")
    shutil.copyfile(full / "provenance/reference.py", case / "provenance/reference.py")
    files = {"reference_program": "provenance/reference.py"}
    if (src / "derivation.md").exists():
        shutil.copyfile(src / "derivation.md", case / "provenance/derivation.md")
        files["derivation"] = "provenance/derivation.md"
    (case / "provenance/source.json").write_text(json.dumps({
        "source": "written for this repository", "name": row["name"],
        "license": "the repository's own terms", "brief_of": full.name, "files": files,
        "changes": [f"input/spec.md: a brief of {full.name}'s part, written for this repository",
                    f"gt/gt.step and provenance/reference.py: {full.name}'s, byte for byte"],
    }, indent=1) + "\n")


def write_row(step: Path, case: Path, rid: str, row: dict) -> None:
    (case / "input/spec.md").write_text(spec_text(row))
    shutil.copyfile(step, case / "gt/gt.step")
    (case / "provenance/source.json").write_text(json.dumps({
        "dataset": DATASET, "url": SOURCE_URL, "row_id": rid, "name": row["name"],
        "files": {"fcstd": row.get("fcstd_path", f"fcstd/{rid}.FCStd")},
        "license": "Apache-2.0", "copyright": "gNucleus AI, Inc.",
        "changes": ["input/spec.md: the row's name, description and key_parameters, verbatim, "
                    "under a '#' title and a '## Key parameters' heading",
                    "gt/gt.step: the FCStd's PartDesign Body (its stored Tip shape, not recomputed) "
                    "exported to STEP by tools/text2part/fcstd2step.py"],
    }, indent=1) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
