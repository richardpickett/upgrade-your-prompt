# ADR 0015: Recommendations from style plus prerequisites

Status: Accepted
Date: 2026-12-08

## Context

Article materials already state: a large gap on structural signals means collaborative style has leverage; a small gap with speed constrained means stay. The House of Quality ranking flips only under speed-first weights.

GCAR closed:

| Combination | Action kind |
| --- | --- |
| Unmet prerequisite for the detected style | `supply-prereq` first |
| Confidence below 0.5 | `improve`: collect more discriminating moves |
| Missing universal or structural signals inside the style | `improve` with the signal id |
| HFL with solution-shape and no collaborative structural signals, collaborative prereqs ready | `switch` to collaborative |
| Same, collaborative prereqs not ready | `supply-prereq` for the shared record; do not switch |
| Collaborative with solution-shape and no probe | `improve` (stop leaking). Optional `switch` to HFL only if HFL prereqs are met |
| Agent-internal with no prior-record reuse | `switch` to collaborative if ready, else `supply-prereq` |

Assumption: default weights are domain-heavy, not speed-first. Speed-first switch to HFL is emitted only as a conditional action when tests already exist.

## Decision

The recommender reads the count vector, the style report, and the prerequisite report. It emits a priority-ordered list of actions with `kind` `supply-prereq`, `improve`, or `switch`, plus rationale. It does not apply the advice (ADR 0002).

## Consequences

`tools/signals.py` `recommend()` is the executable form. Replacing this ADR is required before a switch into an unready style, or before recommendations move the fitness rung.
