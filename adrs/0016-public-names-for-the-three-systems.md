# ADR 0016: Public names for the three systems

Status: Accepted
Date: 2026-12-16
Decided by: Richard Pickett, 2026-12-16, 7:28 to 7:44 PM CT, in chat with Wren.

## Context

ADR 0011 names three groupings by where the ground of truth lives. Those names (human-front-loaded, agent-internal accumulation, collaborative / inverted) were coined in this repo. They are not industry names, and they are too technical for members, a livestream or a free tool. Research on 2026-12-16 found no paper that names the whole front-loaded family. Two 2025 surveys name the agent-learning family "self-evolving agents" (arXiv:2507.21046, arXiv:2508.07407).

## Decision

| ADR 0011 grouping | Code | Public name | What the name carries |
| --- | --- | --- | --- |
| Human-front-loaded | HFL | **Spec-driven workflow** | You write the knowledge down up front. "Spec-driven" is the public term used by GitHub Spec Kit and AWS Kiro. |
| Agent-internal accumulation | AIA | **Private, episodic workflow** | The agent learns on its own. What it learns is private to that agent and mostly short-term. Reflexion stores its lessons in an "episodic memory buffer" (arXiv:2303.11366). |
| Collaborative / inverted | COLLAB | **PROF workflow** | Knowledge grows jointly in a shared record and lasts beyond the session. "Workflow" quietly carries "flow": "it lets us sneak in 'flow' without them realizing it until they dig in" (Richard). |

Richard's distinction between the second and third systems: private, episodic work is short-term and internal evolution; PROF workflow is joint evolution, durable beyond the current session.

## Consequences

- Member-facing pages, README text, reports and the livestream use the public names.
- Code and data keep the HFL, AIA and COLLAB codes.
- No system is presented as the only right answer. Each page shows its strengths and costs (issue #11).
- Spec-driven workflow is described as the spec being written up front, not as a spec that never changes.
