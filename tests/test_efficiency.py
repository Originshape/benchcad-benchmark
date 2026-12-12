"""Time, tokens and cost next to the score (metrics bench-efficiency-1).

What a record keeps of each call (its seconds, its reasoning, what the
provider said it cost, the attempts that failed), what drive() waited, the
sandbox's seconds, the price a run is costed at, and the leaderboard's
cost, token and time columns. No key and no Docker: the requests go to the
real OpenAI SDK on an httpx MockTransport (tests/test_bench.py wire)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("CADENV_LOCAL", "1")
import harness.run as R                                          # noqa: E402
from harness import registry                                     # noqa: E402
from tools import bench                                          # noqa: E402
from tools import core_score as C                                # noqa: E402
from tests.test_bench import FENCE, TURNS, chunk, wire, write    # noqa: E402

T7 = ROOT / "tests/fixtures/t7/case1"


@pytest.fixture(autouse=True)
def _own_tables(monkeypatch):
    monkeypatch.setattr(R, "PROVIDERS", dict(R.PROVIDERS))
    monkeypatch.setattr(R, "PROVIDER_EFFORTS", dict(R.PROVIDER_EFFORTS))
    monkeypatch.setattr(R.time, "sleep", lambda *_: None)


def usage_frame(prompt: int, completion: int, **extra) -> dict:
    out = chunk(choices=False, usage=(prompt, completion))
    out["usage"].update(extra)
    return out


# ── what a call leaves in the record ────────────────────────────────────────

def test_a_compat_call_keeps_its_seconds_reasoning_and_the_providers_own_cost(monkeypatch):
    opts = registry.load(ROOT / "models.toml")["providers"]["sarvam"]
    wire(monkeypatch, [chunk({"content": FENCE}, finish="stop"),
                       usage_frame(1000, 300, completion_tokens_details={"reasoning_tokens": 200},
                                   cost=0.0042)])
    usage: list = []
    call = R.openai_compat_call("sarvam-105b", None, usage, "k", opts["base_url"], "high", opts=opts)
    call.usage = usage
    assert call("sys", TURNS) == FENCE
    (u,) = usage
    assert u["input_tokens"] == 1000 and u["output_tokens"] == 300 and u["reasoning_tokens"] == 200
    assert u["provider_cost_usd"] == pytest.approx(0.0042) and u["seconds"] >= 0
    tok = R.tokens_record(usage, call)
    assert tok["reasoning"] == 200 and tok["reasoning_calls"] == 1 and tok["calls"] == 1
    assert tok["provider_cost_usd"] == pytest.approx(0.0042) and tok["calls_failed"] == 0
    assert tok["per_call"] == [{"input": 1000, "cached": 0, "output": 300, "reasoning": 200,
                                "provider_cost_usd": 0.0042, "seconds": u["seconds"]}]


def test_a_reply_with_no_usage_is_a_call_of_unknown_size_and_its_cost_a_lower_bound(monkeypatch):
    opts = registry.load(ROOT / "models.toml")["providers"]["zai"]
    wire(monkeypatch, [chunk({"content": FENCE}, finish="stop")])
    usage: list = []
    call = R.openai_compat_call("glm-5.4", 4000, usage, "k", opts["base_url"], None, opts=opts)
    call.usage = usage
    assert call("sys", TURNS[:1]) == FENCE
    assert usage == [{"seconds": usage[0]["seconds"], "usage_unknown": True}]
    tok = R.tokens_record(usage, call)
    assert tok["calls"] == 0 and tok["calls_usage_unknown"] == 1 and tok["output"] == 0
    assert tok["per_call"] == [{"usage_unknown": True, "seconds": usage[0]["seconds"]}]
    c = C.cost_of(C.price_of("zai/glm-5.4", C.prices(), "2026-12-12"), tok)
    assert c["cost"] == 0 and c["lower_bound"]                     # never "this case cost nothing"


def test_a_reply_cut_at_the_output_ceiling_is_marked_truncated(monkeypatch):
    opts = registry.load(ROOT / "models.toml")["providers"]["zai"]
    wire(monkeypatch, [chunk({"content": "First the plate, then the"}, finish="length", usage=(50, 4000))])
    usage: list = []
    call = R.openai_compat_call("glm-5.4", 4000, usage, "k", opts["base_url"], None, opts=opts)
    call.usage = usage
    call("sys", TURNS[:1])                       # no fence each time: handed back after the last try
    assert all(u.get("truncated") for u in usage) and len(usage) == R.ATTEMPTS
    tok = R.tokens_record(usage, call)
    assert tok["truncated_replies"] == R.ATTEMPTS
    assert tok["calls_discarded"] == R.ATTEMPTS - 1 and tok["output_discarded"] == 4000 * (R.ATTEMPTS - 1)


def test_sarvam_gets_one_session_id_per_episode_and_other_providers_none(monkeypatch):
    """x-session-affinity routes an episode's requests to where its prompt
    is cached: the same id on every call of a call object (one episode), a
    new id for the next."""
    reg = registry.load(ROOT / "models.toml")["providers"]
    assert reg["sarvam"]["session_header"] == "x-session-affinity"
    seen = wire(monkeypatch, [chunk({"content": FENCE}, finish="stop", usage=(1, 1))])
    one = R.openai_compat_call("sarvam-105b", None, [], "k", reg["sarvam"]["base_url"], "high", opts=reg["sarvam"])
    one("sys", TURNS[:1])
    one("sys", TURNS)
    other = R.openai_compat_call("sarvam-105b", None, [], "k", reg["sarvam"]["base_url"], "high", opts=reg["sarvam"])
    other("sys", TURNS[:1])
    ids = [s["headers"].get("x-session-affinity") for s in seen]
    assert ids[0] and ids[0] == ids[1] and ids[2] and ids[2] != ids[0]
    seen = wire(monkeypatch, [chunk({"content": FENCE}, finish="stop", usage=(1, 1))])
    R.openai_compat_call("glm-5.4", 100, [], "k", reg["zai"]["base_url"], None, opts=reg["zai"])("sys", TURNS[:1])
    assert "x-session-affinity" not in seen[0]["headers"]


class Limited(Exception):
    status_code = 429


class Reset(ConnectionError):
    pass


def test_drive_counts_its_waits_and_leaves_a_failed_attempt_in_the_usage(monkeypatch):
    """A 429 is a rejected request: no tokens, nothing billed, its seconds
    kept. A dropped connection is an aborted one: the provider may have
    billed what it generated, so its size is unknown, and the reply asked
    again for is discarded from the budget."""
    monkeypatch.setattr(R, "BACKOFF_S", 2)
    usage: list = []
    script = iter([Limited("rate limited"), Reset("connection reset"), FENCE])

    def send(system, turns, drop_images):
        x = next(script)
        if isinstance(x, Exception):
            raise x
        usage.append({"input_tokens": 10, "output_tokens": 5, "seconds": 1.5})
        return x
    call = R.drive(send, "test")
    call.usage = usage
    assert call("sys", TURNS[:1]) == FENCE
    rejected, aborted, ok = usage
    assert rejected["failed"] == "rejected" and "usage_unknown" not in rejected
    assert aborted["failed"] == "aborted" and aborted["usage_unknown"] and aborted["discarded"]
    assert ok == {"input_tokens": 10, "output_tokens": 5, "seconds": 1.5}
    w = call.waits
    assert w["rate_limit_waits"] == 1 and w["rate_limit_wait_s"] >= 1 and w["transient_retries"] == 1
    assert w["backoff_s"] == 2 and w["stalls"] == 0 and w["no_fence_retries"] == 0
    tok = R.tokens_record(usage, call)
    assert tok["calls"] == 1 and tok["calls_failed"] == 2 and tok["calls_usage_unknown"] == 1
    t = R.time_record(100.0, usage, w, {"exec_seconds": 20.0, "exec_wait_seconds": 3.0})
    assert t["model"] == 1.5 and t["waits"] == pytest.approx(w["rate_limit_wait_s"] + 2, abs=0.1)
    assert t["sandbox"] == 20.0 and t["sandbox_wait"] == 3.0
    assert t["other"] == pytest.approx(100 - 1.5 - t["failed_calls"] - t["waits"] - 23, abs=0.2)


def test_the_sandbox_times_the_program_apart_from_its_wait_for_a_slot(tmp_path):
    from envs.common.sandbox import Sandbox
    box = Sandbox(T7, tmp_path / "w")
    res = box.run("import time\ntime.sleep(0.3)\nprint('ok')\n", timeout=60)
    assert res.ok and res.seconds >= 0.3 and res.wait_seconds >= 0


# ── models.toml ─────────────────────────────────────────────────────────────

def test_a_models_file_takes_dated_prices_price_as_and_a_session_header(tmp_path):
    reg = registry.load(write(tmp_path, """
[providers.acme]
base_url = "https://acme.example/v1"
session_header = "x-session-affinity"

[[models]]
model = "acme/one"
price = [{ input = 1, output = 2, until = "2026-12-31" },
         { input = 2, output = 4, cache_write = 3, from = "2027-01-01", currency = "INR" }]

[[models]]
model = "acme/two"
price_as = "zai/glm-5.4"
"""))
    assert reg["providers"]["acme"]["session_header"] == "x-session-affinity"
    one, two = reg["models"]
    assert one["price"] == [{"input": 1.0, "cached": 1.0, "output": 2.0, "currency": "USD", "until": "2026-12-31"},
                            {"input": 2.0, "cached": 2.0, "output": 4.0, "currency": "INR", "cache_write": 3.0,
                             "from": "2027-01-01"}]
    assert two["price_as"] == "zai/glm-5.4"
    assert bench.price_for(two, C.prices()) == (C.prices()["zai/glm-5.4"], "imputed: zai/glm-5.4's list price")
    assert bench.price_for({"model": "mock/oracle"}, {}) == (bench.ZERO_PRICE, "mock: no API call")


@pytest.mark.parametrize("body, says", [
    ('[providers.x]\nbase_url = "https://x/v1"\nsession_header = "x session"\n', "session_header"),
    ('[[models]]\nmodel = "a/b"\nprice_as = "glm"\n', "price_as"),
    ('[[models]]\nmodel = "a/b"\nprice_as = "z/g"\nprice = { input = 1, output = 1 }\n', "not both"),
    ('[[models]]\nmodel = "a/b"\nprice = { input = 1, output = 1, from = "1/1/27" }\n', "YYYY-MM-DD"),
])
def test_a_price_or_session_header_mistake_is_refused(tmp_path, body, says):
    with pytest.raises(SystemExit, match=says):
        registry.load(write(tmp_path, body))


# ── the leaderboard ─────────────────────────────────────────────────────────

def rec(case: str, score, out=100_000, inp=1_000_000, model_s=40.0, day="2026-12-12", **kw) -> dict:
    """A record as harness/run.py writes it since 2026-12-12."""
    return {"case": f"examples/task7/cases/{case}", "case_id": case, "seconds": 100.0,
            "started_at": f"{day}T10:00:00Z", "finished_at": f"{day}T10:01:40Z",
            "tokens": {"input": inp, "cached": 0, "output": out, "calls": 2,
                       "per_call": [{"input": inp // 2, "cached": 0, "output": out // 2, "seconds": model_s / 2}] * 2},
            "time": {"wall": 100.0, "model": model_s, "failed_calls": 0.0, "waits": 5.0,
                     "sandbox": 30.0, "sandbox_wait": 0.0, "other": 25.0},
            "waits": {"rate_limit_waits": 0, "rate_limit_wait_s": 0.0, "stalls": 0, "transient_retries": 1,
                      "no_fence_retries": 0, "backoff_s": 5.0},
            "score": None if score is None else {"score": score}, **kw}


def board(tmp_path: Path, models: list[dict], files: dict[str, list[dict]], **man) -> tuple[str, dict]:
    for name, recs in files.items():
        (tmp_path / name).write_text(json.dumps({"model": "x/x", "effort": None, "cases": recs}))
    (tmp_path / "bench.json").write_text(json.dumps({
        "started": "20261212-100000", "cases_arg": ["examples/task7"], "n_cases": 2, "rounds": None,
        "reps": 1, "models": models, **man}))
    return bench.leaderboard(tmp_path)


USD = {"input": 1.0, "cached": 0.1, "output": 10.0, "currency": "USD"}


def test_reps_are_averaged_within_a_case_before_the_cases(tmp_path):
    """Two reps of two cases: tokens and cost per case are one episode's,
    not two (the sum over a case's reps doubled them); the spend is all four."""
    text, data = board(tmp_path, [{"name": "a", "model": "x/a", "files": ["a.json", "a.rep1.json"],
                                   "n_cases": 2, "price": USD, "price_from": "models.toml"}],
                       {"a.json": [rec("case01", 1.0), rec("case02", 1.0)],
                        "a.rep1.json": [rec("case01", 0.5), rec("case02", 1.0)]}, reps=2)
    (a,) = data["rows"]
    assert a["score"] == pytest.approx(0.875) and a["episodes"] == 4 and a["solved_episodes"] == 3
    assert a["output_per_case"] == 100_000 and a["input_per_case"] == 1_000_000 and a["calls_per_case"] == 2
    assert a["cost_per_case"] == pytest.approx(2.0) and a["spend"] == pytest.approx(8.0)
    assert a["cost_per_solved"] == pytest.approx(8.0 / 3)
    assert a["model_s_median"] == 40.0 and a["sandbox_s_per_case"] == 30.0 and a["wait_s_per_case"] == 5.0
    assert a["retries_per_case"] == 1.0 and a["wall_s_median"] == 100.0
    assert "| 1 | a | - | 0.875 | 0.750–1.000 | 1/2 | 0 | 0 | - | $2.00 | $2.67 | 40 s | 100,000 |" in text


def test_a_free_model_costs_nothing_and_a_model_that_solved_nothing_has_no_cost_of_pass(tmp_path):
    text, data = board(tmp_path, [
        {"name": "dumb", "model": "mock/dumb", "files": ["d.json"], "n_cases": 2},
        {"name": "b", "model": "x/b", "files": ["b.json"], "n_cases": 2, "price": USD, "price_from": "models.toml"}],
        {"d.json": [rec("case01", 0.0), rec("case02", 0.1)], "b.json": [rec("case01", 0.5), rec("case02", 0.2)]})
    b, dumb = data["rows"]
    assert dumb["price_from"] == "mock: no API call" and dumb["cost_per_case"] == 0 and dumb["spend"] == 0
    assert b["cost_per_case"] == pytest.approx(2.0) and b["cost_per_solved"] is None and b["solved_episodes"] == 0
    assert "| $2.00 | ∞ (none solved) |" in text and "| $0 | - (none solved) |" in text


def test_an_imputed_price_and_a_lower_bound_are_flagged(tmp_path):
    """price_as: a model billed by a plan, costed at another model's list
    price (†). A call of unknown size: the cost is a lower bound (?)."""
    lost = rec("case02", 1.0)
    lost["tokens"]["calls_usage_unknown"] = 1
    lost["tokens"]["per_call"] = lost["tokens"]["per_call"] + [{"failed": "aborted", "usage_unknown": True}]
    text, data = board(tmp_path, [{"name": "coding", "model": "zai-coding/glm-5.4-coding", "files": ["c.json"],
                                   "n_cases": 2, "price_as": "zai/glm-5.4"}],
                       {"c.json": [rec("case01", 1.0), lost]})
    (c,) = data["rows"]
    assert c["imputed"] and c["lower_bound"] and c["price_from"] == "imputed: zai/glm-5.4's list price"
    assert c["cost_per_case"] == pytest.approx(1.4 + 0.44)
    assert "| $1.84 ? † | $1.84 ? † |" in text


def test_a_price_is_the_one_in_effect_on_the_records_day_and_converted_at_the_frozen_rate(tmp_path):
    dated = [{"input": 10.0, "cached": 0.25, "output": 25.0, "currency": "INR", "until": "2026-12-31"},
             {"input": 20.0, "cached": 0.5, "output": 50.0, "currency": "INR", "from": "2027-01-01"}]
    fx = {"INR": {"per_usd": 100.0, "date": "2026-12-01"}}
    text, data = board(tmp_path, [{"name": "s", "model": "x/s", "files": ["s.json"], "n_cases": 2,
                                   "price": dated, "price_from": "models.toml"}],
                       {"s.json": [rec("case01", 1.0), rec("case02", 1.0, day="2027-01-02")]}, fx=fx)
    (s,) = data["rows"]
    assert s["spend_native"] == pytest.approx(12.5 + 25.0) and s["spend"] == pytest.approx(0.375)
    assert s["cost_per_case"] == pytest.approx(0.1875) and s["currency"] == "INR"
    assert "$0.375 (₹37.50)" in text and "₹100 per $ (2026-12-01)" in text


def test_an_attempt_resume_replaced_is_spend_and_not_score(tmp_path):
    again = rec("case01", 1.0)
    again["prior_attempts"] = [{"started_at": "2026-12-12T09:00:00Z", "error": "APIConnectionError: reset",
                                "tokens": {"input": 1_000_000, "cached": 0, "output": 0, "calls": 1}}]
    _, data = board(tmp_path, [{"name": "a", "model": "x/a", "files": ["a.json"], "n_cases": 2, "price": USD,
                                "price_from": "models.toml"}], {"a.json": [again, rec("case02", 1.0)]})
    (a,) = data["rows"]
    assert a["prior_attempts"] == 1 and a["spend"] == pytest.approx(2 + 2 + 1)
    assert a["cost_per_case"] == pytest.approx(2.0)          # the case's own episode, not the lost one


def test_a_price_unknown_is_said_and_reprice_reads_the_current_table(tmp_path):
    models = [{"name": "g", "model": "gemini/gemini-3.8-flash", "files": ["g.json"], "n_cases": 2,
               "price": None, "price_from": None}]
    text, data = board(tmp_path, models, {"g.json": [rec("case01", 1.0), rec("case02", 1.0)]})
    # bench.json froze no price (None): the current table is read
    (g,) = data["rows"]
    assert g["price_from"] == "tools/prices.json" and g["cost_per_case"] == pytest.approx(0.75 + 0.375)
    (tmp_path / "g.json").write_text(json.dumps({"model": "g", "cases": [rec("case01", 1.0, day="2026-06-01")]}))
    text, data = bench.leaderboard(tmp_path)
    (g,) = data["rows"]
    assert g["cost_per_case"] == pytest.approx(0.75 + 0.375)  # the first entry has no from: it covers June
    frozen = [{**models[0], "price": {"input": 0.5, "cached": 0.05, "output": 1.0, "currency": "USD"},
               "price_from": "tools/prices.json"}]
    board(tmp_path, frozen, {"g.json": [rec("case01", 1.0), rec("case02", 1.0)]}, prices_version="old")
    assert bench.leaderboard(tmp_path)[1]["rows"][0]["cost_per_case"] == pytest.approx(0.6)
    text, data = bench.leaderboard(tmp_path, reprice=True)
    assert data["rows"][0]["cost_per_case"] == pytest.approx(1.125) and data["repriced"]
    assert "as of now (--reprice)" in text


def test_the_leaderboard_writes_both_charts_and_marks_the_frontier(tmp_path):
    models = [{"name": n, "model": f"x/{n}", "files": [f"{n}.json"], "n_cases": 2,
               "price": {**USD, "output": o}, "price_from": "models.toml"} for n, o in
              (("cheap", 1.0), ("dear", 50.0), ("waste", 20.0))]
    board(tmp_path, models, {"cheap.json": [rec("case01", 0.5), rec("case02", 0.5)],
                             "dear.json": [rec("case01", 1.0, model_s=100.0), rec("case02", 1.0, model_s=100.0)],
                             "waste.json": [rec("case01", 0.2, model_s=200.0), rec("case02", 0.2, model_s=200.0)]})
    text = bench.write_leaderboard(tmp_path)
    assert "pareto_cost.svg" in text and "pareto_time.svg" in text
    svg = (tmp_path / "pareto_cost.svg").read_text()
    assert svg.startswith("<svg") and svg.count('class="on"') == 2 and svg.count('class="off"') == 1
    assert "is both cheaper and better" in svg
    assert "is both faster and better" in (tmp_path / "pareto_time.svg").read_text()
    data = json.loads((tmp_path / "leaderboard.json").read_text())
    assert data["metrics_version"] == bench.METRICS_VERSION and data["repriced"] is False
    assert {"cost_per_case", "cost_per_solved", "score_ci", "model_s_median", "spend"} <= set(data["rows"][0])
    assert bench.frontier([(1, 0.5, "a"), (2, 0.4, "b"), (3, 0.9, "c")]) == [(1, 0.5, "a"), (3, 0.9, "c")]


# ── a record, end to end ────────────────────────────────────────────────────

def _run(*args) -> dict:
    from envs.common.sandbox import is_secret_env
    env = {k: v for k, v in os.environ.items() if not is_secret_env(k)}
    r = subprocess.run([sys.executable, str(ROOT / "harness/run.py"), *args], cwd=ROOT,
                       capture_output=True, text=True, env=env, timeout=300)
    assert r.returncode == 0, r.stdout + r.stderr
    return r


def test_a_record_says_when_it_ran_where_its_time_went_and_what_resume_replaced(tmp_path):
    out, work = tmp_path / "r.json", tmp_path / "w"
    args = ("--model", "mock/oracle", "--cases", str(T7.relative_to(ROOT)), "--rounds", "2",
            "--out", str(out), "--work", str(work))
    _run(*args)
    (r,) = json.loads(out.read_text())["cases"]
    assert r["started_at"].endswith("Z") and r["finished_at"] >= r["started_at"]
    assert r["rounds_played"] == 1 and r["summaries"] == 0
    t = r["time"]
    assert {"wall", "model", "failed_calls", "waits", "sandbox", "sandbox_wait", "other"} <= set(t)
    assert t["wall"] == r["seconds"] and t["sandbox"] > 0
    assert r["tokens"]["calls_failed"] == 0 and r["tokens"]["per_call"] == []
    # an episode lost to an API error, run again by --resume: its spend is kept
    doc = json.loads(out.read_text())
    doc["cases"][0].update(error="APIConnectionError: reset", score=None, step=None,
                           tokens={"input": 900, "cached": 0, "output": 40, "calls": 1, "per_call": []})
    out.write_text(json.dumps(doc))
    _run(*args, "--resume")
    (r2,) = json.loads(out.read_text())["cases"]
    assert "error" not in r2 and r2["score"]
    (prior,) = r2["prior_attempts"]
    assert prior["error"] == "APIConnectionError: reset" and prior["tokens"]["input"] == 900
    assert prior["started_at"] == r["started_at"] and prior["time"] == r["time"]
