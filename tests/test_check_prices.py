"""tools/check_prices.py: our price table against genai-prices and LiteLLM,
on small tables shaped as theirs are (no network)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import check_prices as K                              # noqa: E402

OURS = {
    "_version": "t",
    "anthropic/claude-haiku-5-5": {"input": 0.1, "cache_write": 0.2, "cached": 0.01, "output": 0.5,
                                   "long_context": {"over_input_tokens": 100000, "input": 0.5,
                                                    "cache_write": 1.0, "cached": 0.05, "output": 2.5}},
    "gemini/gemini-3.8-flash": [{"until": "2026-12-31", "input": 0.75, "cached": 0.075, "output": 3.75},
                                {"from": "2027-01-01", "input": 1.5, "cached": 0.15, "output": 7.5}],
    "zai/glm-5.4": {"input": 1.4, "cached": 0.26, "output": 4.4},
    "acme/unlisted": {"input": 1.0, "cached": 1.0, "output": 1.0},
    "sarvam/sarvam-105b": [{"until": "2026-12-31", "currency": "INR", "input": 10.0, "cached": 0.25, "output": 25.0}],
}
GENAI = [
    {"id": "anthropic", "models": [{"id": "claude-haiku-5-5", "prices": {
        "input_mtok": {"base": 0.1, "tiers": [{"start": 100000, "price": 0.5}]},
        "cache_write_mtok": {"base": 0.125, "tiers": [{"start": 100000, "price": 0.625}]},
        "cache_read_mtok": {"base": 0.01, "tiers": [{"start": 100000, "price": 0.05}]},
        "output_mtok": {"base": 0.5, "tiers": [{"start": 100000, "price": 2.5}]},
        "cache_write_1h_mtok": {"base": 0.2, "tiers": [{"start": 100000, "price": 1}]}}}]},
    {"id": "google", "models": [{"id": "gemini-3.8-flash", "prices": [
        {"prices": {"input_mtok": 0.75, "cache_read_mtok": 0.075, "output_mtok": 3.75}},
        {"constraint": {"start_date": "2027-01-01"},
         "prices": {"input_mtok": 1.5, "cache_read_mtok": 0.15, "output_mtok": 7.5}}]}]},
    {"id": "zai", "models": [{"id": "GLM-5.4", "prices": {"input_mtok": 1.4, "cache_read_mtok": 0.26,
                                                          "output_mtok": 4.6}}]},
]
LITELLM = {
    "claude-haiku-5-5": {"input_cost_per_token": 1e-07, "cache_read_input_token_cost": 1e-08,
                         "output_cost_per_token": 5e-07, "cache_creation_input_token_cost": 1.25e-07,
                         "cache_creation_input_token_cost_above_1hr": 2e-07,
                         "input_cost_per_token_above_100k_tokens": 5e-07,
                         "cache_read_input_token_cost_above_100k_tokens": 5e-08,
                         "output_cost_per_token_above_100k_tokens": 2.5e-06,
                         "cache_creation_input_token_cost_above_1hr_above_100k_tokens": 1e-06,
                         "input_cost_per_token_batches": 5e-08},
    "gemini/gemini-3.8-flash": {"input_cost_per_token": 7.5e-07, "cache_read_input_token_cost": 7.5e-08,
                                "output_cost_per_token": 3.75e-06},
    "zai/glm-5.4": {"input_cost_per_token": 1.4e-06, "cache_read_input_token_cost": 2.6e-07,
                    "output_cost_per_token": 4.4e-06, "cache_creation_input_token_cost": 0},
}


def test_the_rates_are_read_alike_from_all_three_shapes():
    """The 1-hour write rate is Anthropic's (the harness caches for an hour),
    not the 5-minute one both tables also list; a tier is the long-context
    rate and its start the threshold."""
    want = K.ours_flat(OURS["anthropic/claude-haiku-5-5"])
    assert K.genai_model(GENAI, "anthropic/claude-haiku-5-5") == {None: want}
    assert K.litellm_model(LITELLM, "anthropic/claude-haiku-5-5") == want
    assert want["cache_write"] == 0.2 and want["long_context.over_input_tokens"] == 100000
    assert set(K.genai_model(GENAI, "gemini/gemini-3.8-flash")) == {None, "2027-01-01"}
    assert K.genai_model(GENAI, "zai/glm-5.4") is not None                 # GLM-5.4, case ignored
    assert K.genai_model(GENAI, "acme/unlisted") is None and K.litellm_model(LITELLM, "acme/unlisted") is None


def test_a_difference_is_named_a_dated_price_is_checked_against_its_own_and_inr_is_skipped():
    lines, bad = K.check(OURS, GENAI, LITELLM, "2026-12-12")
    text = "\n".join(lines)
    assert bad == 1
    assert "zai/glm-5.4: genai-prices: DIFFERS output ours 4.4 theirs 4.6; LiteLLM: ok" in text
    assert "gemini/gemini-3.8-flash from 2027-01-01: genai-prices: ok; LiteLLM: not compared" in text
    assert "anthropic/claude-haiku-5-5: genai-prices: ok; LiteLLM: ok" in text
    assert "acme/unlisted: genai-prices: not listed; LiteLLM: not listed" in text
    assert "sarvam/sarvam-105b until 2026-12-31: skipped, priced in INR" in text
    # in 2027 LiteLLM's one Flash price is the old one: the new entry differs from it
    lines, bad = K.check(OURS, GENAI, LITELLM, "2027-01-02")
    assert "from 2027-01-01: genai-prices: ok; LiteLLM: DIFFERS cached ours 0.15 theirs 0.075" in "\n".join(lines)


def test_a_rate_one_side_lacks_is_a_difference():
    assert K.differences({"input": 1.0, "cache_write": 2.0}, {"input": 1.0}) == [("cache_write", 2.0, None)]
    assert K.differences({"input": 1.0}, {"input": 1.0 + 1e-12}) == []


def test_main_reads_files_and_exits_1_on_a_difference(tmp_path, capsys):
    for name, data in (("ours.json", OURS), ("g.json", GENAI), ("l.json", LITELLM)):
        (tmp_path / name).write_text(json.dumps(data))
    args = ["--table", str(tmp_path / "ours.json"), "--genai", str(tmp_path / "g.json"),
            "--litellm", str(tmp_path / "l.json"), "--on", "2026-12-12"]
    assert K.main(args) == 1 and "1 price differs" in capsys.readouterr().out
    assert K.main(args[:2] + ["--genai", str(tmp_path / "missing.json")] + args[4:]) == 2
