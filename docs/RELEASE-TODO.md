# Release todo

Product release **v0.1.0** for Upgrade Your Prompt. This is not hub `./release`.

Legacy NLC hub sign-off ceremony dropped per Richard Pickett's decision on 2026-12-26.

## v0.1.0 ships

- "This project needs" interview (#9)
- `uyp.json` member config (#10)
- Three steel-man system pages (#11) in `docs/systems/`
- Prompt analysis and coaching against the **chosen** system for all three workflows (#7, #12, #13)
- Pasted / plain-text prompt input (not only stored session JSONL)
- ADR 0016 public names in all member-facing CLI and docs
- Clean member README and root `index.md`
- End-to-end proof on one sample repo per system before release

## Build (style + uyp path)

- [x] 23-signal count, classify, prerequisites, recommendations (`tools/signals.py`, `uyp`, `evaluate_prompts.py`)
- [x] ADR 0018: coach inside chosen system; no directive switch to PROF
- [x] Public names in `format_audit()` and patterns report
- [x] `uyp.json` read path wires chosen system into coaching (#10)
- [x] Plain-text / pasted prompt evaluate entry (#7)
- [x] Interview skill gate for "This project needs" (#9)
- [x] Steel-man pages: `docs/systems/*.md`
- [x] Provisional quality checklists wired for Spec-driven and Private, episodic (`tools/workflow_checklists.py`, CLI, skills, system pages)
- [x] Member README, root `index.md`, tag-pinned `install.sh` (`UYP_REF` / `--ref`)

## Prove

- [x] Unit tests: `python3 -m unittest tools.test_pipeline tools.test_signals tools.test_scoring tools.test_uyp_member`
- [x] CLI: public names, zero em-dashes, no PROF switch on Spec-driven fixtures
- [x] Automated E2E: three sample-repo flows in `tools/test_uyp_member.py` (`WorkflowE2eProveTest`)
- [x] One sample repo exercised end-to-end per workflow

## Ship

- [ ] Tag `v0.1.0` after merge (annotated tag; not part of this PR)
- [x] Changelog section for v0.1.0 matches shipped scope
- [x] Do not use hub `./release` as this product's gate
- [x] Legacy gate dropped: three specific real-session critiques (`01a1e27f`, `d1c1c8f8`, `2b5fa585`) are not required for v0.1.0

## Still parallel (not blocking v0.1.0 tag)

- Fitness rung automation and evidence pass on arbitrary session logs (see `docs/SCORING-TODO.md`)
- `./nlc verify` on vendored compiler examples (compiler hub, not uyp gate)