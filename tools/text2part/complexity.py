"""Measure a T7 case's complexity, and record its difficulty tier in case.json.

    uv run python tools/text2part/complexity.py examples/task7/cases/case*            print the numbers
    uv run python tools/text2part/complexity.py --set case01=easy case10=hard examples/task7/cases/case*

The tier is assigned by the rubric in tools/text2part/README.md (what the text
asks the model to do), not computed from these numbers. The numbers are
recorded beside it in `complexity`, so the tier can be checked against them:
the reference's B-rep faces and edges, its surface kinds, and how many numbers
and words the specification holds.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from envs.common.caseformat import DIFFICULTY  # noqa: E402

NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")


def surface_kinds(shape) -> dict[str, int]:
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import (GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Sphere,
                             GeomAbs_Torus)
    names = {GeomAbs_Plane: "plane", GeomAbs_Cylinder: "cylinder", GeomAbs_Cone: "cone",
             GeomAbs_Sphere: "sphere", GeomAbs_Torus: "torus"}
    out: dict[str, int] = {}
    for f in shape.Faces():
        k = names.get(BRepAdaptor_Surface(f.wrapped).GetType(), "other")
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


def measure(case: Path) -> dict:
    """The numbers behind a case's tier."""
    import cadquery as cq
    shape = cq.importers.importStep(str(case / "gt/gt.step")).val()
    spec = (case / "input/spec.md").read_text()
    return {"faces": len(shape.Faces()), "edges": len(shape.Edges()),
            "surfaces": surface_kinds(shape),
            "spec_numbers": len(NUMBER.findall(spec)), "spec_words": len(spec.split())}


def set_tier(case: Path, tier: str, numbers: dict) -> None:
    """Put `difficulty` and `complexity` into case.json, after `family`; every
    other field is kept as it is (case.json lists no hash of itself)."""
    if tier not in DIFFICULTY:
        raise SystemExit(f"{case.name}: difficulty {tier!r}: one of {', '.join(DIFFICULTY)}")
    m = json.loads((case / "case.json").read_text())
    out = {}
    for k, v in m.items():
        if k in ("difficulty", "complexity"):
            continue
        out[k] = v
        if k == "family":
            out["difficulty"], out["complexity"] = tier, numbers
    (case / "case.json").write_text(json.dumps(out, indent=1) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--set", nargs="+", default=[], metavar="CASE=TIER",
                    help="record these tiers (by case directory name)")
    ap.add_argument("cases", nargs="+", type=Path)
    a = ap.parse_args()
    tiers = dict(s.split("=", 1) for s in a.set)
    for case in a.cases:
        numbers = measure(case)
        tier = tiers.pop(case.name, None)
        if tier:
            set_tier(case, tier, numbers)
        current = json.loads((case / "case.json").read_text()).get("difficulty", "-")
        print(f"{case.name}  {current:<8s} faces {numbers['faces']:>4}  edges {numbers['edges']:>4}  "
              f"spec numbers {numbers['spec_numbers']:>3}  words {numbers['spec_words']:>4}  "
              f"{numbers['surfaces']}")
    if tiers:
        raise SystemExit(f"--set names cases not given: {', '.join(tiers)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
