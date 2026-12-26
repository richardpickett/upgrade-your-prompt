# PROF workflow

Public name for collaborative / inverted ground-of-truth prompting (ADR 0016). Knowledge grows in a shared system of record. You add non-leaking Facts, Rules, Outcomes, and Probes; the agent works from what is already visible plus what you add when gaps show up.

## What it is

The primary source of truth is the shared record (ADRs, goals, knowledge domains) plus disciplined human moves: questions that do not smuggle the answer, constraints, outcomes, and new facts. Sessions compound because the record persists beyond chat.

## Strengths

- Team-visible decisions; the next session can reuse prior record without re-explaining.
- Fits domain-heavy work where nobody holds the full model in their head at once.
- Probes reveal gaps without front-loading the implementation shape.

## Costs / trade-offs

- Requires maintaining artifacts: facts, rules, tests, and accepted decisions in the repo or knowledge store.
- Skilled probes take practice; leaking solution-shape into a "question" undermines the model.
- Higher ceremony than spec-only or private-memory flows until the record is populated.

## When to use it

- Multiple people or future-you must rely on the same ground of truth.
- The problem is larger than one spec pass and benefits from staged discovery in the record.
- You already have or will invest in ADRs, goals, and a populated knowledge domain.

## How to get better at it

- Use non-leaking probes: ask what is missing without prescribing how to build it.
- When a gap appears, add a Fact or Rule to the shared store, not only to the chat.
- Reuse and cite prior record entries so the agent engages with durable context, not one-off paste.