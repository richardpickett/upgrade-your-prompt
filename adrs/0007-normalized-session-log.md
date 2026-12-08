# ADR 0007: Normalized session log is JSONL

- Status: Accepted
- Date: 2026-12-08
- Revision: 1
- Deciders: practice maintainer

Previous bytes: `history/0007-normalized-session-log-proposed.md`.

## Context

Scoring is more consistent when every stored session has the same shape. Cursor, Copilot, Codex, oMP, and Pi do not all provide a session in a form that can be scored directly. The user chose JSONL over one JSON object per session. The applied filename stem is `<agent>--<session_id>` (ADR 0009 harnesses; ADR 0012).

## Decision

The stored session log is one UTF-8 `.jsonl` file per session at `session-logs/<agent>--<session_id>.jsonl`. The critique is `session-critiques/<agent>--<session_id>.md`. Agents are `cursor`, `copilot`, `codex`, `omp`, and `pi` (ADR 0009).

Line 1 is a session record (`record` = `session`) and includes `missing_fields`. Each following line is one turn (`record` = `turn`). No turn lines means the harness stored no turns. Field rules are in `docs/plans/normalized-session-log.md`.

Extractors write that file. The scorer and the style path read only that file. They do not open Cursor `store.db`, omp session jsonl, Copilot `chatSessions`, or other harness stores.

When a harness cannot fill a field without guessing, the field stays empty (`null`, `""`, or no turn line) and the name is listed in `missing_fields`. The report states that the score may be off. The scorer must not invent the missing structure.

## Consequences

A JSON object file per session is not the contract. A turns-only JSONL with no session line is not the contract. A stem without the agent prefix is not the contract. Replacing this ADR is required before a different container.
