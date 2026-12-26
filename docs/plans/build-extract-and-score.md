# Plan: extract skill and fail-closed score skill

Status: plan. Do not treat this file as the skills.

Tier: T2. Two artifacts, staged. Adopter repo. Not a hub charter class. `./nlc` is the local compiler shim. No control lifecycle: these skills do not pin a verifier.

planit_skill_path: `.agents/skills/planit/SKILL.md`
planit_skill_sha256: `4c395de82ca8f1a88d9f337b3675bc97d197243e12934116a9dd6e5e5a7e5b8c`

## Outcome

A person can list recent Cursor, omp, and Copilot sessions and extract named ids into `session-logs/<id>.jsonl`. A second skill reads only those files and writes `session-critiques/<id>.md`. It does not emit area scores or a composite, because ADR 0005 has not adopted a section list.

## Out of scope

- Adopting the twelve-section candidate, bands, or quote rules.
- Decoding Cursor `store.db` blobs.
- Date ranges and batch selectors.
- Editing the repo, standing instructions, or harness logs.
- Installing or changing the Natural Language Compiler.

## Applicability

| Norm | In? | Why |
| --- | --- | --- |
| ADR 0001 | yes | Score skill must not score harness gaps or task success. |
| ADR 0002 | yes | Critique advises only. No edits. |
| ADR 0003 | yes | List without ids. Extract only named ids. One bad id does not drop the others. |
| ADR 0004 | yes | Two skills. Scorer does not discover sessions. |
| ADR 0005 | yes | No section scores until a section list is adopted. |
| ADR 0006 | yes | Skills state the rules. Compiler practice is not imported. |
| ADR 0007 | yes | JSONL shape and directories already accepted. |
| CHARTER.md hub class A–F | no | This repo does not change the compiler hub. |
| CONTROL-LIFECYCLE | no | No pin, sidecar, or verifier is being designed. |
| operation-verdict-standard §2 | yes | Each skill has a default-closed gate. |

## Touch list

| Path | Gate shape |
| --- | --- |
| `.agents/skills/extract-sessions/SKILL.md` | Gate table: list writes nothing; extract writes only `session-logs/<id>.jsonl`; missing harness fields stay empty. |
| `.agents/skills/score-sessions/SKILL.md` | Gate table: no ids stops; missing log errors that id only; output has no area score and no composite; warning sentence when `missing_fields` is non-empty. |

## Steps

| # | Step | Leaf | Stop predicate | Binds |
| --- | --- | --- | --- | --- |
| 1 | Write extract skill | inline | File exists. Gate has blocking rows for list-vs-extract, unknown id, and empty fields. Procedure names the three harness roots and the JSONL line types. It does not include a scoring rubric. | 0003, 0004, 0007 |
| 2 | Write score skill | inline | File exists. Gate refuses scores. Procedure reads only `session-logs/<id>.jsonl` and writes only `session-critiques/<id>.md`. | 0001, 0002, 0004, 0005, 0007 |

Step 2 does not start until step 1's file is on disk.

## Product statements

1. `extract-sessions` with no id prints the 20 newest sessions across Cursor, omp, and Copilot and writes no log file.
2. `extract-sessions` with ids writes one JSONL per found id and reports each missing id without dropping the others.
3. `score-sessions` with no id writes nothing and asks for ids.
4. `score-sessions` with ids writes a critique that quotes no score, includes the lossy warning when required, and does not open harness files.

## Rollback

Delete the two skill files. Fixtures and ADRs stay.
