# Signal decision rules

Binds: ADR 0001, ADR 0007, ADR 0011, ADR 0012. Executable form: `tools/signals.py`.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Input shape | yes | The scorer opens only an ADR 0007 JSONL extract. |
| Evidence-gated counts | yes | A count above zero has a quote that occurs in the extract. |
| Uncertain excluded | yes | An uncertain flag does not increment the count vector. |
| Human subject | yes | Model text is context. It is not a second score. |
| Move, not phrasing | yes | Rules key off the move (probe, fact, rule, solution-shape), not politeness or length. |

## Unit

One human turn plus the following model reply, when present. Multiple signals and multiple occurrences per turn are allowed. A turn with no certain hit and no uncertain flag may be discarded for scoring.

## Excerpt

The quote is a contiguous substring of the stored human text, at most 400 characters. `turn_id` is required. `python3 tools/evaluate_prompts.py count --write` fails when a quote is not in the extract.

## Uncertain flags

Mandatory when style distance makes the move unclear. These two collisions are always uncertain:

1. A question that also supplies a solution-shape (leaking probe vs spec). Candidates: signals 1 and 2.
2. A request that both points at the shared record and asks the agent to keep the lesson in its own memory. Candidates: signals 7 and 8.

Uncertain rows do not increment counts. They still carry an excerpt.

## Discriminating signals (1–8)

| Id | Certain when | Uncertain when |
| --- | --- | --- |
| 1 | Human supplies how to implement (function, algorithm, code fence, "do it this way") and the turn is not a question | Question + solution-shape |
| 2 | Human asks a question that does not contain a solution-shape | Question + solution-shape |
| 3 | Human adds a domain fact (`Fact:`, "the fact is", "in this domain") | — |
| 4 | Human states a binding constraint (`must`, `must not`, `constraint:`) | — |
| 5 | Human names a gap and fills it in the same turn | — |
| 6 | Human fills a gap before the agent hits it (`pre-empt`, "you'll need this before") | — |
| 7 | Human points at ADR, knowledge domain, facts.json, or system of record | Shared record + agent memory in one turn |
| 8 | Human asks the agent to reflect or store a lesson in its own memory, or forbids writing an ADR | Shared record + agent memory in one turn |

Group membership is read from this layer. Quality inside a group is read from signals 9–23.

## Universal signals (9–23)

Presence matchers in `tools/signals.py` (`UNIVERSAL_RULES`). They never decide group membership.

## Classifier (ADR 0013)

```
HFL  = count(1)
AIA  = count(8)
COLLAB = count(2)+count(3)+count(4)+count(5)+count(6)+count(7)
```

Primary style is argmax. If all three are 0, primary is `undetermined` and confidence is 0. Confidence is `(top − second) / total`, capped at 0.45 when the top two scores differ by at most 1 and both are positive. When the runner-up is 0, confidence is `min(1, 0.5 + 0.1 × top)`.

## Calibration bar

Primary-style agreement on the labeled mixed-style set must be at least 80% (`AGREEMENT_BAR` in `tools/signals.py`).
