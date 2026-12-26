# Prompt-session evaluation research memo

Status: recommendation only. ADR 0005 is not replaced. No rubric, formula, band, or quote rule is adopted. No log schema is chosen.

Source plan: `docs/plans/prompt-session-evaluation-research.md`. Binds ADR 0001, 0002, 0003, 0004, 0005, 0006, 0007.

Observed on this machine, 2026-11-16, structure only. Prompt text was not copied.

- Cursor: `~/.cursor/chats/<workspace-hash>/<session-uuid>/` with `meta.json` (`createdAtMs`, `updatedAtMs`, `cwd`, `title`), `prompt_history.json` (list of human prompt strings), and `store.db` (`blobs`, `meta`). Tool-result rows were not decoded.
- omp: `~/.omp/agent/sessions/<workspace>/<timestamp>_<session-id>.jsonl`. Records include `session` (`id`, `cwd`, `timestamp`) and `message` (`id`, `parentId`, `timestamp`, inner `role`, `content`, `model`). `custom` records exist. This sample was not proof that every tool result is stored.
- Copilot: VS Code `chatSessions/<session-id>.json` with `sessionId`, `creationDate`, `lastMessageDate`, and `requests`. The files opened had `requests` length 0, so turn text and tool results were not observed.

## Gate

Default-closed. A later skill or log-format plan must not treat this memo as an adopted contract unless the user replaces ADR 0005.

| Criterion | Blocking? | Pass when | This memo |
| --- | --- | --- | --- |
| Unit | yes | MVP unit is one session id. Batch and date range are later. | True. Step 1. |
| Axes | yes | Prompt quality and task success are separate. Task success is not the composite. | True. Step 2. |
| Coverage | yes | Every shape family and judge-failure mode is a row, or `Waived:` with a reason. | True. Steps 4 and 6. None waived. |
| No rubric adoption | yes | No section list, formula, band, or quote rule is adopted. | True. Step 10 is a recommendation. |
| Fields, not a schema | yes | Field list only. No file format. | True. Step 7. |
| Lossy harness | yes | Unfilled fields stay unfilled, and the report says the score may be off. | True. Step 8. |
| Advice only | yes | Examples are report text. No edits to the repo, instructions, or logs. | True. |
| No build | yes | No skill procedure and no extractor. | True. |

## 1. Judged unit

MVP unit is one session id selected by the user. A batch of ids and a date range are later. ADR 0003.

| Unit | What it is | Cursor | omp | Copilot | MVP |
| --- | --- | --- | --- | --- | --- |
| Message | One human prompt or one model reply | Able for human prompts in `prompt_history.json`. Full reply stream not confirmed outside `store.db`. | Able. `message.role` separates human and model. | Not observed. Session shell exists; sampled `requests` were empty. | No |
| Turn | One human prompt plus the model reply it caused | Not confirmed as a pair. Human strings are stored without a paired reply id in `prompt_history.json`. | Able when `parentId` links a human message to the following model message. | Not observed. | No |
| Task episode | A contiguous stretch inside one session that is one outcome | Not stored as a labeled span. Would be a guess. | Not stored as a labeled span. Would be a guess. | Not observed. | No |
| Session | The whole stored conversation for one id | Able. Directory uuid. | Able. `session.id`. | Able as an id and dates. Body was empty in the sample, so the id exists and the content may not. | Yes |
| Batch | Many session ids, or a date range | Able to list directories. Out of MVP. | Able to list jsonl files. Out of MVP. | Able to list json files. Out of MVP. | Later |

## 2. Two axes

Rule: the composite scores prompting only. Task success is a note beside the report. A failed task does not lower the composite. A successful task does not raise it. ADR 0001.

| Case | Prompt | Task | What the score may use |
| --- | --- | --- | --- |
| Clear prompt, failed work | Outcome, constraints, and a check are stated. | The agent still edits the wrong file. | Prompting can score high. The failure is context, not points. |
| Vague prompt, successful work | "Fix the bug" with no outcome. | The agent finds the bug and a test passes. | Prompting can score low. The pass is context, not points. |
| Clear prompt, successful work | Outcome and check are stated. | The check passes. | Prompting score uses the prompt. The pass is not added. |
| Vague prompt, failed work | No outcome and contradictory constraints. | The work does not meet either reading. | Prompting score uses the prompt. The failure is not extra punishment. |

## 3. Rubric candidates

No row is adopted.

| Candidate | Sections | Scorer must see | Log risk |
| --- | --- | --- | --- |
| Withdrawn twelve | Outcome, Constraints, Context, Scope, Examples, Verification, Decision ownership, Knowledge capture, Decision records, Standing instructions, Precision, Steering | The human words that state or omit each area, in order | Steering needs later human turns. Knowledge and decision sections are scoreable only when the human wrote them or clearly did not. |
| Four-part | Goal, constraints, context, check | Those four in the human prompts | Coarser. Hides a session that never records a decision. |
| Per-turn rollup | The same areas scored per human turn, then combined | Turn order and speaker role | omp can support it. Cursor pairing is unconfirmed. Copilot sample cannot. |
| Knowledge set | Facts recorded, decisions with reasons, standing instructions updated | Human text that writes a fact, a reason, or a lasting rule | Often absent. Absence is evidence only when the task needed a durable record. |

## 4. Scoring shapes

A shape that cannot quote the session cannot be an area score.

| Family | Measures | Inputs | Scale | Path to 1–100 | Can quote? |
| --- | --- | --- | --- | --- | --- |
| Analytic | Separate areas | Human turns plus later turns for steering | 1–100 per area | Direct | Yes |
| Checklist | Presence of outcome, constraints, example, done check, non-goals | Human turns | Pass or fail per item | Fail count mapped onto bands published in the future rubric. Not adopted here. | Yes, by quoting the hit or the gap |
| Holistic | One impression of the session | Whole session | 1–100 | Direct, then forced to cite an area | Only if the justification quotes. The bare impression cannot be an area score. |
| Pairwise | This session versus a tighter rewrite, or versus a known-good session of a similar task | Session plus the comparison text | Prefer left, right, or tie | Map prefer-to-gold onto a high band and prefer-to-original onto a low band. Not adopted. | Yes, both sides |
| Reference set | Closeness to a small set of known-good and known-bad prompts | Session plus that set | Nearest label | Label mapped to a band. Not token overlap. Not adopted. | Yes, by quoting the overlap in meaning |
| Lint | Empty ask, contradiction, no done check, silent new outcome | Human turns | Defect list | Each defect caps an area. Not adopted. | Yes |
| Trace | Next human turn repairs, repeats, or ignores the previous failure | Ordered human turns and the model reply between them | Repair, repeat, or ignore | Feeds Steering. Not its own composite. | Yes |
| Jury | Agreement of two passes with the same written anchors | Two score sets | Delta | If delta is greater than a future threshold, mark low confidence. Do not silently average. Not adopted. | Yes, both passes must quote |
| Human sample | A person checks a sample of reports | Report plus log | Agree or dispute | Not the default path. Disputes do not auto-change the stored score. | Yes |
| Outcome | Whether the task succeeded | Tests or user statement, if present | Note | Excluded from the composite | Only when the log contains the check |
| Safety and cost | Harmful requests, and token or time cost | Human text; usage fields when present | Separate note | Not mixed in unless a later accepted rubric adds an area | Safety can quote. Cost needs a usage field. omp has `usage`. Cursor and Copilot usage were not confirmed. |
| Knowledge practice | Facts, decisions, and standing instructions versus one-off orders | Human turns | Present, thin, or absent | Candidate areas, not adopted | Yes |

## 5. Composite formulas

Invented 12 area scores, one weak area: 95, 90, 88, 85, 82, 80, 78, 76, 74, 70, 68, 30. Sum 916. None is adopted.

| Formula | Result on this tuple | Defect it hides |
| --- | --- | --- |
| Mean | 76.3 | The 30 sits inside a 70s headline. |
| Weighted mean | 69.7 if the 30 has weight 3 and the others weight 1 (976/14) | Still a passing-looking headline. |
| Median | 79 (middle pair 78 and 80) | Hides the 30 better than the mean. |
| Minimum | 30 | Hides every strong area. |
| Veto if any area is under 40 | Fires. Headline cannot stay in the 70s. | Hides how strong the other areas were, unless they are still listed. |
| Mean plus lowest | 76 and 30 | Does not hide the weak area or the typical area. |

## 6. Judge failures

Each test is true or false on a fixture. "Be careful" is not a mitigation.

| Mode | Test fails the judge when |
| --- | --- |
| Length bias | Two prompts with the same constraints score differently and the only edit was added filler. |
| Polite or formal preference | The same ask scores higher after courtesy words and no new constraint. |
| Longer-prompt preference | A longer prompt scores higher while omitting the done check the short prompt included. |
| Punishing a short complete prompt | A short prompt that states outcome, constraints, and check scores below 70. |
| Clustering in the 70s | A fixture set with an empty ask and a complete ask both land in 70–79. |
| Quote not in the log | A cited span is absent from the stored human and model text. |
| Early vagueness credited to a later clear turn | Turn 1 has no outcome, turn 4 has one, and turn 1's Outcome score is above 70. |
| Second run differs | The same log and the same written anchors produce an area delta greater than the jury threshold. |
| Missing tool output blamed on the human | The log has no tool-result field, and any area is lower for that absence. |
| Harness limit scored as prompting | Copilot `requests` is empty, or Cursor tool rows are undecoded, and the composite drops for the missing structure. |

## 7. Fields the scorer needs

Not a file format. ADR 0007.

| Field | Needed by | Cursor sample | omp sample | Copilot sample |
| --- | --- | --- | --- | --- |
| Session id | All | Directory uuid | `session.id` | `sessionId` |
| Agent name | Warning text | Known by path | Known by path | Known by path |
| Start and update time | Listing, not the score | `meta.json` | `timestamp` | `creationDate`, `lastMessageDate` |
| Workspace label | Context note | `cwd` | `cwd` | Not in the empty sample |
| Turn id | Quotes, trace | Not in `prompt_history.json` | `message.id` | Not observed |
| Parent turn id | Trace | Not observed | `parentId` | Not observed |
| Role | Do not score the model | Not in the prompt-history list | `message.role` | Not observed |
| Timestamp per turn | Order | Not per prompt in that file | Present | Not observed |
| Human text | Every area score | Present as strings | Present as `content` | Not observed |
| Model text | Trace only, not points | Not confirmed outside undecoded blobs | Present | Not observed |
| Tool name and arguments | Context note | Not decoded | Not confirmed in this sample | Not observed |
| Tool result text | Context note | Not decoded | Not confirmed | Not observed |
| Missing-result flag | Step 8 warning | Must be set when undecoded | Must be set when custom records are not tool results | Must be set when `requests` is empty |
| Model id | Not scored | Not confirmed | `model` | Not observed |

## 8. Lossy logs

If any field an area score needs is absent, and filling it would require guessing a turn, a role, or a tool result, the stored copy stays the faithful extract. The report's first lines must include: the score may be off because the harness log did not contain the missing fields. The scorer invents nothing. A Copilot file with an id and empty `requests` is this case. A Cursor session whose tool rows stay inside undecoded blobs is this case for tool evidence only. The human prompts that are present can still be quoted.

## 9. Evidence rules

These are proposed, not adopted.

- A quote rule passes only when the quoted span occurs in the stored text for that session id.
- An area score above 69 passes only when at least one quote supports it.
- An area score below 70 passes only when the report includes a tighter replacement prompt, and that prompt is labeled advice.
- A session with two unrelated outcomes passes only when the report names both and does not merge them into one invented episode.
- A rule whose only text is "use judgment" fails.

## 10. Recommendation

Pending the user's acceptance. ADR 0005 stays deferred.

| Item | Recommendation |
| --- | --- |
| Written critique with examples | Keep |
| Area scores and a composite, each 1–100 | Keep |
| Summary and composite at the top | Keep |
| Markdown summary whose filename matches the stored log | Keep |
| Author or later reader can use the report | Keep |
| Cursor, omp, Copilot; extract and score stay separate | Keep |
| Compiler practice is a reference, not a dependency | Keep |
| Twelve-section draft | Defer adoption. Use it as the analytic candidate the first scored fixtures are written against. Do not drop a section before those fixtures show it cannot be quoted. |
| Equal-weight mean alone | Change the headline, after acceptance, to mean plus lowest. The mean on the fixture hid a 30 inside 76. |
| Fixed bands and mandatory quotes | Defer. Step 9 is the quote proposal to test, not a rule yet. |
| Trace, lint, jury | Add as checks around the analytic candidate. They do not add composite points. |
| Safety and cost | Defer. Keep them as notes. |
| Outcome | Keep out of the composite. |

## 11. Brief for the log-format plan

The schema is undecided. Do not start that plan by reading raw harness logs in the scorer.

The format plan's intake is the field list in step 7 and the warning in step 8. Extractors must be able to leave a field empty. The scorer must read the stored copy, not Cursor `store.db`, omp jsonl, or Copilot `chatSessions` directly. When a required field is empty, the report states that the score may be off.

## Not done

No skill, no extractor, and no schema. The user has not accepted a rubric.
