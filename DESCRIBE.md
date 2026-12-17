# UpgradeYourPrompt

Coding-agent sessions are extracted into one JSONL shape, judged for prompting fitness (the ADR 0008 rung), and now also evaluated for prompt style.

## Product path

1. Operator names a scope.
2. Extract writes `session-logs/<agent>--<id>.jsonl` (ADR 0007). File bodies are omitted.
3. Analyze writes evidence, observations, and a critique. Headline is the fitness rung. New fitness factors wait for ADR 0010 confirmation.
4. Style path (this branch): count 23 signals → classify grouping → check repo prerequisites → recommend improvements. Sidecars: `session-signals/`, `session-style/`, `session-prereqs/`, `session-recommendations/`. This path does not move the rung.
5. Patterns report reads analyses (and style sidecars when present). It does not open extracts or harness stores.

## Three groupings (ADR 0011)

1. Human-front-loaded — critical knowledge is supplied up front.
2. Agent-internal accumulation — the agent stores lessons in its own memory.
3. Collaborative / inverted — PROF (Probe / Rule / Outcome / Fact); ground of truth is the shared record plus non-leaking probes.

## Install and `uyp`

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/main/install.sh | bash
uyp path/to/session.jsonl
```

`install.sh` clones or updates branch `main`, installs `uyp` to `/usr/local/bin` or `~/bin`, and copies `.agents/skills/uyp/SKILL.md` to `~/.cursor/skills/uyp` and `~/.agents/skills/uyp`.

## Style evaluation

- Rules: `docs/signal-decision-rules.md`
- Engine: `tools/signals.py` (`ENGINE = 2026-12-08-signals-v1`)
- CLI JSON: `python3 tools/evaluate_prompts.py --root . run --extract <jsonl> --write`
- Human summary (`uyp`): `python3 tools/evaluate_prompts.py --root . summarize --extract <jsonl>`
- Classify from counts only: `python3 tools/evaluate_prompts.py classify --signals session-signals/<agent>--<id>.jsonl`
- Pipeline: `python3 tools/run_pipeline.py evaluate --agent <agent> --id <id>`
- Calibration fixtures: `fixtures/style-sessions/`
- Agreement bar: 80% primary-style match on the labeled mix

## GCAR closures used on this branch

Session format is ADR 0007 JSONL. Excerpts must occur in the extract. Uncertain flags do not increment counts. Classifier uses signals 1–8 only. `knowledge/facts.json` holds confirmed facts for the named knowledge domains. Recommendations never switch into a style whose artifacts are missing. Skills advise only (ADR 0002). The human summary splits Unhelpful (present leaking/uncertain) from Absent (missing recommended signals). Prerequisite checks inspect `prereq_root` (this checkout), not the session's originating project. Concrete rewrites stay with the `uyp` skill.

## ADRs

Operating ADRs 0001, 0002, and 0005–0015 are Accepted and applied. 0003 and 0004 stay Superseded by 0009. The session log filename is `session-logs/<agent>--<session_id>.jsonl`. Fitness scoring is the `analyze-sessions` procedure (judgment and evidence) plus `tools/score.py` (per-prompt rung rates, Wilson strength, series, critique) on top of `tools/rung.py`. Prove fixtures are `tools/test_scoring.py` and `fixtures/scoring/`. `rules/adopted.json` exists with an empty `adoptions` list; Accepted ADRs are the policy SSOT.
