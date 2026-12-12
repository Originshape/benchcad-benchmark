"""Models a person adds without code (models.toml, .env) and tools/bench.py.

The requests are checked as JSON on the wire: the real OpenAI SDK sends them
into an httpx MockTransport, so a field the SDK would rename, drop or nest is
seen as the provider would see it.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("CADENV_LOCAL", "1")
import harness.run as R                                          # noqa: E402
from harness import registry                                     # noqa: E402
from tools import bench                                          # noqa: E402

FENCE = "```submit\nresult = 1\n```"
TURNS = [{"role": "user", "text": "Begin.\n\nspec", "images": []},
         {"role": "assistant", "text": "```python\nx = 1\n```", "images": []},
         {"role": "user", "text": "obs", "images": []}]


@pytest.fixture(autouse=True)
def _own_tables(monkeypatch):
    """register_providers writes the module's tables: each test gets copies."""
    monkeypatch.setattr(R, "PROVIDERS", dict(R.PROVIDERS))
    monkeypatch.setattr(R, "PROVIDER_EFFORTS", dict(R.PROVIDER_EFFORTS))
    monkeypatch.setattr(R.time, "sleep", lambda *_: None)


def write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "models.toml"
    p.write_text(text)
    return p


def chunk(delta: dict | None = None, finish=None, usage=None, choices=True) -> dict:
    out = {"id": "c", "object": "chat.completion.chunk", "created": 0, "model": "m",
           "choices": [{"index": 0, "delta": delta or {}, "finish_reason": finish}] if choices else []}
    if usage:
        out["usage"] = {"prompt_tokens": usage[0], "completion_tokens": usage[1], "total_tokens": sum(usage)}
    return out


def wire(monkeypatch, frames: list[dict]) -> list[dict]:
    """openai.OpenAI -> the real client on a MockTransport that streams
    `frames`; returns each request as {url, headers, body}."""
    import httpx
    import openai
    seen: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append({"url": str(request.url), "headers": dict(request.headers),
                     "body": json.loads(request.content)})
        sse = "".join(f"data: {json.dumps(f)}\n\n" for f in frames) + "data: [DONE]\n\n"
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=sse.encode())

    from openai._client import OpenAI as real          # not openai.OpenAI: a second wire() would wrap the fake

    class Client(real):
        def __init__(self, **kw):
            super().__init__(**kw, http_client=httpx.Client(transport=httpx.MockTransport(handler)))

    monkeypatch.setattr(openai, "OpenAI", Client)
    return seen


# ── models.toml ─────────────────────────────────────────────────────────────

def test_the_shipped_models_file_loads_and_every_model_has_a_provider():
    reg = registry.load(ROOT / "models.toml")
    R.register_providers(reg["providers"])
    assert {"sarvam", "zai", "zai-coding"} <= set(reg["providers"])
    for m in reg["models"]:
        prefix, _, _ = R.split_model(m["model"])
        R.check_effort(prefix, m.get("effort") or R.top_effort(prefix))
    sarvam = reg["providers"]["sarvam"]
    assert sarvam["base_url"] == "https://api.sarvam.ai/v2" and sarvam["images"] is False
    assert R.PROVIDER_EFFORTS["sarvam/"] == ("low", "medium", "high", "max")
    assert R.top_effort("zai/") == "max"


@pytest.mark.parametrize("body, says", [
    ('[providers.x]\nbase_url = "https://x/v1"\nmax_token = 5\n', "unknown field max_token"),
    ('[providers.x]\nbase_url = "x.com"\n', "base_url"),
    ('[providers.x]\nbase_url = "https://x/v1"\ntoken_param = "max_output"\n', "token_param"),
    ('[providers.X]\nbase_url = "https://x/v1"\n', "lower-case"),
    ('[providers.x]\nbase_url = "https://x/v1"\nmax_tokens = 0\n', "above 0"),
    ('[[models]]\nmodel = "x"\n', "<provider>/<model id>"),
    ('[[models]]\nmodel = "a/b"\n[[models]]\nmodel = "c/b"\n', "two models are named 'b'"),
    ('[[models]]\nmodel = "a/b"\nprice = { input = 1 }\n', "price"),
    ('[model]\nx = 1\n', "unknown section"),
])
def test_a_models_file_mistake_is_refused_with_where_and_why(tmp_path, body, says):
    with pytest.raises(SystemExit, match=says.replace("(", r"\(").replace(")", r"\)")):
        registry.load(write(tmp_path, body))


def test_a_built_in_provider_cannot_be_replaced_and_levels_are_the_harness_levels():
    with pytest.raises(SystemExit, match="built-in provider"):
        R.register_providers({"openai": registry._provider("f", "openai", {"base_url": "https://x/v1"})})
    with pytest.raises(SystemExit, match="extreme is not a level"):
        R.register_providers({"x": registry._provider("f", "x", {"base_url": "https://x/v1",
                                                                  "effort": {"extreme": {}}})})


def test_env_file_fills_only_what_is_unset_and_never_returns_a_value(tmp_path):
    p = tmp_path / ".env"
    p.write_text("# keys\nexport A_KEY='s3cret'\nB_KEY=\"b\"\nC_KEY=from-file\nEMPTY=\n")
    env = {"C_KEY": "from-shell"}
    assert registry.load_env_file(p, env) == ["A_KEY", "B_KEY"]
    assert env == {"A_KEY": "s3cret", "B_KEY": "b", "C_KEY": "from-shell"}
    assert registry.load_env_file(p, {registry.NO_DOTENV: "1"}) == []
    p.write_text("no equals sign\n")
    with pytest.raises(SystemExit, match=r"\.env:1"):
        registry.load_env_file(p, {})


# ── requests on the wire ────────────────────────────────────────────────────

def test_a_sarvam_request_is_what_its_docs_ask_for(monkeypatch):
    """/v2, Bearer, max_tokens (not max_completion_tokens) at the provider's
    cap, reasoning_effort at the top level, every message a plain string,
    stream_options for the usage; reasoning_content is thinking, not the reply."""
    opts = registry.load(ROOT / "models.toml")["providers"]["sarvam"]
    seen = wire(monkeypatch, [chunk({"role": "assistant", "reasoning_content": "```submit\nDRAFT\n```"}),
                              chunk({"content": FENCE}, finish="stop"),
                              chunk(choices=False, usage=(120, 40))])
    usage: list = []
    call = R.openai_compat_call("sarvam-105b", None, usage, "sk-test", opts["base_url"], "high", opts=opts)
    assert call("sys", TURNS) == FENCE
    req = seen[0]
    assert req["url"] == "https://api.sarvam.ai/v2/chat/completions"
    assert req["headers"]["authorization"] == "Bearer sk-test"
    body = req["body"]
    assert body["max_tokens"] == 16384 and "max_completion_tokens" not in body
    assert body["reasoning_effort"] == "high"
    assert body["stream"] is True and body["stream_options"] == {"include_usage": True}
    assert [m["content"] for m in body["messages"]] == ["sys", "Begin.\n\nspec", "```python\nx = 1\n```", "obs"]
    assert usage[0]["input_tokens"] == 120 and usage[0]["output_tokens"] == 40
    assert call.effort_sent() == "high" and call.context_hint == 128000


def test_a_zai_request_sends_no_stream_options_and_reads_usage_off_the_last_frame(monkeypatch):
    opts = registry.load(ROOT / "models.toml")["providers"]["zai"]
    seen = wire(monkeypatch, [chunk({"role": "assistant", "reasoning_content": "hm"}),
                              chunk({"content": FENCE}, finish="stop", usage=(50, 9))])
    usage: list = []
    call = R.openai_compat_call("glm-5.4", 4000, usage, "k", opts["base_url"], None, opts=opts)
    assert call("sys", TURNS[:1]) == FENCE
    body = seen[0]["body"]
    assert seen[0]["url"] == "https://api.z.ai/api/paas/v4/chat/completions"
    assert "stream_options" not in body
    assert body["max_tokens"] == 4000                     # --max-tokens wins over the provider's cap
    assert body["reasoning_effort"] == "max"              # unset: the provider's top level
    assert usage[0]["output_tokens"] == 9


def test_extra_body_auth_header_and_an_effort_table_merge(monkeypatch):
    opts = registry._provider("f", "acme", {
        "base_url": "https://acme.example/v1", "key_env": "ACME_KEY", "auth_header": "api-subscription-key",
        "token_param": "max_completion_tokens", "extra_body": {"thinking": {"type": "enabled", "keep": 1}},
        "effort": {"none": {"thinking": {"type": "disabled"}}, "high": {"reasoning_effort": "high"}}})
    seen = wire(monkeypatch, [chunk({"content": FENCE}, finish="stop", usage=(1, 1))])
    call = R.openai_compat_call("m", 100, [], "k1", opts["base_url"], "none", opts=opts)
    call("sys", TURNS[:1])
    body, headers = seen[0]["body"], seen[0]["headers"]
    assert body["thinking"] == {"type": "disabled", "keep": 1} and "reasoning_effort" not in body
    assert body["max_completion_tokens"] == 100 and "max_tokens" not in body
    assert headers["api-subscription-key"] == "k1" and headers["authorization"] == "Bearer k1"
    with pytest.raises(SystemExit, match="no effort 'low'"):
        R.openai_compat_call("m", None, [], "k", opts["base_url"], "low", opts=opts)


def test_a_built_in_provider_request_is_unchanged(monkeypatch):
    """xAI: content as a list of parts, no cap unless given, under
    max_completion_tokens, and no field a models.toml option adds."""
    seen = wire(monkeypatch, [chunk({"content": FENCE}, finish="stop", usage=(1, 1))])
    R.openai_compat_call("grok-4.5", None, [], "k", "https://api.x.ai/v1", None)("sys", TURNS)
    body = seen[0]["body"]
    assert body["messages"][1]["content"] == [{"type": "text", "text": "Begin.\n\nspec"}]
    assert body["messages"][0]["content"] == "sys"
    assert set(body) == {"model", "messages", "stream", "stream_options"}
    seen = wire(monkeypatch, [chunk({"content": FENCE}, finish="stop", usage=(1, 1))])
    R.openai_compat_call("grok-4.5", 900, [], "k", "https://api.x.ai/v1", None)("sys", TURNS)
    assert seen[0]["body"]["max_completion_tokens"] == 900 and "max_tokens" not in seen[0]["body"]


def test_build_call_gives_a_models_file_provider_its_window(monkeypatch):
    R.register_providers(registry.load(ROOT / "models.toml")["providers"])
    monkeypatch.setenv("SARVAM_API_KEY", "k")
    call = R.build_call("sarvam/sarvam-105b", None, [], ROOT)
    assert call.context_window == 128000 and call.context_tokens == 128000
    assert call.effort_sent() == "max"


def test_run_refuses_image_cases_for_a_provider_that_reads_none(tmp_path):
    import subprocess
    env = {**os.environ, "SARVAM_API_KEY": "k"}
    r = subprocess.run([sys.executable, str(ROOT / "harness/run.py"), "--model", "sarvam/sarvam-105b",
                        "--cases", str(ROOT / "tests/fixtures/t1"), "--models-file", str(ROOT / "models.toml"),
                        "--out", str(tmp_path / "o.json"), "--work", str(tmp_path / "w")],
                       capture_output=True, text=True, env=env, timeout=120)
    assert r.returncode != 0 and "takes no images" in r.stderr
    assert not (tmp_path / "o.json").exists()


# ── tools/bench.py ──────────────────────────────────────────────────────────

MODELS = """
[providers.acme]
base_url = "https://acme.example/v1"
key_env = "ACME_KEY"
images = false

[[models]]
name = "acme-1"
model = "acme/one"

[[models]]
model = "openai/gpt-x"

[[models]]
name = "oracle"
model = "mock/oracle"
enabled = false
args = ["--unsafe-local"]        # the suite runs without Docker when it has none
"""


def test_plan_skips_a_model_without_its_key_and_gives_a_text_model_only_text_cases(tmp_path, monkeypatch):
    for k in ("ACME_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    reg = registry.load(write(tmp_path, MODELS))
    R.register_providers(reg["providers"])
    cases = bench.find_cases([str(ROOT / "tests/fixtures/t1"), str(ROOT / "tests/fixtures/t7")], R)
    rows = {r["name"]: r for r in bench.plan(reg, None, cases, None, R)}
    assert set(rows) == {"acme-1", "gpt-x"}                       # a disabled model runs only when named
    assert rows["acme-1"]["skip"] == "set ACME_KEY in .env"
    assert rows["gpt-x"]["skip"] == "set OPENAI_API_KEY in .env"
    monkeypatch.setenv("ACME_KEY", "k")
    rows = {r["name"]: r for r in bench.plan(reg, ["acme-1", "oracle"], cases, None, R)}
    assert rows["acme-1"]["skip"] is None and rows["oracle"]["skip"] is None
    assert [c.parent.name for c in rows["acme-1"]["cases"]] == ["t7"]
    assert "left out" in rows["acme-1"]["note"]
    assert len(rows["oracle"]["cases"]) == len(cases)
    with pytest.raises(SystemExit, match="nope not in"):
        bench.plan(reg, ["nope"], cases, None, R)


def _results(path: Path, model: str, recs: list[dict], effort=None) -> None:
    path.write_text(json.dumps({"model": model, "effort": effort, "cases": recs}))


def _rec(case: str, score=None, **kw) -> dict:
    return {"case": f"examples/task7/cases/{case}", "case_id": case, "seconds": 10,
            "tokens": {"input": 1_000_000, "cached": 0, "output": 100_000, "calls": 2},
            "score": score, **kw}


def test_the_leaderboard_ranks_by_mean_and_holds_pending_out_of_it(tmp_path):
    full = {"score": 1.0, "volume_ratio": 1.0, "extent_ratios": [1.0, 1.0, 1.0]}
    big = {"score": 1.0, "volume_ratio": 8.0, "extent_ratios": [2.0, 2.0, 2.0]}
    _results(tmp_path / "a.json", "acme/one", [_rec("case01", full), _rec("case02", big),
                                               _rec("case03", None)], effort="high")
    _results(tmp_path / "b.json", "acme/two", [_rec("case01", {"score": 0.5}),
                                               _rec("case02", None, error="APIConnectionError: reset")])
    (tmp_path / "bench.json").write_text(json.dumps({
        "started": "t", "cases_arg": ["examples/task7"], "n_cases": 3, "rounds": None, "reps": 1,
        "models": [{"name": "a", "model": "acme/one", "files": ["a.json"], "n_cases": 3,
                    "price": {"input": 10.0, "cached": 0.25, "output": 25.0, "currency": "INR"}},
                   {"name": "b", "model": "acme/two", "files": ["b.json"], "n_cases": 3},
                   {"name": "c", "model": "acme/three", "files": [], "skip": "set C_KEY in .env"}]}))
    text, data = bench.leaderboard(tmp_path)
    a, b = data["rows"]
    assert a["name"] == "a" and a["score"] == pytest.approx(2 / 3) and a["complete"]
    assert a["no_answer"] == 1 and a["size_ok"] == 1 and a["size_n"] == 2 and a["effort"] == "high"
    # the price frozen in bench.json, in rupees, shown in USD at the table's rate
    fx = bench.prices()["_fx"]["INR"]["per_usd"]
    assert a["currency"] == "INR" and a["price_from"] == "models.toml"
    assert a["spend_native"] == pytest.approx(3 * (10.0 + 2.5)) and a["spend"] == pytest.approx(37.5 / fx)
    assert a["cost_per_case"] == pytest.approx(12.5 / fx)
    # two of three episodes at 0.90 or above: cost-of-pass is the three over the two
    assert a["solved_episodes"] == 2 and a["cost_per_solved"] == pytest.approx(37.5 / fx / 2)
    assert a["output_per_case"] == 100_000 and a["calls_per_case"] == 2
    assert b["score"] == 0.5 and not b["complete"] and b["pending"] == 1 and b["missing"] == 1
    assert b["cost_per_case"] is None and b["spend"] is None and b["score_ci"] is None
    assert "| 1 | a | high | 0.667 | 0.000–1.000 | 2/3 | 1 | 0 | 1/2 | $0.133 | $0.200 |" in text
    assert "| 2 | b | - | 0.500 * | - | 0/1 | 0 | 2 | - | - | - |" in text
    assert "₹37.50" in text and "c (acme/three) not run: set C_KEY in .env" in text
    assert "b: no price for acme/two" in text
    assert "| T7/case02 | - | 1.000 | pending |" in text and "| T7/case03 | - | 0 (no answer) |  |" in text


def test_the_leaderboard_scores_each_tier_apart(tmp_path):
    _results(tmp_path / "a.json", "acme/one", [_rec("case01", {"score": 1.0}), _rec("case02", {"score": 0.5}),
                                               _rec("case03", None, error="RateLimitError: 429")])
    (tmp_path / "bench.json").write_text(json.dumps({
        "started": "t", "cases_arg": ["examples/task7"], "n_cases": 3, "rounds": None, "reps": 1,
        "case_tiers": {"T7/case01": "easy", "T7/case02": "hard", "T7/case03": "hard"},
        "models": [{"name": "a", "model": "acme/one", "files": ["a.json"], "n_cases": 3}]}))
    text, data = bench.leaderboard(tmp_path)
    (a,) = data["rows"]
    assert a["tiers"]["easy"] == {"score": 1.0, "resolved": 1, "pending": 0}
    assert a["tiers"]["hard"] == {"score": 0.5, "resolved": 1, "pending": 1}
    assert "| # | model | effort | score | 95% CI | easy (1) | hard (2) |" in text
    assert "| 1 | a | - | 0.750 * | 0.500–1.000 | 1.000 | 0.500 * |" in text
    assert "| T7/case03 | hard | pending |" in text


def _tiered(tmp_path, tiers: list[str]) -> list[Path]:
    """One case per tier; "extreme brief" is an extreme brief, paired with
    the first full extreme case."""
    out = []
    for i, t in enumerate(tiers, 1):
        c = tmp_path / f"case{i:02d}"
        c.mkdir()
        tier, _, brief = t.partition(" ")
        m = {"difficulty": tier}
        if brief:
            m.update(detail="brief", pair=next(o.name for o, ot in zip(out, tiers) if ot == tier))
        (c / "case.json").write_text(json.dumps(m))
        out.append(c)
    return out


def test_selection_by_tier_per_tier_and_limit(tmp_path):
    cases = _tiered(tmp_path, ["easy", "easy", "easy", "medium", "medium", "hard", "extreme", "extreme"])
    names = lambda cs: [c.name for c in cs]
    assert names(bench.select(cases)) == names(cases)
    assert names(bench.select(cases, ["hard", "extreme"])) == ["case06", "case07", "case08"]
    assert names(bench.select(cases, per_tier=1)) == ["case01", "case04", "case06", "case07"]
    # round robin, easiest first: a small run still spans the tiers
    assert names(bench.select(cases, limit=5)) == ["case01", "case02", "case04", "case06", "case07"]
    assert names(bench.select(cases, ["easy", "extreme"], per_tier=2, limit=3)) == ["case01", "case02", "case07"]


def test_a_brief_is_a_group_of_its_own_and_detail_selects_it(tmp_path):
    cases = _tiered(tmp_path, ["easy", "extreme", "extreme", "extreme brief", "extreme brief"])
    names = lambda cs: [c.name for c in cs]
    assert [bench.group_of(c) for c in cases] == ["easy", "extreme", "extreme", "extreme brief", "extreme brief"]
    assert bench.pair_of(cases[3]) == bench.case_label(cases[1]) and bench.pair_of(cases[1]) is None
    # --difficulty names the tier, so it keeps a tier's briefs too
    assert names(bench.select(cases, ["extreme"])) == ["case02", "case03", "case04", "case05"]
    assert names(bench.select(cases, detail="brief")) == ["case04", "case05"]
    assert names(bench.select(cases, detail="full")) == ["case01", "case02", "case03"]
    # per tier and the round robin count the briefs as a group
    assert names(bench.select(cases, per_tier=1)) == ["case01", "case02", "case04"]
    assert names(bench.select(cases, limit=4)) == ["case01", "case02", "case03", "case04"]


def test_the_leaderboard_gives_the_briefs_a_column_and_the_gap_to_their_full_cases(tmp_path):
    _results(tmp_path / "a.json", "acme/one", [_rec("case16", {"score": 1.0}), _rec("case17", {"score": 0.8}),
                                               _rec("case21", {"score": 0.4}), _rec("case22", None)])
    _results(tmp_path / "b.json", "acme/two", [_rec("case16", {"score": 0.5}), _rec("case17", {"score": 0.5}),
                                               _rec("case21", {"score": 0.5}),
                                               _rec("case22", None, error="APIConnectionError: reset")])
    (tmp_path / "bench.json").write_text(json.dumps({
        "started": "t", "cases_arg": ["examples/task7"], "n_cases": 4, "rounds": None, "reps": 1,
        "case_tiers": {"T7/case16": "extreme", "T7/case17": "extreme",
                       "T7/case21": "extreme brief", "T7/case22": "extreme brief"},
        "case_pairs": {"T7/case21": "T7/case16", "T7/case22": "T7/case17"},
        "models": [{"name": "a", "model": "acme/one", "files": ["a.json"], "n_cases": 4},
                   {"name": "b", "model": "acme/two", "files": ["b.json"], "n_cases": 4}]}))
    text, data = bench.leaderboard(tmp_path)
    a, b = data["rows"]
    # a: (1.0 - 0.4) and (0.8 - 0) for the brief it gave no answer to
    assert a["brief_gap"] == {"gap": pytest.approx(0.7), "n": 2}
    # b: case22 is pending, so only one pair counts, and the column says so
    assert b["brief_gap"] == {"gap": 0.0, "n": 1}
    assert "| # | model | effort | score | 95% CI | extreme (2) | extreme brief (2) | brief gap (2) |" in text
    assert "| 1 | a | - | 0.550 | 0.200–0.900 | 0.900 | 0.200 | +0.700 |" in text
    assert "| 2 | b | - | 0.500 * | 0.500–0.500 | 0.500 | 0.500 * | +0.000 (1) |" in text
    assert "| T7/case21 | extreme brief | 0.400 | 0.500 |" in text
    assert data["case_pairs"] == {"T7/case21": "T7/case16", "T7/case22": "T7/case17"}


def test_the_shipped_t7_cases_are_five_per_tier_and_five_extreme_briefs():
    cases = bench.find_cases([str(ROOT / "examples/task7")], R)
    groups = [bench.group_of(c) for c in cases]
    assert {t: groups.count(t) for t in set(groups)} == {
        "easy": 5, "medium": 5, "hard": 5, "extreme": 5, "extreme brief": 5}
    # each brief pairs with a full extreme case, a different one each
    pairs = [bench.pair_of(c) for c in cases if bench.detail_of(c) == "brief"]
    full = {bench.case_label(c) for c in cases if bench.group_of(c) == "extreme"}
    assert sorted(pairs) == sorted(full)


def test_bench_runs_the_oracle_end_to_end(tmp_path):
    """The whole path with no key: bench -> harness/run.py -> episode ->
    score -> leaderboard, on the T7 fixture."""
    out = tmp_path / "run"
    code = bench.main(["--models-file", str(write(tmp_path, MODELS)), "--models", "oracle",
                       "--cases", str(ROOT / "tests/fixtures/t7"), "--out", str(out), "--workers", "1"])
    assert code == 0
    data = json.loads((out / "leaderboard.json").read_text())
    (row,) = data["rows"]
    assert row["name"] == "oracle" and row["score"] == 1.0 and row["complete"]
    assert row["size_ok"] == 1
    assert (out / "oracle.log").exists() and (out / "leaderboard.md").exists()
    assert bench.main(["--report", str(out)]) == 0
