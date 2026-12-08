---
name: check-style-prereqs
description: Given a style and this checkout, report met and unmet prerequisites with evidence. Advice only.
disable-model-invocation: true
---

# Check style prerequisites

Read the repo. Do not change it.

Binds: ADR 0002, ADR 0011, ADR 0014.

## Gate (default-closed)

| Criterion | Blocking? | Pass when |
| --- | --- | --- |
| Style named | yes | `--style` is `human-front-loaded`, `agent-internal`, or `collaborative`. |
| Evidence | yes | Every check has `met` boolean and an `evidence` string that names a path or count. |
| No writes | yes | The command does not create ADRs, facts, or standing instructions. |

Fail any blocking row: do not hand the report to recommend-prompt-improvements.

## Procedure

1. Run `python3 tools/evaluate_prompts.py prereqs --style <style>`.
2. Unmet collaborative facts (`knowledge-facts-populated`) stay unmet until a human stores facts. Do not invent them.

## Done signals

- The JSON lists every check for that style as met or unmet.
