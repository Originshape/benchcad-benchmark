# BenchCAD Core

Tasks T1 to T6, their scorers, the harness and the sandbox come from
[BenchCAD 2.1](https://github.com/BenchCAD-org/benchcad-2-main), by the BenchCAD team. This page
keeps their instructions for the Core benchmark. The Core dataset is theirs, and you need their
[access approval](https://benchcad.com/access.html) to download it; this repository does not
redistribute it. For questions about T1 to T6, the Core dataset or the published lines, contact the
BenchCAD team at benchcad.team@gmail.com.

| Task | Input → Output | Metric |
|---|---|---|
| **T1** | a part drawing → the part (CadQuery) | `part_v1` |
| **T2** | parts (STEP) + assembly drawing → the assembly | `asm_v1` |
| **T3** | four rendered views → the part | `part_v1` |
| **T4** | views of a mechanism → every part + the assembly | `avg_part × asm_v1` |
| **T5** | part drawings + parts + assembly drawing → the assembly | `avg_part × asm_v1` |
| **T6** | photos of a PCB → its schematic | `ecad_v2` |

## Quick start

You need Docker, `libgl1`, and a Hugging Face account with
[Core access](https://benchcad.com/access.html).

```bash
export HF_TOKEN=...  GEMINI_API_KEY=...      # or ANTHROPIC_API_KEY / OPENAI_API_KEY
tools/run_core.sh --model gemini/<model-id> --effort low,medium,high
```

One command does all of the following:
- installs the environment;
- builds the sandbox;
- downloads and verifies the dataset;
- runs all 100 cases and scores them.

Run it again to resume. The summary is `results/core/<model>/core_summary.json`.

| Flag | Meaning |
|---|---|
| `--model` | `anthropic/<id>`, `openai/<id>`, `gemini/<id>`, `xai/<id>`, `openrouter/<id>` |
| `--effort` | comma-separated levels, one run each (default: the provider's full ladder) |
| `--rounds` | default `60`, the published setting; anything else is a smoke run |
| `--token-budget` | output tokens per case, thinking included; default `500000`, the published setting (`0` = none); anything else is a smoke run |
| `--cases` | a task or case directory, for a subset |
| `--set public` | run the Public set instead of Core |
| `--dry-run` | check keys, dataset access and scorers; no API calls |

How each provider's effort level is sent, the auth options and the other flags are in
[`RUNNING.md`](RUNNING.md).

## Versions

| Version | Tag | Use |
|---|---|---|
| **2.1** | [`v2.1`](https://github.com/BenchCAD-org/benchcad-2-main/releases/tag/v2.1) | Recommended. Reasoning carried across rounds; 60 rounds and 500k output tokens per case, both stated to the model, provisional. Task-6 scorer rule B; case files unchanged. |
| 2.1-beta | [`v2.1-beta`](https://github.com/BenchCAD-org/benchcad-2-main/releases/tag/v2.1-beta) | Superseded: reasoning carried; 40 rounds and 500k output tokens per case. |
| 2.0 | [`v2.0-core1`](https://github.com/BenchCAD-org/benchcad-2-main/releases/tag/v2.0-core1) | Only to reproduce the published reference lines (30 rounds, thinking not carried). |

The tags are in BenchCAD's repository. This repository has none, and it adds changes of its own,
so a Core score you report should be run from one of their tags. What each version pins (code
commit, dataset revisions, scorer digest, limits) is in [`releases/`](../releases/README.md). Don't
mix versions. Every record and `core_summary.json` carry `harness_version`, and scores from
different versions are not comparable.

BenchCAD made two changes after `v2.1` was first cut and moved the tag onto them. The harness
version is still 2.1. Neither change touched the prompts, the limits, the metrics or the T6 scorer
digest.

**Tooling only (2026-11-04): cost and token accounting.**
`tools/prices.json` now holds the providers' long-context tiers (Claude Haiku 5.5 over 100,000 prompt
tokens, `gpt-6-astra` over 272K; sources cited in the file), and `tools/core_score.py` prices each
request at its own tier. Records now carry each call's sizes (`tokens.per_call`); older records are
priced as an estimate and labelled so. The token means leave out replies the harness discarded and
asked again for, reported apart as `discarded_*`. Nothing it touches decides a score, and
`results/core_reference.json` is untouched.

**Scoring (2026-11-05): two rules now hold where the code let them slip.** What changed is what
counts as an answer and when a headline prints; no metric changed.
- An episode that ends without a `submit` has no answer, Task 6 included. `harness/run.py` used to
  take a `pred_graph.json` it found in the working directory as the answer whenever the episode
  reported none, which scored an episode that exported the graph in a round and then never submitted,
  and one whose submitted program wrote the file and then failed.
- Every rep of a case must resolve before `tools/core_score.py` prints a headline. A rep whose record
  did not resolve (a scorer timeout, an infrastructure failure) used to be dropped when another rep
  of the same case had, so a line could be a mean over 3 reps of one case and 2 of another with
  nothing saying so. Such a case is now pending, named by rep, and `--provisional` says over what.

Records already written keep their scores: these rules apply to runs made from here on.
`results/core_reference.json` keeps the published 2.0 lines as they were measured, under the harness
that ran them -- one of them, `openai/gpt-6-astra` at `max`, has one Task-6 cell (0.5008) that the
old fallback scored; under the rule above its T6 column would read 0.4222 and its line 0.5893.

## Public set

[`BenchCAD/benchcad-2.0-public`](https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public)
has 100 more cases, with the same tasks and scorers and no overlap with Core.
- Accept its terms once (one click, no review), then add `--set public`.
- Its scores are for trying the harness, not for reporting.
- Nine samples also ship in `examples/`, with no download needed.

## Rounds

A case gets 60 rounds and 500k output tokens, thinking included. It ends at a `submit`, or at
whichever limit runs out first; the limits are checked between calls.
- The prompt states both limits, and that a case that ends without a `submit` scores 0.
- Each observation starts `Round N/60 · output tokens spent / 500,000`.
- A reply the harness throws away and asks again for (no executable block, a broken stream) does
  not count against the budget.
- A call that fails for infrastructure reasons (network, server error, stalled stream) is retried
  and does not count as a round. (Changed 2026-10-12.)
- The limits have changed over time. Since 2026-10-18 (2.1) they are 60 rounds and 500k; 2.1-beta
  had 40 rounds and 500k. 2.0, before 2026-10-16, had 30 rounds and no token budget.

Each round, the model gets its earlier reasoning back as its provider returned it:
- Anthropic's thinking blocks, with their signatures;
- OpenAI's encrypted reasoning items;
- Gemini's thought signatures;
- OpenRouter's `reasoning_details`.

Before 2026-10-15, only the text went back.

## Reproducing the published lines

`results/core_reference.json` holds BenchCAD's published lines: harness 2.0, 30 rounds, all 100
Core cases. They were run before the 2026-10-15 change above, so their setting differs from
today's 60 rounds and 500k tokens.
- The Claude lines are one rep each.
- `openai/gpt-6-astra` is the mean of 3 reps (T6: 1 rep), with the spread in `noise_note`.

`run_core` prints the published line beside yours. To rerun them in their own setting, check out
`v2.0-core1` in BenchCAD's repository:

```bash
git clone https://github.com/BenchCAD-org/benchcad-2-main && cd benchcad-2-main
git checkout v2.0-core1
tools/run_core.sh --model anthropic/claude-opus-5-5     # ANTHROPIC_API_KEY
tools/run_core.sh --model openai/gpt-6-astra            # OPENAI_API_KEY
```

## Their customized harness

`own_agent/` is BenchCAD's **customized harness**. It runs Core 2.1 as Harbor tasks for an agent
of your choice (Claude Code, Codex, Gemini CLI, ...), with 500k output tokens per case metered at
the model API. Its scores are reported apart from `run_core`'s.
