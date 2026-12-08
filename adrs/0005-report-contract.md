# ADR 0005: Report shape

- Status: Accepted
- Date: 2026-12-08
- Revision: 3
- Deciders: practice maintainer

Previous bytes: `history/0005-report-contract-R2.md`.

## Context

The report shape was accepted on 2026-11-16. The scoring formula that was accepted with it is withdrawn by ADR 0008. Revision 2 still listed the withdrawn 1–100 area scores beside the withdrawal. This revision splits in-force rules from withdrawn rules.

## Decision

In force:

- The critique is a thorough written markdown report with examples.
- The summary, including the headline rung, is at the top.
- The summary filename stem matches the stored session log (`<agent>--<session_id>`).
- Audience is the session author or a later reader.
- The harness list and the stage split are ADR 0009. Extract, analysis, and the patterns report stay separate.
- Natural Language Compiler practice is a reference, not a dependency.
- Task success, safety, and cost are notes. They are not part of the headline.
- Trace, lint, and a two-pass jury are checks. They do not add points.
- The headline score is the fitness rung in ADR 0008.
- A quote used as evidence must occur in the stored session text.

Withdrawn (do not apply):

- Area scores from 1 to 100
- A composite from 1 to 100
- The twelve-section list
- The mean-plus-lowest formula

## Consequences

The headline is the rung in ADR 0008. This ADR no longer defines a composite. The in-force report shape above remains. ADR 0010 governs when a factor counts and how a new factor is added.
