# ADR 0014: Per-style prerequisites in this repo

Status: Accepted
Date: 2026-12-08

## Context

A detected style can still fail in this checkout when the ground of truth that style needs is missing. House of Quality already treats "requires complete prior knowledge" and "compounds shared knowledge" as different costs.

GCAR closed by listing the artifacts that already exist here:

| Style | Required artifacts |
| --- | --- |
| Human-front-loaded | Test oracle (`tools/test_pipeline.py`), fail-able check (P02 in the fitness index), spec notes under `docs/fitness/`, ADR 0007 session contract |
| Agent-internal | Named goals in the interview packet, ADR 0008 success signal, ADR 0010 observations contract, bind-ready interview packet |
| Collaborative | At least one Accepted ADR, `knowledge/facts.json` present and populated, named knowledge domain, PROF definition, fitness index, test oracle, ADR 0007, `rules/adopted.json`, bind-ready interview packet |

Assumption: empty `knowledge/facts.json` is an unmet collaborative prerequisite. The checker reports evidence; it does not write facts.

## Decision

Given a primary style and this repo, `check-style-prereqs` reports each required artifact as met or unmet with evidence (path or count). The checker reads the repo. It does not change it (ADR 0002).

## Consequences

Skills that recommend a style switch must first read this report. Switching into a style whose prerequisites are unmet is not an allowed recommendation; the action is to supply the missing artifact.
