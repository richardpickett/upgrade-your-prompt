---
name: uyp
description: Load a stored session JSONL, run the 23-signal evaluation, name unhelpful human turns, and suggest concrete rewrites. Advice only.
disable-model-invocation: false
---

# Upgrade Your Prompt (uyp)

Evaluate one session extract. Identify human turns that fight the intended style. Suggest replacement prompts. Do not change the session log, standing instructions, or the repo.

Binds: ADR 0001, ADR 0002, ADR 0011, ADR 0012, ADR 0013, ADR 0014, ADR 0015. Rules: `docs/signal-decision-rules.md`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Session file | yes | The operator named a JSONL path, or `uyp` found the newest file in `session-logs/` or `fixtures/style-sessions/`. |
| Extract only | yes | The only session input opened is that JSONL. No `~/.cursor` store, `store.db`, or live harness path is opened. |
| Engine ran | yes | `uyp <file>` or `python3 tools/evaluate_prompts.py --root <repo> run --extract <file>` exits 0. |
| Unhelpful named | yes | Each unhelpful human turn cites a signal id and a quote that occurs in the extract. |
| Rewrites | yes | Each rewrite is a full replacement prompt for that turn, in PROF (Probe / Rule / Outcome / Fact) when the style is collaborative. |
| Advice only | yes | No session log, ADR, fact, or standing instruction is edited. |

Fail any blocking row: stop. Do not invent turns.

## Procedure

1. Resolve the session file. Prefer the path the operator gave. Otherwise run `uyp` with no arguments (newest extract or fixture).
2. Run:

   ```bash
   uyp path/to/session.jsonl
   ```

   If `uyp` is not on PATH:

   ```bash
   python3 tools/evaluate_prompts.py --root . run --extract path/to/session.jsonl
   ```

3. Read the printed style, unhelpful moves, and first recommendation. The JSON from `evaluate_prompts.py run` is the auditable record (counts, excerpts, uncertain flags, prereqs, actions).
4. Mark a human turn unhelpful when:
   - It is an uncertain leaking probe (question plus solution-shape; signals 1 and 2).
   - Style is collaborative and the turn supplies a solution-shape (signal 1) or asks only for agent-internal memory (signal 8).
   - Style is human-front-loaded and the turn asks the agent to keep the lesson in its own memory instead of stating the spec (signal 8).
5. For each unhelpful turn, quote the extract, name the signal, and write a replacement prompt:
   - Collaborative: a non-leaking Probe, plus any missing Fact, Rule, or Outcome. Do not include how to implement.
   - Human-front-loaded: keep the spec; add a fail-able check, an example that matches the rule, or a scope limit.
   - Agent-internal: keep the goal and success signal; do not paste a solution-shape.
6. Repeat the first recommendation from the engine (`supply-prereq`, `improve`, or `switch`) with its rationale. Do not switch into a style whose prerequisites are unmet.

## Done signals

- Style, unmet prerequisites, and the first recommended action are stated.
- Every unhelpful turn has an excerpt from the extract and a concrete rewrite.
- The session file is unchanged.
