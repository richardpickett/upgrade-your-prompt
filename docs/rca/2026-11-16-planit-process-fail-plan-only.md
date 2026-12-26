# RCA — 2026-11-16-planit-process-fail-plan-only

## Verdict

**Result:** PASS

**Evidence:** `node metaprompts/scripts/validate-rca-record.mjs` is not in this fat skill. Equivalent field check: `node -e` over this file, exit 0 (see §9).

**The one thing:** Planit skill process gate must reject FAIL when prove is an authorized skip.

**Next:** Apply §8 on a separate `/planit` or explicit apply. This RCA does not edit the skill.

---

## 1. Error condition

error_condition: Authorized plan-only Planit run emitted **Process result: FAIL** after intake, plan audit, and bind were PASS.

Evidence (observed chat, 2026-11-16, this repo):

- User asked for a comprehensive research plan and not to execute it.
- Last Planit handoff: intake PASS, plan audit PASS, bind PASS.
- Same handoff: **Process result: FAIL** because prove and execution audit did not run.
- No fitness command was run. There is no non-zero suite exit. `./nlc` is not installed.

A prior, separate failure (identity script missing, exit 2) was waived and is not this error condition. The later intake was PASS under that waiver.

## 2. Impact / scope

Repo root: `/home/rpickett/workspace/richardpickett/upgrade-your-prompt`. Whole tree. Severity: moderate.

The research plan was produced. The process rollup said the run failed, so a plan-only authorization cannot finish PASS.

## 3. Timeline

1. Planit skill Done signals require process PASS only when prove and execution audit are PASS (`.agents/skills/planit/SKILL.md`).
2. Intake recorded execution and research as out of scope.
3. Phases through bind passed. Prove was not started.
4. The rollup still required those missing verdicts and emitted FAIL.

## 4. The one thing

one_thing: Planit skill process gate must reject FAIL when prove is an authorized skip.

## 4b. System layer classification

| Layer | Implicated? | Evidence | Recommended control (summary) |
| ----- | ----------- | -------- | ----------------------------- |
| L0 Symptom | Y | Chat line **Process result: FAIL** while the plan the user asked for was delivered | Reject a FAIL rollup when the intake out-of-scope row covers the missing phases. Secondary. |
| L1 Local system | N | No adopter fitness command ran. The FAIL text says phases "did not run", not that a suite exited non-zero. Missing `./nlc` did not produce this verdict. | None. |
| L2 Meta-system | Y | `.agents/skills/planit/SKILL.md` process rollup has no PASS path when prove is out of the authorized scope | Fail closed in that skill: in-scope verdicts must be PASS, and out-of-scope prove must be an explicit skip, or the rollup cannot be PASS. |

## 5. Prevention test

If the Planit skill process gate treated an authorized prove skip as closed, this error condition could not be reached because a plan-only intake would make **Process result: FAIL** impossible.

```
prevention_test:
cmd: node -e "const fs=require('fs'); const t=fs.readFileSync('.agents/skills/planit/SKILL.md','utf8'); if(!/authorized skip/.test(t)) process.exit(1);"
```

## 6. Poke-yoke (mandatory — apex)

| Field | Value |
|-------|-------|
| poke_yoke | The Planit skill process gate is fail-closed. It cannot emit Process result PASS, and it cannot proceed to done, unless every in-scope phase verdict is PASS and every out-of-scope phase is the exact skip `skip: out of authorized scope` tied to the intake out-of-scope row. A FAIL solely because prove did not run while execution is out of scope is rejected. |
| on_trip | `remediate:Edit` `.agents/skills/planit/SKILL.md` Done signals and the Phase 7 process rollup. Add: Process result PASS when in-scope verdicts are PASS and prove plus execution audit are `skip: out of authorized scope`. Process result FAIL when execution is in scope and prove has no PASS verdict. |
| guarantee | After that edit, the same plan-only run cannot enter Process result FAIL for skipped prove without the gate rejecting the rollup. |

## 7. Contributing factors

The handoff followed the current Done signals literally. That slip is not the root. The missing adopter fitness suite would matter only if prove were in scope. It was not.

## 8. Recommended preventive actions

status: recommended

### 8.1 Meta-system (L2)

| Field | Value |
|-------|-------|
| layer | L2 |
| status | recommended |
| Owner | Planit skill maintainer |
| Path / artifact | `.agents/skills/planit/SKILL.md` |
| poke_yoke | Fail-closed process gate: PASS is impossible unless in-scope phases are PASS and out-of-scope prove is `skip: out of authorized scope`. FAIL is impossible when that skip is the only reason prove has no verdict. |
| on_trip | `remediate:Edit` the Done signals and Phase 7 rollup in `.agents/skills/planit/SKILL.md` as in §6. Do not change this adopter's research plan or ADRs in that edit. |
| guarantee | A plan-only authorization cannot be rolled up as Process result FAIL merely because prove did not run. An in-scope build with no prove PASS still cannot be Process result PASS. |
| Verification command | `cmd: node -e "const fs=require('fs'); const t=fs.readFileSync('.agents/skills/planit/SKILL.md','utf8'); if(!/authorized skip/.test(t)) process.exit(1);"` |
| Apply via | separate `/planit` or explicit apply — **not** `/conduct-rca` |

### 8.3 Symptom containment (L0)

| Field | Value |
|-------|-------|
| layer | L0 |
| status | recommended |
| Owner | Planit skill maintainer |
| Path / artifact | `.agents/skills/planit/SKILL.md` verdict section |
| poke_yoke | The skill blocks emitting **Process result: FAIL** in the same handoff whose intake out-of-scope row already excludes execution. That sentence is rejected, not left as the operator-facing result. |
| on_trip | `remediate:Edit` the same SKILL.md verdict section. Add the reject rule next to the process verdict template. |
| guarantee | The FAIL sentence that defined this incident cannot be the handoff result for a plan-only intake. |
| Verification command | `cmd: node -e "const fs=require('fs'); const t=fs.readFileSync('.agents/skills/planit/SKILL.md','utf8'); if(!/Process result: FAIL/.test(t)||!/out of scope/.test(t)) process.exit(1);"` |
| Apply via | separate `/planit` or explicit apply — **not** `/conduct-rca` |
| note | secondary / not sufficient alone |

## 9. Follow-up

Detection-only logging of the FAIL line is not a substitute for §6. The shipped validator `metaprompts/scripts/validate-rca-record.mjs` is absent from this fat skill, so it was not the completeness check.

Local field check (exit 0 required): headings error_condition, one_thing, prevention_test, poke_yoke, on_trip, guarantee; `cmd: node`; status recommended; preventive actions are not applied; §4b L0 L1 L2; L2 row present; fail-closed wording.
