---
name: uyp-interview
description: Run the five-question "This project needs" interview, recommend a workflow, and write uyp.json. Use before coaching a new repo.
disable-model-invocation: false
---

# This project needs (uyp interview)

Pick the member's workflow for this repo and save it in `uyp.json`. ADR 0016 public names only: **Spec-driven workflow**, **Private, episodic workflow**, **PROF workflow**.

## Gate

| Criterion | Pass when |
| --- | --- |
| Five questions | Contributors, spec-up-front, persist-lessons, quality, and workflow confirm |
| Steel-man link | Recommendation cites the matching `docs/systems/*.md` page |
| File written | `uyp.json` at repo root with `schema_version`, `workflow`, `public_name`, `decided_at`, `rationale` |
| ADR 0018 | Interview does not pressure the member to pick PROF workflow |

## Procedure

1. From the member repo root, run:

   ```bash
   ./bin/uyp init
   ```

   Or non-interactive (CI or agents):

   ```bash
   python3 tools/evaluate_prompts.py --root <member-repo> init \
     --contributors solo|multi \
     --spec-up-front yes|no \
     --persist-lessons repo|session \
     --quality strict|explore \
     --workflow spec-driven|private-episodic|prof \
     --yes
   ```

   When calling from the product install, pass the member repo as the subcommand `--root`:

   ```bash
   python3 tools/evaluate_prompts.py --root <product-checkout> init --root <member-repo> ...
   ```

2. Ask the five plain-English questions (the CLI prints them in interactive mode):

   1. Multiple contributors vs solo/private?
   2. Specs and acceptance checks up front vs learning as you go?
   3. Preserve reusable lessons in the repo vs session-only help?
   4. Strict quality gates vs quick exploration?
   5. Which workflow fits best? Recommend from 1-4, link `docs/systems/spec-driven-workflow.md`, `private-episodic-workflow.md`, or `prof-workflow.md`, and let the member confirm or override.

3. Verify `uyp.json` `workflow` is `spec-driven`, `private-episodic`, or `prof`.

4. Point the member at `uyp` for pasted prompts or session JSONL. Coaching stays inside the chosen workflow (ADR 0018).

## Indexed from

Parent skill: `.agents/skills/uyp/SKILL.md` (step 0: run init when `uyp.json` is missing).