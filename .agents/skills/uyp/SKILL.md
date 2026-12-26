---
name: uyp
description: Load a stored session JSONL, run the 23-signal evaluation, name unhelpful human turns, and suggest concrete rewrites. Advice only.
disable-model-invocation: false
---

# Upgrade Your Prompt (uyp)

Evaluate one session extract. Identify human turns that fight the intended style. Suggest replacement prompts. Do not change the session log, standing instructions, or the repo.

Binds: ADR 0001, ADR 0002, ADR 0011, ADR 0012, ADR 0013, ADR 0014, ADR 0015, ADR 0016, ADR 0018. Rules: `docs/signal-decision-rules.md`. Workflow names: `docs/systems/`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Session or prompt input | yes | The operator passed JSONL, `--prompt`, stdin (`-`), a `.txt`/`.md` file, or a pasted path. |
| Extract only | yes | The only session input opened is that JSONL. No `~/.cursor` store, `store.db`, or live harness path is opened. |
| Engine ran | yes | `uyp <file>` or `python3 tools/evaluate_prompts.py --root <repo> summarize --extract <file>` exits 0. |
| Unhelpful named | yes | Present leaking or uncertain moves cite a signal id and a quote that occurs in the extract. Missing signals are listed as Absent, not Unhelpful. |
| Rewrites | yes | Each rewrite is a full replacement prompt for that turn. Use PROF moves (Probe / Rule / Outcome / Fact) when the workflow is **PROF workflow**; spec or success-signal moves for the other public names (ADR 0016). |
| Advice only | yes | No session log, ADR, fact, or standing instruction is edited. |

Fail any blocking row: stop. Do not invent turns.

## Procedure

0. If the member repo has no `uyp.json`, run `.agents/skills/uyp-interview/SKILL.md` (`./bin/uyp init`) first.
1. Resolve input: session JSONL, `--prompt`, stdin (`uyp -`), or a `.txt`/`.md` prompt file. With no input, `uyp` prints usage (it does not fall back to fixtures).
2. Run:

   ```bash
   uyp path/to/session.jsonl
   uyp --prompt "your prompt text"
   uyp - < prompts.txt
   ```

   If `uyp` is not on PATH:

   ```bash
   python3 tools/evaluate_prompts.py --root . summarize --extract path/to/session.jsonl
   ```

   The JSON record is `python3 tools/evaluate_prompts.py --root . run --extract path/to/session.jsonl` (`audit` and `gcar` included). Prerequisite checks use this product checkout (`prereq_root`), not the session's originating project.
3. Read Style (public name from the engine), Prerequisites, Unhelpful, Absent, and First recommendation. Unhelpful is a present leaking or uncertain move. Absent is a recommended signal that did not fire. Do not call a missing signal Unhelpful.
4. Coach inside the workflow the member chose in `uyp.json` (ADR 0018). Do not tell them to switch workflows. Other workflows may be mentioned only as neutral information (`docs/systems/`).
   - **Spec-driven workflow** provisional checklist (2026-12-25): (1) outcome and scope boundary, (2) fail-able check or concrete example, (3) real files/interfaces/constraints, (4) durable rules in spec or repo not chat memory.
   - **Private, episodic workflow** provisional checklist (2026-12-25): (1) goal and session success signal, (2) minimal context without over-spec unless exact code is wanted, (3) concrete artifact or quick check at end of turn, (4) stay lightweight.
5. Mark a human turn unhelpful when:
   - It is an uncertain leaking probe (question plus solution-shape).
   - **PROF workflow** and the turn supplies a solution-shape or asks only for private agent memory.
   - **Spec-driven workflow** and the turn asks the agent to keep the lesson in its own memory instead of stating the spec.
6. For each unhelpful turn, and for each Absent improve action that names a turn you can quote, write a replacement prompt:
   - **PROF workflow**: a non-leaking Probe, plus any missing Fact, Rule, or Outcome. Do not include how to implement.
   - **Spec-driven workflow**: keep the spec; add a fail-able check, an example that matches the rule, or a scope limit.
   - **Private, episodic workflow**: keep the goal and success signal; do not paste a solution-shape.
7. Repeat the first recommendation from the engine (`supply-prereq` or `improve`) with its rationale.

Spirit: rewrites preserve the user's intent while changing the move. When coaching **PROF workflow**, never introduce a solution-shape. Cite only excerpts that exist in the extract. Advice only; do not edit the session or the repo.

## Done signals

- Style, unmet prerequisites, Unhelpful, Absent, and the first recommended action are stated.
- Every unhelpful turn has an excerpt from the extract and a concrete rewrite.
- The session file is unchanged.
