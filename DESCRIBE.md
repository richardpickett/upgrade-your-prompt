# UpgradeYourPrompt

Coding-agent sessions are extracted into one JSONL shape, judged for prompting fitness (the ADR 0008 rung), and evaluated for prompt workflow style.

## Product path

1. Operator names a scope.
2. Extract writes `session-logs/<agent>--<id>.jsonl` (ADR 0007). File bodies are omitted.
3. Analyze writes evidence, observations, and a critique. Headline is the fitness rung. New fitness factors wait for ADR 0010 confirmation.
4. Style path: count 23 signals, classify grouping, check repo prerequisites, recommend in-style improvements (ADR 0018). Sidecars: `session-signals/`, `session-style/`, `session-prereqs/`, `session-recommendations/`. This path does not move the rung.
5. Patterns report reads analyses (and style sidecars when present). It does not open extracts or harness stores.

## Three workflows (ADR 0011, public names ADR 0016)

| Public name | Internal code |
| --- | --- |
| Spec-driven workflow | human-front-loaded (HFL) |
| Private, episodic workflow | agent-internal (AIA) |
| PROF workflow | collaborative (COLLAB) |

Member pages: `docs/systems/`. Coaching stays inside the system declared in `uyp.json` (ADR 0018).

## Install and `uyp`

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/main/install.sh | bash
uyp init
uyp --prompt "your prompt"
uyp path/to/session.jsonl
```

`uyp.json` at the member repo root stores `workflow` (`spec-driven` | `private-episodic` | `prof`), ADR 0016 `public_name`, `decided_at`, `rationale`, and optional `answers`. `./bin/uyp init` or `evaluate_prompts.py init` writes it. Plain-text input builds a temporary ADR 0007 JSONL extract. Prereq checks use the product install (`--prereq-root`); coaching workflow reads `uyp.json` from the member repo (`--member-root`, default cwd). Provisional quality checklists (A5, 2026-12-25) for Spec-driven and Private, episodic live in `tools/workflow_checklists.py` and surface in `format_audit()` / `uyp` CLI output.

`install.sh` clones or updates branch `main`, installs `uyp` to `/usr/local/bin` or `~/bin`, and copies `.agents/skills/uyp/SKILL.md` to `~/.cursor/skills/uyp` and `~/.agents/skills/uyp`.

## Style evaluation

- Rules: `docs/signal-decision-rules.md`
- Engine: `tools/signals.py` (`ENGINE = 2026-12-08-signals-v1`, `public_style_name()` for CLI)
- CLI JSON: `python3 tools/evaluate_prompts.py --root . run --extract <jsonl> --write`
- Human summary (`uyp`): `python3 tools/evaluate_prompts.py --root . summarize --extract <jsonl>`
- Classify from counts only: `python3 tools/evaluate_prompts.py classify --signals session-signals/<agent>--<id>.jsonl`
- Pipeline: `python3 tools/run_pipeline.py evaluate --agent <agent> --id <id>`
- Calibration fixtures: `fixtures/style-sessions/`
- Agreement bar: 80% primary-style match on the labeled mix

## GCAR closures used on this branch

Session format is ADR 0007 JSONL. Excerpts must occur in the extract. Uncertain flags do not increment counts. Classifier uses signals 1-8 only. `knowledge/facts.json` holds confirmed facts for the named knowledge domains. Recommendations do not switch styles by directive (ADR 0018). Skills advise only (ADR 0002). The human summary splits Unhelpful (present leaking/uncertain) from Absent (missing recommended signals). Prerequisite checks inspect `prereq_root` (this checkout), not the session's originating project. Concrete rewrites stay with the `uyp` skill.

## ADRs

Operating ADRs 0001, 0002, and 0005-0018 are Accepted and applied. 0003 and 0004 stay Superseded by 0009. ADR 0015 switch rows are superseded for behavior by ADR 0018. The session log filename is `session-logs/<agent>--<session_id>.jsonl`. Fitness scoring is the `analyze-sessions` procedure plus `tools/score.py` on top of `tools/rung.py`. Prove fixtures are `tools/test_scoring.py` and `fixtures/scoring/`. `rules/adopted.json` exists with an empty `adoptions` list; Accepted ADRs are the policy SSOT.

## v0.1.0 release notes (Req1-Req3 in progress)

- `docs/RELEASE-TODO.md` and `docs/SCORING-TODO.md` reflect v0.1.0 scope (no legacy three-session critique gate).
- CHANGELOG `[Unreleased]` tracks ADR 0018, public names, and system pages.