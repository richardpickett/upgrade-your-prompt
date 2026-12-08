# Upgrade Your Prompt

Evaluate a coding-agent session: count 23 prompting signals, classify style, check this checkout’s prerequisites, and recommend the next improvement. Advice only. Style counts do not move the fitness rung.

Needs `git` and `python3`.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/cursor/record-judgment-adrs-4993/install.sh | bash
```

That clones or updates branch `cursor/record-judgment-adrs-4993`, installs `uyp` into `/usr/local/bin` or `~/bin`, and copies the `uyp` skill into `~/.cursor/skills/uyp` and `~/.agents/skills/uyp`. If the wrapper landed in `~/bin`, add that directory to `PATH`.

## Usage

```bash
uyp path/to/session.jsonl
uyp
uyp fixtures/style-sessions/heldout-collab.jsonl
```

With no file, `uyp` evaluates the newest JSONL in `session-logs/` or `fixtures/style-sessions/`.

`uyp` runs `python3 tools/evaluate_prompts.py --root <repo> summarize --extract <file>` and prints:

- Style and confidence
- Prerequisites for that style, checked on this product checkout (`prereq_root`), not the session’s originating project
- Unhelpful: present leaking or uncertain moves already in the extract
- Absent: recommended moves that did not fire (missing signals)
- First recommendation (`supply-prereq`, `improve`, or `switch`)

It does not print a rewritten prompt. Load the `uyp` skill and point an agent at the session file for concrete rewrites. Nothing applies those rewrites.

## Agent workflow (hub)

Not required for `uyp`.

1. `/interview` — goals, requirements, knowledge domains
2. `/planit` — bind, generate, gate, verify (`./nlc verify`)

## Verify

Product style path:

```bash
python3 -m unittest tools.test_pipeline tools.test_signals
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
