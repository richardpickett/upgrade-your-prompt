# UpgradeYourPrompt

Greenfield **compiled system** under Natural Language Compiler (NLC).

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
