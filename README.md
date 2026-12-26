# Upgrade Your Prompt

Evaluate a coding-agent session: count 23 prompting signals, classify workflow, check this checkout's prerequisites, and recommend the next improvement inside that workflow. Advice only. Style counts do not move the fitness rung.

Member-facing workflow names (ADR 0016): **Spec-driven workflow**, **Private, episodic workflow**, and **PROF workflow**. Steel-man descriptions: [docs/systems/](docs/systems/).

Needs `git` and `python3`.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/main/install.sh | bash
```

That clones or updates branch `main`, installs `uyp` into `/usr/local/bin` or `~/bin`, and copies the `uyp` skill into `~/.cursor/skills/uyp` and `~/.agents/skills/uyp`. If the wrapper landed in `~/bin`, add that directory to `PATH`.

## Usage

Pick a workflow once per repo:

```bash
uyp init
```

That writes `uyp.json` at the repo root (`workflow`: `spec-driven`, `private-episodic`, or `prof`, plus `public_name`, `decided_at`, and `rationale`). Non-interactive init:

```bash
python3 tools/evaluate_prompts.py --root . init \
  --contributors solo --spec-up-front yes --persist-lessons repo \
  --quality strict --workflow spec-driven --yes
```

Evaluate prompts:

```bash
uyp path/to/session.jsonl
uyp --prompt "your prompt text"
echo "paste a prompt" | uyp -
uyp prompts.md
```

With no input, `uyp` prints usage (no silent fixture fallback).

`uyp` runs the 23-signal path and prints:

- Chosen workflow from `uyp.json` when present, otherwise coaching workflow detected from the extract (public name and confidence)
- Prerequisites for that style, checked on this product checkout (`prereq_root`), not the session’s originating project
- Unhelpful: present leaking or uncertain moves already in the extract
- Absent: recommended moves that did not fire (missing signals)
- First recommendation (`supply-prereq` or `improve`; ADR 0018 does not direct style switches)

It does not print a rewritten prompt. Load the `uyp` skill and point an agent at the session file for concrete rewrites. Nothing applies those rewrites.

## Session fitness (the rung)

The full pipeline scores a person's prompting across their own coding-agent sessions (ADR 0008, ADR 0009).

```bash
python3 tools/run_pipeline.py list                          # id, time, agent, human prompt count
python3 tools/run_pipeline.py scope --text "all"
python3 tools/run_pipeline.py export
python3 tools/score.py --agent <agent> --id <id>            # after the analyze-sessions skill writes the evidence
python3 tools/run_pipeline.py report
```

The analyze-sessions skill writes the evidence. `tools/score.py` turns it into per-rung n, k, rate, and strength, the headline rung, and `session-critiques/<agent>--<id>.md`.

## Agent workflow (hub)

Not required for `uyp`.

1. `/interview` - goals, requirements, knowledge domains
2. `/planit` - bind, generate, gate, verify (`./nlc verify`)

## Verify

Product style path:

```bash
python3 -m unittest tools.test_pipeline tools.test_signals tools.test_scoring tools.test_uyp_member
```

`./nlc verify` and `./nlc verify-deep` need a vendored compiler hub (`.nlc/hub`, gitignored). They are not the `uyp` gate. Verify PASS ≠ shipped. Human `Released-by:` on `CONFIRM.md` when required.

## Start here for agents

Read these in order before extending the style path:
1. docs/origin-and-spirit.md
2. adrs/0011-three-groupings-ground-of-truth.md
3. docs/literature-grounding.md
4. docs/house-of-quality-comparison.md
5. docs/signal-decision-rules.md
6. docs/gcar-operating-rhythm.md

Style evaluation is a parallel instrument. It does not move the ADR 0008 fitness rung. Advice only.
