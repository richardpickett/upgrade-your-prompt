# Private, episodic workflow

Public name for agent-internal accumulation (ADR 0016). The agent keeps lessons in its own memory across turns; growth stays inside that agent and is usually task-local.

## What it is

You set the goal and a success signal. The agent reflects, refines, and stores episodic notes. What it learns is private to that session or agent store, not automatically shared with the rest of the team.

## Strengths

- Low setup: no shared knowledge base required to start.
- Good for solo spikes, prototypes, and tasks where only you need the lesson.
- Lets the agent iterate with self-critique when you can describe what "better" means.

## Costs / trade-offs

- Lessons do not compound for the next person unless someone copies them out manually.
- Memory can drift or contradict earlier turns without an external record.
- Harder to audit or reuse decisions across projects.

## When to use it

- You are exploring alone and will paste the takeaway somewhere else if it matters.
- The task is short-horizon and the agent's internal loop is enough.
- You explicitly want the agent to remember tricks for this task without building team infrastructure.

## How to get better at it

- Ask the agent to store the lesson in its memory and to self-check against your success criteria.
- Keep the goal stable; change success signals when you refine what "done" means.
- When a conclusion should survive the session, copy it to your durable notes; do not assume the next chat will see it.