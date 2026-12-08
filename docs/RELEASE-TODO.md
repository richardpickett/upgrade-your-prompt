# Release todo

This is the product release for session fitness. It is not `./release` for the compiler hub.

## Build

- [ ] Evidence pass writes `session-evidence/<agent>--<session-id>.jsonl`. One line per observed case: indicator id, rung, good or bad, turn id, quote.
- [ ] A human prompt passes a rung only when every case on that rung in that prompt is good.
- [ ] Per rung, report n, k, pass rate k/n, and Wilson 95% lower bound (strength).
- [ ] Headline rung is the highest rung with pass rate at least 80% and strength at least 50%, and every lower occupied rung clearing both. Occupied rungs must be a contiguous block from rung 1.
- [ ] A rung that misses either line is shown and is not the headline. The critique asks for a longer session.
- [ ] Critique `session-critiques/<agent>--<session-id>.md` reads the evidence file. Summary and rung on top. Advice only.
- [ ] Session list prints id, time, agent, and human prompt count. The count is not a score.
- [x] Score skill matches ADR 0008 (`analyze-sessions`). It does not emit area scores or a composite.

## Prove

- [ ] Fixture: one prompt, 100% rate, strength about 21%. No headline rung.
- [ ] Fixture: 16/16 on rung 1 and the rungs below. Headline is that rung.
- [ ] Fixture: 8/10 on a rung. Rate 80%, strength under 50%. Not the headline.
- [ ] Fixture: a case on rung 8 with rungs 2–7 empty. No headline above the contiguous block.
- [ ] Run omp `01a1e27f-a64f-7093-9db3-25e826b5b779` and Cursor `d1c1c8f8-dbdb-4a2a-b602-787250cae80d`. Read both critiques.
- [ ] Copilot with a non-empty `requests` array stays TODO for that id only. It does not fail the other agents.

## Ship

- [ ] Product version and a short changelog. This repo has no release yet, so the first tag is the initial version.
- [ ] Do not run hub `./release`. `./nlc verify` is still red on vendored compiler examples and is not this product's gate.
- [ ] Human writes the release sign-off. The agent does not write `Released-by`.
