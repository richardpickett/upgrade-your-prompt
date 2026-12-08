# Upgrade Your Prompt

Evaluate a coding-agent session: count 23 prompting signals, classify style, check this repo’s prerequisites, and recommend the next improvement.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/richardpickett/upgrade-your-prompt/cursor/record-judgment-adrs-4993/install.sh | bash
```

That clones or updates branch `cursor/record-judgment-adrs-4993`, installs the `uyp` command into `/usr/local/bin` or `~/bin`, and copies the `uyp` skill into `~/.cursor/skills/uyp` and `~/.agents/skills/uyp`.

## Usage

```bash
uyp path/to/session.jsonl
```

With no file, `uyp` evaluates the newest JSONL in `session-logs/` or `fixtures/style-sessions/`.

```bash
uyp
uyp fixtures/style-sessions/heldout-collab.jsonl
```

The command runs `python3 tools/evaluate_prompts.py --root <repo> run --extract <file>`, then prints style, unhelpful moves, and the first recommendation.

Agents can load the `uyp` skill and be pointed at a session file for rewrite suggestions.

## Agent workflow

1. `/interview` — goals, requirements, knowledge domains
2. `/planit` — bind, generate, gate, verify (`./nlc verify`)

## Verify and ship

```bash
./nlc verify-deep
./nlc verify
./nlc ship-check
```

Verify PASS ≠ shipped. Human `Released-by:` on `CONFIRM.md` when required. See `docs/nlc/APP-VERIFY.md` in the hub for custom fitness.
