# Changelog

## [Unreleased]

## v0.1.0 (2026-12-26)

The first release of Upgrade Your Prompt.

**Scope (approved 2026-12-25):**

- "This project needs" interview, `uyp.json`, three system pages, coaching inside the chosen workflow for all three systems
- Pasted / plain-text prompt input path
- Public names everywhere in member-facing output; zero em-dashes in CLI summaries
- Clean member README and root `index.md`
- End-to-end proof on one sample repo per system before sign-off

**Already in tree:**

- Session pipeline: scope, extract, analyze, patterns report (ADR 0009). Cursor, Copilot, Codex, oMP and Pi sessions become one JSONL shape (ADR 0007). File bodies are dropped.
- Session list: `python3 tools/run_pipeline.py list` prints id, time, agent and human prompt count.
- Fitness rung (ADR 0008): `tools/score.py` scores analysis evidence per human prompt, Wilson strength, headline rung, series split, critique. Advice only. No composite.
- Prompt style (ADR 0011 to 0018): 23-signal count, grouping, prerequisites, in-style recommendations, `uyp` command and skill. ADR 0018 coaches inside the member's chosen system with no directive switch to PROF. ADR 0016 public names in `uyp`, `format_audit()`, and patterns report. Style does not move the rung.
- Steel-man system pages under `docs/systems/`.
- `install.sh` installs `uyp` with tag-pinned checkout (`UYP_REF` / `--ref`; defaults to branch `main` when unset).
- Release gates in `docs/RELEASE-TODO.md` and `docs/SCORING-TODO.md` aligned to v0.1.0 (legacy three-session critique gate removed).
- CI: `python3 -m unittest tools.test_pipeline tools.test_signals tools.test_scoring tools.test_uyp_member`.