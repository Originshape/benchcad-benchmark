"""Verifier for the single-part tasks (T1 / T3): `envs.verifiers.part:score`.

The scoring rule is what task.toml `[verify] metric` declares -- never decided
here and never read off the task id:
  legacy    the 64^3 voxel IoU only (`iou`)
  part_v1   0.5 iou_term + 0.3 surf_f1 + 0.2 pix_fg (envs/common/part_metric.py, change 26).
            `score` is the headline, in [0, 1]; `iou` stays the raw 64^3 IoU as a
            diagnostic column -- downstream readers of the result records key
            on it and it must not be renamed. A candidate without a solid scores 0.0 (the
            solid gate lives in part_metric, so every caller gets it).
`orientation` selects the comparison: T1 is a 2-D input (free: the 24 proper
rotations are searched), T3 has the rendered four views (pinned: the given
pose only).
"""
from __future__ import annotations

from pathlib import Path


def _verify_field(task, key: str, default):
    """`[verify] key` off a task.toml dict or an envs.tasks.Task."""
    v = (task.get("verify") or {}).get(key) if isinstance(task, dict) else getattr(task, key, None)
    return default if v is None else v


def score(case_dir: Path, step: Path, task=None) -> dict:
    import hashlib

    from envs.geom import iou_step_vs_step, ocp_hashcode_fix
    gt = Path(case_dir) / "gt/gt.step"
    if not (step and Path(step).exists() and gt.exists()):
        return {"iou": 0.0}
    ocp_hashcode_fix()
    # Every record says WHICH geometry it was scored against. On 2026-09-01 the
    # T2/T5 cases were regenerated and nothing in the 08-24 run records said
    # they no longer matched: an old submission scores against a new reference
    # and looks perfectly normal (7/7 below the dumb floor reads like a
    # conclusion; it was an answer to a different question). Reference
    # changed -> hash differs -> the record is void, not "a low score".
    out = {"iou": iou_step_vs_step(gt, Path(step), 64),
           "gt_sha256": hashlib.sha256(gt.read_bytes()).hexdigest(),
           "gt_hash_source": "run"}
    # The full 64 hex digits, never truncated. A colleague compared the full
    # string while this side stored 16 characters, and 50/50 records were
    # flagged as "case regenerated" -- an all-false alarm is worse than no
    # alarm, because it teaches people to ignore the gate. A truncation length
    # can only be conveyed by convention, and conventions drift.

    metric = _verify_field(task, "metric", "legacy")
    if metric == "legacy":
        return out
    if metric != "part_v1":
        raise ValueError(f"unknown metric {metric!r} declared for {case_dir}")
    from envs.common.part_metric import score_part_v1
    r = score_part_v1(gt, Path(step),
                      orientation=_verify_field(task, "orientation", "pinned"),
                      pose_mode=_verify_field(task, "pose_mode", "expert-fit"))
    if _verify_field(task, "size_diagnostics", False):
        r = {**r, **size_columns(gt, Path(step))}
    return {**out, **r}


def size_columns(gt: Path, step: Path) -> dict:
    """Absolute size, which part_v1 does not charge (each side is normalised on
    its own bounding box), as diagnostic columns -- declared per task
    (`[verify] size_diagnostics`, T7: a specification in mm makes size part of
    the task). Candidate over reference: `volume_ratio`, and `extent_ratios`
    for the bounding-box extents sorted smallest first, so the orientation the
    candidate was built in does not enter. Analytic (OCC GProp and the optimal
    box of an unmeshed shape), never in the headline."""
    from envs.common.part_metric import fresh_shape
    from envs.geom.oom import OOM_ERRORS

    def measure(p: Path):
        s = fresh_shape(p)
        vol = sum(float(x.Volume()) for x in s.Solids())
        bb = s.BoundingBox()            # optimal box (BRepBndLib AddOptimal); no mesh on a fresh shape
        return vol, sorted((bb.xlen, bb.ylen, bb.zlen))
    try:
        gv, ge = measure(gt)
        cv, ce = measure(step)
        return {"volume_ratio": cv / gv,
                "extent_ratios": [c / g if g > 0 else None for c, g in zip(ce, ge)]}
    except OOM_ERRORS:                                       # infrastructure, never a score
        raise
    except Exception as exc:                                 # noqa: BLE001
        return {"size_error": f"{type(exc).__name__}: {exc}"}


def fmt(r: dict) -> str:
    if r.get("metric") == "part_v1":
        from envs.common.part_metric import fmt as _fmt
        s = _fmt(r)
        if "volume_ratio" in r:
            ext = ", ".join("-" if e is None else f"{e:.4f}" for e in r["extent_ratios"])
            s += f"\nsize (not in the score): volume x{r['volume_ratio']:.4f}, extents x[{ext}]"
        return s
    return f"IoU={r['iou']:.4f}"
