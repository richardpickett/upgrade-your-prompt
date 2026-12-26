# ADR 0018: Coach inside the member's chosen system

Status: Accepted
Date: 2026-12-26
Decided by: Richard Pickett, 2025-12-25 (v0.1.0 scope approval).

## Context

ADR 0015 authorized `switch` actions when structural signals favored a different grouping than the detected style, including moves from Spec-driven or Private, episodic work toward PROF workflow when collaborative prerequisites were met. ADR 0016 requires that no system be presented as the only right answer.

v0.1.0 members declare which workflow they use in `uyp.json`. Coaching must improve prompting inside that choice, not steer everyone toward PROF.

## Decision

1. `uyp` coaches inside the system the member chose in `uyp.json`. Detection still labels the extract for audit, but recommendations do not direct a style change.
2. The recommender emits `supply-prereq` and `improve` only. It does not emit `switch` actions (ADR 0015 rows that recommended switching to collaborative or from collaborative to human-front-loaded are superseded for executable behavior).
3. Other systems may appear in neutral copy (for example the steel-man pages in `docs/systems/`). They must not be framed as "you should switch."

## Consequences

- `tools/signals.py` `recommend()` no longer pushes Spec-driven or Private, episodic users toward PROF workflow.
- Member-facing CLI summaries use ADR 0016 public names (`public_style_name()`).
- Replacing this ADR is required before reintroducing directive style-switch recommendations.