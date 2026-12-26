---
name: classify-style
description: Consume a 23-signal count vector and return primary style plus confidence. Does not open the extract.
disable-model-invocation: true
---

# Classify style

Read `session-signals/<agent>--<id>.jsonl`. Write `session-style/<agent>--<id>.jsonl`.

Binds: ADR 0011, ADR 0013. Rules: `docs/signal-decision-rules.md`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Vector only | yes | The only session input opened is the signal file. The extract is not opened. |
| Discriminating layer | yes | Primary style is computed from signals 1–8 only. |
| Formulas | yes | HFL=count(1), AIA=count(8), COLLAB=count(2..7). Undetermined when all are 0. |
| Confidence | yes | The JSON includes `confidence` in `[0, 1]` and `mixed` as a boolean. |

Fail any blocking row: do not write a style file.

## Procedure

1. Confirm `count-signals` passed for this id.
2. Run `python3 tools/evaluate_prompts.py classify --signals session-signals/<agent>--<id>.jsonl`.
3. Write the printed JSON as one JSONL line under `session-style/`. Do not open the extract.

## Done signals

- `session-style/<agent>--<id>.jsonl` exists with `primary` and `confidence`.
