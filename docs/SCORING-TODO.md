# Scoring todo

Automation for the ADR 0008 fitness rung. Not the compiler `./release`. Not the v0.1.0 uyp style gate.

The live judgment procedure is `.agents/skills/analyze-sessions/SKILL.md`. `tools/score.py` scores evidence and writes critiques on top of `tools/rung.py`. Prove fixtures: `tools/test_scoring.py`, `fixtures/scoring/`.

v0.1.0 **does not** require critiques on legacy real sessions `01a1e27f`, `d1c1c8f8`, or `2b5fa585`. Those ids may still be scored when logs exist; they are out of the release gate.

## Rules the scorer must follow

- [x] A series of prompts is one goal. Listing, edge, or completion questions for that goal are P01 passes.
- [x] One id with two unrelated jobs is two series, scored separately.
- [x] F20 is the store miss when a conclusion never reaches durable storage.
- [x] Pass rate k/n, Wilson 95% strength, headline rung per ADR 0008.
- [x] `.agents/skills/score-sessions/SKILL.md` redirects to analyze-sessions.

## Build

- [ ] Score only `session-logs/<agent>--<id>.jsonl`; write `session-evidence/<agent>--<id>.jsonl` (one line per observed case).
- [x] Write `session-critiques/<agent>--<id>.md` from evidence (advice only, no composite).
- [ ] Optional: replace stale six-line evidence for extracted session `2b5fa585` when an operator reruns the scorer.

## Prove (fixtures)

- [x] Question series completing one outcome (P01 passes, headline not 0).
- [x] Repeated questions with unstored conclusion (F20 fails).
- [x] Thin sample: 1/1 on a rung, no headline.
- [x] 16/16 on rung 1 headline.
- [x] 8/10 rate 80%, strength under 50%, not headline.
- [x] Gap in occupied rungs stops headline at contiguous block.
- [x] Two jobs in one id: two series, not averaged.

## Out of v0.1.0 scope

- Mandatory scorer run on omp `01a1e27f`, Cursor `d1c1c8f8`, and `2b5fa585` before tag (removed from release gate).
- Copilot sessions with non-empty `requests` still block only those ids.