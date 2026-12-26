# Prompt-session evaluation research plan

Status: plan only. Do not run the research from this file until a later Planit run authorizes it.

Binds: ADR 0001, ADR 0002, ADR 0003, ADR 0004, ADR 0005, ADR 0006, ADR 0007. Interview packet: `.nlc/interview-packet.json`.

## Gate

Default-closed. The later research run must not start, and this file is not done, until every blocking row is true.

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Unit | yes | The MVP unit is one session id. Batch and date range are marked later. |
| Axes | yes | Prompt quality and task success are separate. Task success is not the composite. |
| Coverage | yes | Every shape family and every judge-failure mode in this file is a required research row, or the research memo marks it `Waived:` with a reason. |
| No rubric adoption | yes | This file does not adopt a section list, formula, band, or quote rule. ADR 0005 stays the deferral. |
| Fields, not a schema | yes | The field list is input to a later log-format plan. This file does not choose a file format. |
| Lossy harness | yes | A harness log that cannot fill those fields without guessing keeps a faithful copy, and the report must say the score may be off. |
| Advice only | yes | Examples stay in the report. Nothing applies them to the repo, instructions, or logs. |
| No build | yes | This file contains no skill procedure and no extractor. |

## What the research is for

Recommend how a coding-agent prompt session should be judged. The recommendation is for the user to accept or reject. It does not change ADR 0005 by itself.

The score, when one exists, is the human's prompting. Model replies, tool calls, and tool output are evidence of what the human did next. They are not a second score. A fact the log never stored is a logging limit and must not lower a section.

## Inputs the research may challenge, but may not drop silently

- The critique is a thorough written report with examples.
- Each evaluated area has a score from 1 to 100, plus a composite from 1 to 100.
- The summary, including the composite, is at the top.
- The summary is markdown, and its filename matches the stored session log.
- Audience is the session author or a later reader.
- Agents in the first version are Cursor, omp, and Copilot.
- Extract and score are separate. Score reads only extracted logs for the ids it is given.
- Natural Language Compiler practice is a reference, not a dependency.

A recommended change to any of these is adopted only when ADR 0005, or the ADR that states that input, is replaced.

## Candidate, not a decision

Outcome, Constraints, Context, Scope, Examples, Verification, Decision ownership, Knowledge capture, Decision records, Standing instructions, Precision, Steering. An equal-weight mean, fixed bands, and mandatory quotes were the withdrawn draft. The research treats that list as one candidate row.

## Steps

The later research run executes these steps in order. This Planit cycle does not.

| # | Step | Produces | Stop predicate | Binds |
| --- | --- | --- | --- | --- |
| 1 | Name the judged unit | Table of message, turn, task episode, session, and batch | MVP row is one selected session id. Batch and date range are later. Each of Cursor, omp, and Copilot is marked able or not able to supply that unit. | 0003, 0004 |
| 2 | Split the two axes | A rule and four cases | Prompt quality and task success are separate. One case is a clear prompt whose work still failed. One is a vague prompt whose work still succeeded. | 0001 |
| 3 | Collect rubric candidates | A comparison table | The withdrawn twelve-section list is one row. Other rows include a 4-part split (goal, constraints, context, check), a per-turn rollup, and a knowledge/decision/standing-instruction set. Each row says what a scorer must see in the log. No row is adopted. | 0005, 0006 |
| 4 | Collect scoring shapes | One row per family below | Every shape has the measure, the inputs, the scale, how it could become 1–100, and whether it can quote the log. A shape that cannot cite the session cannot be an area score. | 0005 |
| 5 | Collect composite formulas | Mean, weighted mean, median, minimum, veto-if-any-area-under-40, and mean-plus-lowest | Each formula is applied to the same invented score tuple, including one weak area. The note says which defect the formula hides. None is adopted. | 0005 |
| 6 | List judge failures | The modes below, each with a true/false test | A mode whose only mitigation is "be careful" fails the step. Tests include a quote that is not in the log, a second run of the same log, and a penalty for missing tool output. | 0001, 0006 |
| 7 | List fields scoring needs | A field list, not a file format | Each field says which scoring method needs it and whether Cursor, omp, and Copilot logs usually contain it. | 0007 |
| 8 | Lossy logs | A warning rule | If a harness cannot fill the step-7 fields without guessing, the stored copy stays faithful and the report must say the score may be off. Inventing turns, tool results, or roles fails the step. | 0001, 0007 |
| 9 | Evidence rules | True/false rules for quotes, weak areas, rewrites, and mixed tasks in one session | "Use judgment" is not a rule. A high score still needs evidence. A weak area's example is advice, not an edit. | 0002, 0005 |
| 10 | Recommend the rubric | One table: keep, drop, add, or defer | Every interview input is keep or an explicit change. The twelve-section draft is keep, drop, or changed. No skill text. | 0005 |
| 11 | Hand off the log format | A brief for a second planning pass | The brief contains the step-7 field list, the step-8 warning, and the statement that the schema is still undecided. It does not contain a schema. | 0004, 0007 |

## Shape families step 4 must cover

Missing a row fails step 4.

| Family | What to record |
| --- | --- |
| Analytic | Several section lists, including the withdrawn draft and at least one coarser and one finer list |
| Checklist | Pass/fail presence of an outcome, constraints, an example, a done check, and non-goals |
| Holistic | One 1–100 impression that must then be justified by area |
| Pairwise | The session against a tighter prompt for the same ask, and against a known-good session of a similar task |
| Reference set | A small set of known-good and known-bad prompts. Not token-overlap |
| Lint | Empty ask, contradictory instructions, no done check, a new outcome slipped in with no mention |
| Trace | Whether the next human prompt repaired the last failure, repeated itself, or ignored a correction |
| Jury | Two passes with the same written anchors. A disagreement larger than a set delta is low confidence, not a silent average |
| Human sample | A spot-check protocol. Not the default |
| Outcome | Recorded beside the critique. Excluded from the composite |
| Safety and cost | Separate notes. Not mixed into the prompting score unless step 10 proposes a new area |
| Knowledge practice | Whether the human had facts, decisions, and standing instructions recorded, or only one-off orders |

## Judge failures step 6 must cover

Length bias. Preference for polite or formal wording. Preference for longer prompts. Punishing a short complete prompt. Scores clustering in the 70s. A quote that is not in the log. Giving an early vague turn credit for a later clear turn. Blaming the human for tool output the log never stored. A different score for the same log on a second run. Treating a harness limit as a prompting defect.

## Later log-format plan

That pass is not this plan and not the research run. Its intake is the step-11 brief. It fails if it starts before step 7 and step 8 exist, or if it lets the scorer read raw harness logs directly. ADR 0007 remains the decision that the schema is undecided and that a lossy copy must carry the warning.

## Done for the research run

The research memo exists, every blocking gate row above is true on that memo, and no skill or extractor was written. The user has not yet been asked to accept a rubric.
