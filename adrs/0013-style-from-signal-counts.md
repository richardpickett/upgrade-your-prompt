# ADR 0013: Style from discriminating signal counts

Status: Accepted
Date: 2026-12-08

## Context

ADR 0011 names three groupings by ground of truth. `docs/prof-and-signal-set.md` says group membership is read from the discriminating layer (signals 1–8). Thresholds were not in that file.

GCAR closed:

| Item | Resolution |
| --- | --- |
| Mapping | HFL = count(1). AIA = count(8). COLLAB = count(2)+count(3)+count(4)+count(5)+count(6)+count(7). |
| Primary | Argmax of those three scores. |
| Undetermined | All three scores are 0. Confidence 0. |
| Mixed | Runner-up > 0 and margin ≤ 1. Confidence capped at 0.45. Primary stays argmax. |
| Confidence | `(top − second) / total`. When the runner-up is 0: `min(1, 0.5 + 0.1 × top)`. |
| Universal layer | Signals 9–23 do not vote for a group. |

Assumption: count(3) and count(4) sit on COLLAB because PROF treats Fact and Rule as collaborative moves. A front-loaded spec that only fires signal 1 still classifies as HFL.

## Decision

`classify-style` consumes the ADR 0012 count vector and returns `primary`, `confidence`, `mixed`, and `scores`. It does not open the extract. It does not move the fitness rung.

## Consequences

`docs/signal-decision-rules.md` holds the formulas. Replacing this ADR is required before universal signals vote, or before a mixed session returns two primaries.
