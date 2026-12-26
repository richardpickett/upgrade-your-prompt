# Plan: one extract job per agent shape

Tier: T1. One pass. Adopter only. Not a hub change. Not a control lifecycle.

Outcome: three jobs extract one session id each. The omp job matches session `01a1e27f-a64f-7093-9db3-25e826b5b779`. If a shape is not determined, that job prints TODO and exits 0. The other jobs still run.

Out: scoring, rubric adoption, decoding Cursor `store.db`, guessing a Copilot `requests` body.

| # | Step | Stop predicate | Binds |
| --- | --- | --- | --- |
| 1 | `tools/extract_omp.py` | Writes `session-logs/<id>.jsonl` from the omp session file. Roles map user→human, assistant text→model, toolCall and toolResult→model with tool fields. Thinking parts are not stored. | 0004, 0007 |
| 2 | `tools/extract_cursor.py` | Writes from `prompt_history.json` and `meta.json` only. Does not open `store.db`. Tool fields stay listed in `missing_fields`. | 0004, 0007 |
| 3 | `tools/extract_copilot.py` | Empty `requests` writes a session line. Non-empty `requests` prints TODO and writes nothing. | 0004, 0007 |
| 4 | `tools/extract_sessions.py` | Runs the three jobs. A TODO or a not-found id does not stop the other jobs. Exit 0 when no job crashes. | 0003, 0004 |

Touch list gates: each script's `--help` exits 0, and a crash in one script is that script's non-zero exit only.
