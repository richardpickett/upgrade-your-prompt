# Spec-driven workflow

Public name for human-front-loaded prompting (ADR 0016). You write the critical knowledge up front: specs, examples, constraints, and how success is checked.

## What it is

The ground of truth lives in what you supply before the agent acts. Incomplete human knowledge becomes incomplete results. The agent executes against your specification rather than discovering the domain from scratch.

## Strengths

- Fast when you already know the shape of the answer and can state it clearly.
- Works well with existing tests, schemas, and repositories that encode the rules.
- Fits familiar "spec kit" style product flows where the document is the contract.

## Costs / trade-offs

- You carry the burden of completeness. Gaps in the spec show up as gaps in the output.
- Updating the spec is your job when facts change; the agent does not automatically repair missing context.
- Heavy upfront writing can feel slow for exploratory work where the goal is still fuzzy.

## When to use it

- The outcome is definable, you can name done, and you can attach checks or examples.
- Speed matters and you already have or can write a tight spec plus verification.
- The work is mostly implementation inside known constraints, not open-ended discovery.

## How to get better at it

- State binding rules and negative examples, not only happy paths.
- Pin output format or schema so results are comparable run to run.
- When a gap appears, add a fact or rule to the spec instead of leaking a full solution in a later chat turn.

## Provisional quality checklist (approved 2026-12-25)

Use this before you send a prompt when this repo chose **Spec-driven workflow** in `uyp.json`:

1. State the exact outcome and scope boundary (what is in and what is out).
2. Include at least one fail-able acceptance check or concrete input/output example.
3. Name the real files, interfaces, or constraints the AI must respect.
4. Put durable rules in the spec or repo, not in "remember this for next time" chat memory.

`uyp` and `evaluate_prompts.py` cite these items in coaching output when your workflow is spec-driven.