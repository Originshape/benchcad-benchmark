#!/usr/bin/env python
"""Check tools/prices.json against two public price tables.

    uv run tools/check_prices.py                    # fetch the refs pinned in _crosscheck
    uv run tools/check_prices.py --genai g.json --litellm l.json   # files already downloaded
    uv run tools/check_prices.py --on 2027-01-02    # LiteLLM against the entries in effect that day

The two tables are pydantic's genai-prices (prices/new_data/v2/data.json at a
release tag) and LiteLLM's model_prices_and_context_window.json (at a
commit), both pinned in tools/prices.json _crosscheck so a check can be
repeated. Every USD entry is compared, field by field: input, cached (cache
reads), output, cache_write (Anthropic's 1-hour rate, OpenAI's default: the
lifetimes the harness asks for) and the long-context rates and threshold.
genai-prices keeps dated prices (a constraint start_date), so each dated
entry is compared with its own; LiteLLM keeps one price per model, so only
the entry in effect on --on (default today, UTC) is compared with it.

A price in another currency (Sarvam, INR) is in neither table and is
skipped; a model a table does not list is said, not failed. Exit 0 when
every price that both list agrees, 1 when one differs, 2 when a table could
not be read. Run by hand before each release of the price table; the
harness never fetches a price while it runs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.core_score import in_effect, prices  # noqa: E402

FIELDS = ("input", "cached", "output", "cache_write")
# genai-prices provider ids and fields, by the prefix of our model ids.
GENAI_PROVIDER = {"anthropic": "anthropic", "openai": "openai", "gemini": "google", "zai": "zai"}
GENAI_FIELD = {"input": "input_mtok", "cached": "cache_read_mtok", "output": "output_mtok"}
GENAI_WRITE = {"anthropic": "cache_write_1h_mtok", "openai": "cache_write_mtok"}
# LiteLLM keys and per-token fields.
LITELLM_KEY = {"anthropic": "{id}", "openai": "{id}", "gemini": "gemini/{id}", "zai": "zai/{id}"}
LITELLM_FIELD = {"input": "input_cost_per_token", "cached": "cache_read_input_token_cost",
                 "output": "output_cost_per_token"}
LITELLM_WRITE = {"anthropic": "cache_creation_input_token_cost_above_1hr",
                 "openai": "cache_creation_input_token_cost"}


def ours_flat(p: dict) -> dict:
    """One of our entries as {field: rate}, long-context ones prefixed."""
    out = {k: float(p[k]) for k in FIELDS if k in p}
    for k, v in (p.get("long_context") or {}).items():
        out[f"long_context.{k}"] = float(v)
    return out


def genai_flat(prices_: dict, provider: str) -> dict:
    """One genai-prices `prices` block as ours_flat would write it: a tiered
    rate ({base, tiers}) is its base and its first tier, the tier's start the
    long-context threshold; more tiers than one is said (`tiers`)."""
    fields = dict(GENAI_FIELD)
    if provider in GENAI_WRITE:
        fields["cache_write"] = GENAI_WRITE[provider]
    out: dict = {}
    for ours, theirs in fields.items():
        v = prices_.get(theirs)
        if v is None:
            continue
        if isinstance(v, dict):
            out[ours] = float(v["base"])
            tiers = v.get("tiers") or []
            if tiers:
                out["long_context.over_input_tokens"] = float(tiers[0]["start"])
                out[f"long_context.{ours}"] = float(tiers[0]["price"])
            if len(tiers) > 1:
                out["tiers"] = float(len(tiers))
        else:
            out[ours] = float(v)
    return out


def genai_model(table: list, model: str) -> dict | None:
    """{start date or None: flat prices} for our `provider/id` in genai-prices,
    or None when it does not list it. The model is found by its id, case
    ignored (genai-prices names Z.ai's GLM-5.4 in capitals)."""
    prefix, _, mid = model.partition("/")
    provider = GENAI_PROVIDER.get(prefix)
    for p in table:
        if p.get("id") != provider:
            continue
        for m in p.get("models", []):
            if str(m.get("id", "")).lower() == mid.lower():
                blocks = m["prices"] if isinstance(m["prices"], list) else [{"prices": m["prices"]}]
                return {(b.get("constraint") or {}).get("start_date"): genai_flat(b["prices"], prefix)
                        for b in blocks}
    return None


def litellm_model(table: dict, model: str) -> dict | None:
    """Our `provider/id`'s prices in LiteLLM, per 1M tokens, as ours_flat
    would write them, or None when it does not list it. The long-context
    rates are the fields ending _above_<N>k_tokens, N the threshold."""
    prefix, _, mid = model.partition("/")
    key = LITELLM_KEY.get(prefix, "{id}").format(id=mid)
    e = table.get(key)
    if not isinstance(e, dict):
        return None
    fields = dict(LITELLM_FIELD)
    if prefix in LITELLM_WRITE:
        fields["cache_write"] = LITELLM_WRITE[prefix]
    out = {ours: round(e[theirs] * 1e6, 6) for ours, theirs in fields.items() if e.get(theirs) is not None}
    sizes = sorted({int(m.group(1)) for k in e if (m := re.fullmatch(r"input_cost_per_token_above_(\d+)k_tokens", k))})
    if sizes:
        n = sizes[0]
        out["long_context.over_input_tokens"] = float(n * 1000)
        for ours, theirs in fields.items():
            v = e.get(f"{theirs}_above_{n}k_tokens")
            if v is not None:
                out[f"long_context.{ours}"] = round(v * 1e6, 6)
        if len(sizes) > 1:
            out["tiers"] = float(len(sizes))
    return out


def differences(ours: dict, theirs: dict) -> list[tuple[str, float | None, float | None]]:
    """(field, ours, theirs) for each field the two do not agree on: a
    different rate, or a rate one has and the other does not."""
    out = []
    for k in sorted(set(ours) | set(theirs)):
        a, b = ours.get(k), theirs.get(k)
        if a is None or b is None or abs(a - b) > 1e-9 * max(1.0, abs(a)):
            out.append((k, a, b))
    return out


def entries(table: dict) -> list[tuple[str, dict]]:
    """(model, entry) for every price in our table, a dated list in order."""
    out = []
    for model, v in table.items():
        if model.startswith("_"):
            continue
        for p in (v if isinstance(v, list) else [v]):
            out.append((model, p))
    return out


def check(table: dict, genai: list | None, litellm: dict | None, day: str) -> tuple[list[str], int]:
    """The report's lines and the count of prices that differ."""
    lines, bad = [], 0
    for model, p in entries(table):
        span = (f" from {p['from']}" if p.get("from") else "") + (f" until {p['until']}" if p.get("until") else "")
        label = model + span
        if p.get("currency", "USD") != "USD":
            lines.append(f"  {label}: skipped, priced in {p['currency']} (in neither table)")
            continue
        mine = ours_flat(p)
        said = []
        if genai is not None:
            g = genai_model(genai, model)
            if g is None:
                said.append("genai-prices: not listed")
            elif p.get("from") not in g:
                said.append(f"genai-prices: no price starting {p.get('from') or 'with no date'}")
                bad += 1
            else:
                diff = differences(mine, g[p.get("from")])
                bad += bool(diff)
                said.append("genai-prices: ok" if not diff else "genai-prices: DIFFERS " + _show(diff))
        if litellm is not None:
            if in_effect(table[model], day) is not p:
                said.append(f"LiteLLM: not compared (not in effect on {day})")
            else:
                lt = litellm_model(litellm, model)
                if lt is None:
                    said.append("LiteLLM: not listed")
                else:
                    diff = differences(mine, lt)
                    bad += bool(diff)
                    said.append("LiteLLM: ok" if not diff else "LiteLLM: DIFFERS " + _show(diff))
        lines.append(f"  {label}: " + "; ".join(said))
    return lines, bad


def _show(diff: list) -> str:
    f = lambda v: "-" if v is None else f"{v:g}"                          # noqa: E731
    return ", ".join(f"{k} ours {f(a)} theirs {f(b)}" for k, a, b in diff)


def load(where: str):
    """JSON from a local file, or from a URL (the only network this tool,
    or anything in the harness, does for a price)."""
    if re.match(r"https?://", where):
        req = urllib.request.Request(where, headers={"User-Agent": "benchcad-check-prices"})
        with urllib.request.urlopen(req, timeout=60) as r:                # noqa: S310 (a pinned https URL)
            return json.loads(r.read())
    return json.loads(Path(where).read_text())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--table", default=str(ROOT / "tools/prices.json"), help="the price table to check")
    ap.add_argument("--genai", help="genai-prices data.json (file or URL); default: the ref in _crosscheck")
    ap.add_argument("--litellm", help="LiteLLM model_prices_and_context_window.json (file or URL); "
                                      "default: the ref in _crosscheck")
    ap.add_argument("--on", default=time.strftime("%Y-%m-%d", time.gmtime()),
                    help="the day whose prices LiteLLM is compared with (default today, UTC)")
    a = ap.parse_args(argv)
    table = prices() if a.table == str(ROOT / "tools/prices.json") else json.loads(Path(a.table).read_text())
    cc = table.get("_crosscheck") or {}
    srcs = {"genai": a.genai or cc.get("genai_prices_url", "").format(ref=cc.get("genai_prices", "")),
            "litellm": a.litellm or cc.get("litellm_url", "").format(ref=cc.get("litellm", ""))}
    got = {}
    for name, where in srcs.items():
        if not where:
            print(f"{name}: no source (give --{name}, or _crosscheck in the table)", file=sys.stderr)
            return 2
        try:
            got[name] = load(where)
        except Exception as e:                                           # noqa: BLE001
            print(f"{name}: could not read {where}: {type(e).__name__}: {e}", file=sys.stderr)
            return 2
    print(f"tools/prices.json {table.get('_version', '?')} against genai-prices {cc.get('genai_prices', '?')} "
          f"and LiteLLM {str(cc.get('litellm', '?'))[:12]} (LiteLLM: the prices in effect on {a.on})")
    lines, bad = check(table, got["genai"], got["litellm"], a.on)
    print("\n".join(lines))
    print(f"{bad} price{'s differ' if bad != 1 else ' differs'}" if bad else "every price both tables list agrees")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
