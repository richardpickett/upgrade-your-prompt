# Changelog

## v0.1.0 (proposed; not tagged)

The first release of Upgrade Your Prompt. docs/RELEASE-TODO.md: "This repo has no release yet, so the first tag is the initial version." The tag and the human Released-by sign-off in CONFIRM.md are still to come.

- Session pipeline: scope, extract, analyze, patterns report (ADR 0009). Cursor, Copilot, Codex, oMP and Pi sessions become one JSONL shape (ADR 0007). File bodies are dropped.
- Session list: python3 tools/run_pipeline.py list prints id, time, agent and human prompt count.
- Fitness rung (ADR 0008): tools/score.py scores the analysis evidence per human prompt, per rung (n, k, pass rate, Wilson 95% strength), finds the headline rung, scores each series of one id on its own, and writes the critique with the summary on top. Advice only. No composite.
- Prompt style (ADR 0011 to 0015): the 23-signal count, style grouping, per-style prerequisites, and recommendations, through the uyp command and skill. Style does not move the rung.
- install.sh installs uyp from main.
- CI runs the product tests: python3 -m unittest tools.test_pipeline tools.test_signals tools.test_scoring.
