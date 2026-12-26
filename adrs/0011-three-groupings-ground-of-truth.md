# ADR 0011: Three groupings by ground of truth

Status: Accepted
Date: 2026-12-08

## Context

Prompting approaches differ by where the ground of truth lives and who must already possess critical knowledge.

## Decision

Classify approaches into three groups:

1. **Human-front-loaded**  
   The human supplies critical knowledge, examples, specs, constraints, or evaluation criteria up front. Incomplete human knowledge is implemented as incomplete results.  
   Examples: few-shot/exemplars, pure specification + verification, constrained generation, most standard CoT/ReAct/ToT when key facts are pre-supplied, automatic optimizers that still require a human-defined task and metric.

2. **Agent-internal accumulation**  
   The agent generates and stores its own knowledge (reflections, skills, episodic memory). Growth stays inside the agent and is usually task-local. The human defines the goal and success signal.  
   Examples: Reflexion, Self-Refine, lifelong agents such as Voyager.

3. **Collaborative / inverted ground-of-truth**  
   The primary source of truth is what the agent can already see plus whatever is added to a shared system-of-record when gaps are revealed. The human supplies only non-leaking Facts, Rules, Outcomes, or Probes. Knowledge compounds in a shared place.  
   Examples: PROF (Probe/Rule/Outcome/Fact), Demand-Driven Context, stronger Socratic methods that grow a persistent shared record.

## Consequences

- Group membership is determined by the location of the ground of truth, not by surface technique.
- Most published methods fall into group 1.
- Group 3 inverts the usual requirement that the human already know the system.
- Later ADRs and fitness indicators may reference these groupings.
