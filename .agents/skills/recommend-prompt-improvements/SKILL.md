---
name: recommend-prompt-improvements
description: Emit prioritized prompting actions from style, counts, and unmet prerequisites. Advice only.
disable-model-invocation: true
---

# Recommend prompt improvements

Read the style report, the count vector, and the prerequisite report. Write `session-recommendations/<agent>--<id>.jsonl`.

Binds: ADR 0002, ADR 0015.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Inputs present | yes | Signal, style, and prerequisite reports exist for the id, or `evaluate_prompts.py run` produced them in one pass. |
| Priority | yes | Unmet prerequisites for the detected style are listed before within-style improvements and before a switch. |
| No unready switch | yes | No `switch` action targets a style whose required artifacts are unmet. That case is `supply-prereq`. |
| Advice only | yes | No ADR, fact, standing instruction, or harness log is edited. |

Fail any blocking row: do not write the recommendations file.

## Procedure

1. Run `python3 tools/evaluate_prompts.py --root . run --extract session-logs/<agent>--<id>.jsonl --write`.
2. Keep the printed rationale next to each action. Do not apply the action.

## Done signals

- `session-recommendations/<agent>--<id>.jsonl` exists.
- Each action has `priority`, `kind` (`supply-prereq`, `improve`, or `switch`), `action`, and `rationale`.
