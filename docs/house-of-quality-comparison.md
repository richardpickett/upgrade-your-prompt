# House of Quality Comparison of Prompting Groupings

Greenfield / starting-from-nothing comparison.
Weights reflect the priority being tested. Two sets are shown.

## Groups
1. Human-front-loaded
2. Agent-internal accumulation
3. Collaborative / inverted ground-of-truth

## Decision trail
An early matrix contained separate high-weight rows for compounding, capturing the why, scaling, and ground-of-truth quality. These were recognized as correlated; counting each at full weight multi-counted the same advantage. They were collapsed into two rows: “Compounds shared knowledge” and “Scales beyond any single person.”

A cost row for group 3 was missing. “Setup and skilled-probe cost” was added (higher for collaborative).

Iris noted that weights appeared to come from the side that wins and that a skeptical reader would call the matrix rigged. Both weight sets are therefore published, together with the disclosure that weights reflect the priority being tested. The ranking flips only under strongly speed-first priorities. Front-loading wins only when speed and existing tests clearly dominate. Under milder speed-first weights collaborative still leads.

## Whats (collapsed)
- Requires complete prior knowledge (cost)
- Setup and skilled-probe cost (cost)
- Compounds shared knowledge
- Scales beyond any single person
- Agent owns the solution shape
- Handles incomplete / thin documentation
- Speed on well-specified tasks
- Reliability when strong exemplars or tests exist
- Risk of unconscious dictation (cost)

## Relationships (9 = strong, 3 = medium, 1 = weak)
| What                              | HFL | Internal | Collab |
|-----------------------------------|-----|----------|--------|
| Requires complete prior knowledge | 9   | 3        | 1      |
| Setup and skilled-probe cost      | 1   | 3        | 9      |
| Compounds shared knowledge        | 1   | 3        | 9      |
| Scales beyond any single person   | 1   | 3        | 9      |
| Agent owns the solution shape     | 1   | 3        | 9      |
| Handles incomplete documentation  | 1   | 3        | 9      |
| Speed on well-specified tasks     | 9   | 3        | 1      |
| Reliability with strong tests     | 9   | 3        | 3      |
| Risk of unconscious dictation     | 9   | 1        | 1      |

## Domain-heavy weights and scores
Weights: –8, –7, 9, 8, 7, 8, 4, 3, –6
Scores:
- Human-front-loaded: –38
- Agent-internal: 66
- Collaborative: 224

## Speed-first weights and scores
Weights: –4, –5, 3, 2, 3, 2, 10, 9, –3
Scores:
- Human-front-loaded: 113
- Agent-internal: 57
- Collaborative: 75

Disclosure: Weights reflect the priority being tested. Domain-heavy prioritizes long-term compounding for evolving systems; speed-first prioritizes raw speed and reliability on known-pattern tasks.
