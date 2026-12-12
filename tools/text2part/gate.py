"""The determinacy gate: score each text-only rebuild (rebuilds.py) against its
converted reference (fcstd2step.py) with part_v1, orientation free and pose
iou24_aligned -- exactly as a T7 case is scored.

    uv run python tools/text2part/gate.py <reference STEP dir> <rebuild STEP dir> ids...

Prints one line per id and writes <rebuild STEP dir>/gate.json, which
make_cases.py records under each case's `gates`.
"""
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from envs.common.part_metric import score_part_v1  # noqa: E402
from envs.geom import ocp_hashcode_fix  # noqa: E402


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    ref_dir, reb_dir = Path(sys.argv[1]), Path(sys.argv[2])
    ocp_hashcode_fix()
    out = {}
    for rid in sys.argv[3:]:
        t0 = time.time()
        r = score_part_v1(ref_dir / f"{rid}.step", reb_dir / f"{rid}.step",
                          orientation="free", pose_mode="iou24_aligned")
        keep = {k: r.get(k) for k in ("score", "iou_term", "topology", "iou24", "identical_by", "error")}
        keep["seconds"] = round(time.time() - t0, 1)
        out[rid] = keep
        print(rid, json.dumps(keep), flush=True)
    (reb_dir / "gate.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
