# Upgrade Your Prompt

Evaluate a coding-agent prompt or session: count 23 prompting signals, classify workflow, check this product's prerequisites, and recommend the next improvement **inside the workflow you chose**. Advice only. Style counts do not move the fitness rung.

Member-facing workflow names (ADR 0016): **Spec-driven workflow**, **Private, episodic workflow**, and **PROF workflow**. Steel-man descriptions: [docs/systems/](docs/systems/). Repo map: [index.md](index.md).

**Boundary:** `uyp` reads your prompt or session extract and prints coaching. It does not edit your repo, session log, or standing instructions (ADR 0002).

Needs `git` and `python3`.

## Install

Latest `main`:

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/main/install.sh | bash
```

Pin a release tag (example `v0.1.0`):

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/main/install.sh | UYP_REF=v0.1.0 bash
```

Or from a local clone:

```bash
./install.sh --ref v0.1.0
```

That installs `uyp` into `/usr/local/bin` or `~/bin`, and copies the `uyp` and `uyp-interview` skills into `~/.cursor/skills/` and `~/.agents/skills/`. If the wrapper landed in `~/bin`, add that directory to `PATH`.

## Two-minute quickstart

```bash
cd your-project-repo
uyp init                    # interactive; writes uyp.json
uyp --prompt "your prompt"  # evaluate pasted text against chosen workflow
```

Non-interactive init (CI or scripting):

```bash
python3 tools/evaluate_prompts.py --root . init \
  --contributors solo --spec-up-front yes --persist-lessons repo \
  --quality strict --workflow spec-driven --decided-at 2026-12-25 --yes
```

Other inputs:

```bash
uyp path/to/session.jsonl
echo "paste a prompt" | uyp -
uyp prompts.txt
```

With no input, `uyp` prints usage (no silent fixture fallback).

## What `uyp` prints

- Chosen workflow from `uyp.json` when present, otherwise workflow detected from the extract (public name and confidence)
- Provisional quality checklist and coaching cues for **Spec-driven workflow** and **Private, episodic workflow** when `uyp.json` names that workflow
- Prerequisites for that style, checked on this product checkout (`prereq_root`), not your project's originating checkout
- Unhelpful: present leaking or uncertain moves in the extract
- Absent: recommended moves that did not fire
- First recommendation (`supply-prereq` or `improve`; ADR 0018 does not direct workflow switches)

It does not print a full rewritten prompt. Load the `uyp` skill and point an agent at the session for concrete rewrites.

## Session fitness (the rung)

The full pipeline scores prompting across your own coding-agent sessions (ADR 0008, ADR 0009).

```bash
python3 tools/run_pipeline.py list
python3 tools/run_pipeline.py scope --text "all"
python3 tools/run_pipeline.py export
python3 tools/score.py --agent <agent> --id <id>
python3 tools/run_pipeline.py report
```

The analyze-sessions skill writes the evidence. `tools/score.py` produces rung metrics and `session-critiques/<agent>--<id>.md`.

## Agent workflow (hub)

Not required for `uyp`.

1. `/interview` - goals, requirements, knowledge domains
2. `/planit` - bind, generate, gate, verify (`./nlc verify`)

## Verify

```bash
python3 -m unittest tools.test_pipeline tools.test_signals tools.test_scoring tools.test_uyp_member
```

`./nlc verify` needs a vendored compiler hub (`.nlc/hub`, gitignored). Human `Released-by:` on `CONFIRM.md` when required.

## Start here for agents

1. docs/origin-and-spirit.md
2. adrs/0011-three-groupings-ground-of-truth.md
3. docs/literature-grounding.md
4. docs/house-of-quality-comparison.md
5. docs/signal-decision-rules.md
6. docs/gcar-operating-rhythm.md

Style evaluation is a parallel instrument. It does not move the ADR 0008 fitness rung. Advice only.