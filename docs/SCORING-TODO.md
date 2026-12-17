# Scoring todo

Remaining work to automate session fitness under ADR 0008. Not the compiler `./release`.

The live procedure is `.agents/skills/analyze-sessions/SKILL.md` (judgment, evidence). `tools/score.py` scores the evidence and writes the critique, on top of `tools/rung.py`. The prove fixtures are `tools/test_scoring.py` and `fixtures/scoring/`. Still open: the evidence pass and the critiques on the three real sessions below, whose logs are not in this checkout. `.agents/skills/score-sessions/SKILL.md` redirects to analyze-sessions. Filename stem is `<agent>--<id>` (ADR 0007). This list is remaining automation and prove fixtures. It is not a missing ADR.

The list command already prints time, repo, topic, id, and agent. The large Cursor log `2b5fa585-079b-4cc6-9148-586e476bbe05` is extracted. Its critique still says rung 0. That score was withdrawn when questions became P01 practice.

## Rules the scorer must follow

- [x] A series of prompts is one goal. A question that lists, edges, or completes that goal is a P01 pass. An activity with no outcome and no such question is a miss.
- [x] One id that changes jobs is not one series. Define the split (a new finished condition that does not continue the previous one) and score each series on its own.
- [x] F20 is the store miss: a conclusion that never reaches an ADR, a goal, or a knowledge domain, so the next session asks the same domain again. Asking the first time is not F20.
- [x] Pass rate is k/n on prompts that had a case. Strength is the Wilson 95% lower bound. Headline is the highest rung at or above 80% rate and 50% strength, with every lower occupied rung clearing both, in a contiguous block from rung 1.
- [x] `.agents/skills/score-sessions/SKILL.md` redirects to analyze-sessions. analyze-sessions is the ADR 0008 procedure.

## Build

- [ ] Score only `session-logs/<agent>--<id>.jsonl`. Write `session-evidence/<agent>--<id>.jsonl`: one line per observed case, indicator id, rung, good or bad, turn id, quote.
- [x] Write `session-critiques/<agent>--<id>.md` from that file. Rung, per-rung n, k, rate, and strength at the top. Advice only. No area score and no composite.
- [x] A rung that misses either line is shown and is not the headline. Say the sample is too thin only when strength is under 50%, not when the prompts are questions.
- [ ] Replace the six-line evidence file and the rung-0 critique for `2b5fa585-079b-4cc6-9148-586e476bbe05` with the scorer output.

## Prove

- [x] Fixture: a run of questions that completes one outcome. P01 passes. Headline is not 0.
- [x] Fixture: the same questions again in a later session, and the conclusion was never stored. F20 fails. P01 still passes.
- [x] Fixture: 1/1 on a rung. Rate 100%, strength about 21%. No headline.
- [x] Fixture: 16/16 on rung 1. That rung is the headline.
- [x] Fixture: 8/10. Rate 80%, strength under 50%. Not the headline.
- [x] Fixture: a case on rung 8 with rungs 2–7 empty. Headline stops at the contiguous block.
- [x] Fixture: one id with two unrelated jobs. Two series, two rates. They are not averaged.
- [ ] Run the scorer on omp `01a1e27f-a64f-7093-9db3-25e826b5b779`, Cursor `d1c1c8f8-dbdb-4a2a-b602-787250cae80d`, and `2b5fa585-079b-4cc6-9148-586e476bbe05`. Read the three critiques.

## Out of this list

Copilot sessions with a non-empty `requests` array still do not extract. That blocks scoring those ids only. The product version and release sign-off wait until the three critiques above exist.
