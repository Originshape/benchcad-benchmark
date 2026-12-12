"""T7 (t7_text2part): what the model is handed and what the record carries.

The fixture tests/fixtures/t7 is scored end to end by test_examples.py like
every other task. This file covers what is new with T7:
  - the spec's text is in the first message (task.toml [task] inline), and the
    summary calls get it with the brief;
  - no image reaches the model (task.toml [tools] observation_images = false):
    no seed image, no observation image, a system prompt that says so, and no
    crop() advertised;
  - every other task's prompt is unchanged, byte for byte;
  - part_v1 does not charge absolute size, so the T7 record carries
    volume_ratio / extent_ratios beside it.
No sandbox container is needed: the episode below ends before any code runs.
"""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from envs.common import episode as E  # noqa: E402

T7 = REPO / "tests/fixtures/t7/case1"
T1 = REPO / "tests/fixtures/t1/case1"
SPEC = (T7 / "input/spec.md").read_text().strip()


class ReplyBlocked(Exception):
    """Named like harness.run.ReplyBlocked: three in a row end the episode with
    no submission, so nothing is executed and no container is needed."""


def _first_call(case: Path, tmp_path: Path) -> tuple[str, list]:
    seen = []

    def call(system, turns, **_):
        seen.append((system, [dict(t) for t in turns]))
        raise ReplyBlocked("withheld")
    call.usage = []
    out = E.run_episode(case, tmp_path / "work", call, max_rounds=5)
    assert out["ended_by"] == "blocked" and not out["submitted"]
    return seen[0]


def test_the_spec_is_the_first_message_and_no_image_is_sent(tmp_path):
    system, turns = _first_call(T7, tmp_path)
    assert turns[0]["text"] == f"Begin.\n\nspec.md:\n\n{SPEC}"
    assert turns[0]["images"] == []
    assert E._PNG_SENTENCE not in system and E._NO_PNG_SENTENCE in system
    assert "no image is shown on this task" in system
    assert "crop(" not in system                       # staged, but not worth listing where nothing is shown
    assert "export(result, path)" in system


def test_a_task_that_shows_images_keeps_its_prompt_byte_for_byte(tmp_path):
    """T1 through T6 are unchanged: the first message is "Begin." and the PNG
    sentence and crop() are where they always were."""
    system, turns = _first_call(T1, tmp_path)
    assert turns[0]["text"] == "Begin."
    assert E._PNG_SENTENCE in system and E._NO_PNG_SENTENCE not in system
    assert "crop(png" in system
    assert E.shows_images(T1) and not E.shows_images(T7)


def test_an_observation_on_t7_carries_no_image():
    res = SimpleNamespace(returncode=0, stdout="ok\n", stderr="", images=[Path("view.png")])
    text, imgs = E._observation(3, res, 60, images=False)
    assert imgs == [] and "view.png" not in text and "stdout:\nok" in text
    text, imgs = E._observation(3, res, 60)
    assert imgs == [Path("view.png")] and "images produced: view.png" in text


def test_the_hand_off_after_a_summary_does_not_promise_images():
    assert "PNG" in E.HANDOFF_PROMPT and "PNG" not in E.HANDOFF_PROMPT_NO_IMAGES
    assert E.HANDOFF_PROMPT_NO_IMAGES.endswith("You can no longer ask questions. Reply with one fenced block.")


def test_the_summary_calls_get_the_spec_with_the_brief(tmp_path, monkeypatch):
    """A summary's questions come from a fresh agent that never saw the first
    message, so the brief it is handed carries the spec."""
    got = {}

    def fake(call_fn, system, turns, brief, box, rounds, why, n, images=True):
        got.update(brief=brief, images=images)
        raise ReplyBlocked("stop here")          # three of these end the episode, nothing executed
    monkeypatch.setattr(E, "_summarize", fake)

    def call(system, turns, **_):
        raise RuntimeError("context_length_exceeded")      # the reactive path: summarise, then ask again
    call.usage = []
    out = E.run_episode(T7, tmp_path / "work", call, max_rounds=5)
    assert out["ended_by"] == "blocked"
    assert got["brief"].endswith(SPEC) and got["brief"].startswith("# T7")
    assert got["images"] is False


def test_size_is_reported_beside_part_v1_and_never_in_it(tmp_path):
    import cadquery as cq

    from envs.common.score_case import score_case
    gt = T7 / "gt/gt.step"
    big = tmp_path / "x2.step"
    cq.exporters.export(cq.importers.importStep(str(gt)).val().scale(2.0), str(big))
    r = score_case(T7, big)
    assert r["score"] == pytest.approx(1.0, abs=1e-4)      # part_v1 normalises size away ...
    assert r["volume_ratio"] == pytest.approx(8.0, rel=1e-6)   # ... the diagnostic does not
    assert r["extent_ratios"] == pytest.approx([2.0, 2.0, 2.0], rel=1e-6)
    same = score_case(T7, gt)
    assert same["volume_ratio"] == pytest.approx(1.0) and same["extent_ratios"] == pytest.approx([1.0] * 3)
    assert "volume_ratio" not in score_case(T1, T1 / "gt/gt.step")   # declared per task (size_diagnostics)
