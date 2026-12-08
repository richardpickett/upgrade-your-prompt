---
name: count-signals
description: Read one stored session JSONL and emit the 23-signal count vector, excerpts, and uncertain flags. Does not classify style.
disable-model-invocation: true
---

# Count signals

Read the extract only. Write `session-signals/<agent>--<id>.jsonl`. Do not open a harness store. Do not add a fitness factor.

Binds: ADR 0001, ADR 0007, ADR 0012. Rules: `docs/signal-decision-rules.md`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Extract only | yes | The only session input opened is `session-logs/<agent>--<id>.jsonl`. |
| Vector complete | yes | The summary line has counts for signals 1 through 23. |
| Excerpt required | yes | Every occurrence quote occurs in the extract. `python3 tools/evaluate_prompts.py count --extract <file> --write` exits 0. |
| Uncertain excluded | yes | Uncertain rows have `record=uncertain` and do not increment counts. |
| Advice only | yes | This skill does not edit standing instructions, ADRs, or harness logs. |

Fail any blocking row: do not treat the vector as input to classify-style.

## Procedure

1. Run `python3 tools/evaluate_prompts.py --root . count --extract session-logs/<agent>--<id>.jsonl --write`.
2. If a move is visible in the extract and the command missed it, add an `occurrence` line whose quote is in the extract, then re-run the write path's check by counting quotes against the extract.
3. If a question supplies a solution-shape, or a turn asks for both a shared record and agent memory, write `uncertain` rows instead of incrementing those counts.
4. Do not score model text. Do not invent turns.

## Done signals

- `session-signals/<agent>--<id>.jsonl` exists.
- It contains one `signal-summary` line and every excerpt occurs in the extract.
