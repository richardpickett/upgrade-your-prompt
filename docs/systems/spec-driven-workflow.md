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