# Repository index

Upgrade Your Prompt: a member-facing CLI and skills that evaluate human prompts against a chosen workflow (ADR 0016). Advice only; it does not edit your session or repo.

## Top level

| Path | Purpose |
| --- | --- |
| `README.md` | Install and 2-minute member quickstart |
| `bin/uyp` | CLI wrapper |
| `install.sh` | Clone or update this repo, install `uyp`, copy skills |
| `tools/` | Signal engine, `evaluate_prompts.py`, `uyp_cli.py`, tests |
| `docs/` | Systems pages, fitness docs, release notes |
| `adrs/` | Accepted architecture decisions |
| `fixtures/` | Labeled session extracts for tests |
| `.agents/skills/` | Agent skills (`uyp`, `uyp-interview`, pipeline skills) |

## Member workflow docs

| Path | Purpose |
| --- | --- |
| `docs/systems/spec-driven-workflow.md` | **Spec-driven workflow** steel-man and provisional checklist |
| `docs/systems/private-episodic-workflow.md` | **Private, episodic workflow** steel-man and provisional checklist |
| `docs/systems/prof-workflow.md` | **PROF workflow** steel-man |
| `docs/systems/README.md` | Public name to doc map |

## Config on the member repo

| File | Purpose |
| --- | --- |
| `uyp.json` | Chosen `workflow`, `public_name`, `decided_at`, `rationale` (written by `uyp init`) |

## Product boundary

- Style evaluation is parallel to the ADR 0008 fitness rung; it does not move the rung.
- Prerequisite checks inspect this product checkout (`prereq_root`), not necessarily the member project.
- Concrete rewrites come from loading the `uyp` skill; the CLI prints gaps and recommendations only.

## Hub-oriented paths (optional)

| Path | Purpose |
| --- | --- |
| `tools/run_pipeline.py` | Session inventory, scope, export for fitness scoring |
| `tools/score.py` | Rung evidence after analyze-sessions |
| `.nlc/` | PLANIT / verify metadata when a compiler hub is vendored |

See `DESCRIBE.md` for engine versions and ADR status.