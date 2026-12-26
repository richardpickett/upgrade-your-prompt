# ADR 0012: Signal-count vector from a stored session

Status: Accepted
Date: 2026-12-08

## Context

`docs/prof-and-signal-set.md` names 23 signals. `docs/self-assessment-and-detector.md` requires evidence-gated counts, excerpts, and an uncertain flag. The session pipeline already stores one JSONL extract per id (ADR 0007) and forbids the scorer from opening harness files.

GCAR for this decision, closed from bound ADRs plus labeled assumptions:

| Item | Resolution |
| --- | --- |
| Session format | ADR 0007 JSONL. Filename `session-logs/<agent>--<id>.jsonl`. Unit is one human turn plus the following model reply. |
| Excerpt | Contiguous substring of stored human text, `turn_id` required, must occur in the extract. Max 400 characters. |
| Uncertain-flag policy | Uncertain rows are mandatory on the collisions in `docs/signal-decision-rules.md`. They do not increment the count vector. |
| Discard | A turn with no certain hit and no uncertain flag may be discarded for scoring. |
| Subject | The human's prompting (ADR 0001). |
| Output | `session-signals/<agent>--<id>.jsonl`. |

Assumption: a deterministic rule file is the calibration instrument. An agent following `.agents/skills/count-signals/SKILL.md` may add occurrences the rules miss; `tools/signals.py` still validates excerpts.

## Decision

The analysis stage may emit a 23-signal count vector from the stored extract. A count above zero requires a supporting excerpt that occurs in that extract. Uncertain flags are recorded beside the vector and do not change it. This instrument is not a fitness factor. It does not move the ADR 0008 rung. New fitness factors still require ADR 0010 confirmation.

## Consequences

`docs/signal-decision-rules.md` and `tools/signals.py` are the executable rules. Replacing this ADR is required before a count may stand without an excerpt, or before uncertain rows increment the vector.
