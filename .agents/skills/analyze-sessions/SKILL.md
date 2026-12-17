---
name: analyze-sessions
description: Judge one exported session for fitness. Reads the extract only. Does not add factors.
disable-model-invocation: true
---

# Analyze sessions

Judge the person's prompting. Advice only. Do not change the repo, standing instructions, or harness logs.

Binds: ADR 0001, ADR 0002, ADR 0005, ADR 0008, ADR 0009, ADR 0010, ADR 0012, ADR 0013, ADR 0014, ADR 0015. Factors: `docs/fitness-indicators.md`. Style path: `docs/signal-decision-rules.md`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Extract only | yes | The only session input opened is `session-logs/<agent>--<id>.jsonl`. No harness path is opened. |
| Known factors | yes | Every evidence line uses an id from `docs/fitness-indicators.md`. |
| Quote in the extract | yes | `python3 tools/run_pipeline.py accept --agent <agent> --id <id>` exits 0. |
| Definitive only | yes | A factor line exists only when the quote settles that factor. Otherwise the shape is an observation, not a factor. |
| No new factor | yes | An observation file contains no new indicator id. |
| Finished or not | yes | The critique names the outcome, or says the work was not finished because the outcome cannot be named or the finish is not shown. |
| Rung only | yes | The headline is the integer from ADR 0008. No weight and no area score. |
| Style sidecars | no | When `session-signals/` is written, every excerpt occurs in the extract and the style file names a primary grouping. Style counts do not move the rung. |

Fail any blocking row: leave the status at `exported`. Do not mark `analyzed`.

## Procedure

1. Read the extract and the factor index. Read `docs/fitness/<id>.md` for a factor you are about to apply.
2. Identify the outcome. A series that ends in "record the conclusions" has the goal of the recorded conclusions, not an unvetted paste.
3. A prompt, a series, or the whole session may carry a factor when the evidence is definitive. A series is prompts coordinating on one piece of work. One prompt is a series of one.
4. Write `session-evidence/<agent>--<id>.jsonl`. Each line is `indicator_id`, `rung`, `result` (`good` or `bad`), `turn_id`, `quote`. `good` is a practice row. `bad` is a failure row. `turn_id` is the human prompt the case belongs to; a prompt passes a rung only when every case on that rung in it is good.
5. One id that changes jobs is not one series. A new series starts at a new finished condition that does not continue the previous one. When that happens, add `"series"` to every evidence line and write `session-series/<agent>--<id>.jsonl`, one line per series: `series`, `start_turn_id`, `outcome`, `finished` (true or false). With one job, omit both; the session is series 1. Name the outcome there when you can; otherwise the critique says the work is not finished.
6. Write `session-observations/<agent>--<id>.jsonl` for prompt shapes, goal types, and techniques that match no factor. These do not move the rung.
7. Run `python3 tools/run_pipeline.py accept --agent <agent> --id <id>`, then `python3 tools/score.py --agent <agent> --id <id>`. That writes `session-critiques/<agent>--<id>.md`: summary and rung on top, per-rung n, k, rate, and strength, then the quotes and the fitness note for each failure. The audience is the author. Add to it only plain advice; do not add a score.
8. Run `python3 tools/evaluate_prompts.py --root . run --extract session-logs/<agent>--<id>.jsonl --write`. Quote failures on the signal file are a style-path miss; they do not un-mark `analyzed`.
9. Do not reanalyze a row that is already `analyzed` on this engine unless the operator asked.

## Done signals

- Status for that session is `analyzed`.
- The evidence file's quotes occur in the extract.
