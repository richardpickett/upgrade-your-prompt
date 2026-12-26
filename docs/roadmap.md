# Roadmap

Ideas captured with Richard on 2026-12-16 (about 6:38 to 7:54 PM CT). Each one has a GitHub issue labelled `roadmap`. Overview: [#7](https://github.com/richardpickett/upgrade-your-prompt/issues/7). None of these are built yet. Settled decisions are in ADR 0016 (names) and ADR 0017 (principles).

Direction (Richard): uyp does not impose PROF workflow. It first finds which of the three systems a person uses or wants, then scores and coaches against that system. "No assumption that my way is best."

## Choosing a system
- [#8](https://github.com/richardpickett/upgrade-your-prompt/issues/8) Find the person's default system: ask, infer from their prompts, or a forced-choice quiz in the Myers-Briggs style (contrast strengths; "which weakness can you tolerate the easiest?").
- [#9](https://github.com/richardpickett/upgrade-your-prompt/issues/9) A "this project needs" interview that picks the best system for a project (for example "do you already have all the requirements?").
- [#10](https://github.com/richardpickett/upgrade-your-prompt/issues/10) Save the chosen system in `uyp.json`; later scoring reads it.
- [#11](https://github.com/richardpickett/upgrade-your-prompt/issues/11) A page per system: strengths, costs, when to use it.

## Scoring
- [#12](https://github.com/richardpickett/upgrade-your-prompt/issues/12) Quality rules for Spec-driven workflow.
- [#13](https://github.com/richardpickett/upgrade-your-prompt/issues/13) Quality rules for Private, episodic workflow.
- [#14](https://github.com/richardpickett/upgrade-your-prompt/issues/14) Reliably tell PROF workflow from private, episodic work (where the knowledge lands).
- [#15](https://github.com/richardpickett/upgrade-your-prompt/issues/15) Cross-session evidence: one session proves "stored", later sessions prove "obeyed" ("can I let this go?").
- [#16](https://github.com/richardpickett/upgrade-your-prompt/issues/16) Read the repo alongside the session: a default-closed test for every recorded rule.
- [#17](https://github.com/richardpickett/upgrade-your-prompt/issues/17) Score the person and the agent separately.
- [#18](https://github.com/richardpickett/upgrade-your-prompt/issues/18) Per-prompt PROF checks.

## Wording and launch
- [#19](https://github.com/richardpickett/upgrade-your-prompt/issues/19) PROF glossary: supporting definitions, awaiting Richard's pick.
- [#20](https://github.com/richardpickett/upgrade-your-prompt/issues/20) Use the public names everywhere (decided in ADR 0016).
- [#21](https://github.com/richardpickett/upgrade-your-prompt/issues/21) Rename the fitness ladder in member-facing output so it isn't confused with the course's teaching ladder.
- [#22](https://github.com/richardpickett/upgrade-your-prompt/issues/22) Publish uyp free with the livestream "Three prompt systems, and how and when to use each".
- [#23](https://github.com/richardpickett/upgrade-your-prompt/issues/23) Write the three principles into the repo (done in ADR 0017 and `docs/origin-and-spirit.md`).
