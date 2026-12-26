#!/usr/bin/env python3
"""Evaluate a stored session: count signals, classify style, check prereqs, recommend.

`--root` belongs on the parent parser (before the subcommand) and is also
accepted after count, prereqs, run, and calibrate.

Usage:
  python3 tools/evaluate_prompts.py [--root <repo>] count --extract <jsonl> [--write]
  python3 tools/evaluate_prompts.py classify --signals <jsonl>
  python3 tools/evaluate_prompts.py classify --extract <jsonl>
  python3 tools/evaluate_prompts.py [--root <repo>] prereqs --style collaborative
  python3 tools/evaluate_prompts.py [--root <repo>] run --extract <jsonl> [--write]
  python3 tools/evaluate_prompts.py [--root <repo>] summarize --extract <jsonl>
  python3 tools/evaluate_prompts.py [--root <repo>] calibrate --labels <json>
  python3 tools/evaluate_prompts.py [--root <repo>] init
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from signals import (  # noqa: E402
    STYLES,
    agreement,
    check_prerequisites,
    check_signal_file,
    classify_style,
    count_signals,
    evaluate,
    format_audit,
    load_signal_counts,
    prerequisite_checks,
    public_style_name,
    signal_lines,
    write_evaluation,
)
from uyp_config import (  # noqa: E402
    INTERVIEW_QUESTIONS,
    SYSTEM_DOC_PATHS,
    load_uyp_config,
    parse_workflow_choice,
    recommend_workflow,
    style_from_workflow_key as workflow_style,
    system_page_path,
    write_uyp_config,
)


def resolve_member_root(args: argparse.Namespace) -> Path:
    """Member repo root: `uyp.json` and chosen workflow."""
    raw = getattr(args, "member_root", None) or args.root
    return Path(raw)


def resolve_prereq_root(args: argparse.Namespace) -> Path:
    """Checkout used for prerequisite checks."""
    raw = getattr(args, "prereq_root", None) or args.root
    return Path(raw)


def coaching_bundle(member_root: Path) -> tuple[str | None, dict[str, str]]:
    """Load coaching style from `uyp.json` when present."""
    try:
        loaded = load_uyp_config(member_root)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2) from exc
    if loaded is None:
        return None, {}
    return loaded["coaching_style"], {
        "source": "uyp.json",
        "workflow_key": loaded["workflow"],
    }


def run_evaluation(extract: Path, prereq_root: Path, member_root: Path) -> dict:
    """Evaluate one extract with optional chosen workflow from `uyp.json`."""
    coaching_style, meta = coaching_bundle(member_root)
    return evaluate(
        extract,
        prereq_root,
        coaching_style=coaching_style,
        coaching_meta=meta,
    )


def cmd_count(extract: Path, write: bool, root: Path) -> int:
    """Print the 23-signal count report. Optionally write session-signals JSONL."""
    report = count_signals(extract)
    lines = signal_lines(report)
    print("\n".join(lines))
    if write:
        stem = extract.stem
        dest_dir = root / "session-signals"
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{stem}.jsonl"
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        problems = check_signal_file(extract, dest)
        if problems:
            for item in problems:
                print(item, file=sys.stderr)
            return 1
    return 0


def cmd_classify(extract: Path | None, signals: Path | None) -> int:
    """Print the style classification from a signal file, or count then classify.

    `--signals` is the ADR 0013 path: the extract is not opened.
    `--extract` is a convenience that counts first.
    """
    if signals is not None:
        counts = load_signal_counts(signals)
        if counts is None:
            print("missing signal-summary", file=sys.stderr)
            return 1
        print(json.dumps(classify_style(counts), ensure_ascii=False, indent=2))
        return 0
    if extract is None:
        print("classify requires --signals or --extract", file=sys.stderr)
        return 2
    counted = count_signals(extract)
    style = classify_style(counted["summary"]["counts"])
    print(json.dumps(style, ensure_ascii=False, indent=2))
    return 0


def cmd_prereqs(style: str, repo: Path) -> int:
    """Print met/unmet prerequisites for one style against repo."""
    if style not in STYLES:
        print(f"unknown style {style}", file=sys.stderr)
        return 2
    print(json.dumps(check_prerequisites(style, repo), ensure_ascii=False, indent=2))
    return 0


def cmd_run(extract: Path, write: bool, prereq_root: Path, member_root: Path) -> int:
    """Run the full evaluate path and print the auditable report."""
    report = run_evaluation(extract, prereq_root, member_root)
    printable = {
        "engine": report["engine"],
        "extract": report["extract"],
        "prereq_root": report["prereq_root"],
        "counts": report["counts"],
        "occurrences": report["occurrences"],
        "uncertain": report["uncertain"],
        "style": report["style"],
        "coaching_style": report.get("coaching_style"),
        "prerequisites": report["prerequisites"],
        "recommendations": report["recommendations"],
        "audit": report["audit"],
        "gcar": report["gcar"],
    }
    print(json.dumps(printable, ensure_ascii=False, indent=2))
    if write:
        write_evaluation(report, member_root, extract.stem)
        dest = member_root / "session-signals" / f"{extract.stem}.jsonl"
        problems = check_signal_file(extract, dest)
        if problems:
            for item in problems:
                print(item, file=sys.stderr)
            return 1
    return 0


def cmd_summarize(extract: Path, prereq_root: Path, member_root: Path) -> int:
    """Print the human audit summary used by `uyp`."""
    print(format_audit(run_evaluation(extract, prereq_root, member_root)))
    return 0


def _ask_choice(prompt: str, choices: dict[str, str]) -> str:
    """Prompt until the user picks a valid choice code."""
    options = ", ".join(f"{code} ({label})" for code, label in choices.items())
    while True:
        raw = input(f"{prompt}\n  choices: {options}\n> ").strip().lower()
        if raw in choices:
            return raw
        print(f"  pick one of: {', '.join(choices.keys())}", file=sys.stderr)


def cmd_init(args: argparse.Namespace, engine_root: Path) -> int:
    """Run the five-question workflow interview and write `uyp.json`."""
    member_root = resolve_member_root(args)
    product_root = engine_root
    answers: dict[str, str] = {}
    if args.contributors:
        answers["contributors"] = args.contributors
    if args.spec_up_front:
        answers["spec_up_front"] = args.spec_up_front
    if args.persist_lessons:
        answers["persist_lessons"] = args.persist_lessons
    if args.quality:
        answers["quality"] = args.quality

    interactive = not answers
    if interactive:
        print("This project needs (5 questions)\n")
        answers["contributors"] = _ask_choice(
            INTERVIEW_QUESTIONS[0],
            {"solo": "solo/private", "multi": "multiple people or agents over time"},
        )
        answers["spec_up_front"] = _ask_choice(
            INTERVIEW_QUESTIONS[1],
            {"yes": "specs and checks up front", "no": "learn and iterate as you go"},
        )
        answers["persist_lessons"] = _ask_choice(
            INTERVIEW_QUESTIONS[2],
            {"repo": "preserve lessons in the repo", "session": "help within sessions only"},
        )
        answers["quality"] = _ask_choice(
            INTERVIEW_QUESTIONS[3],
            {"strict": "production/shared, strict gates", "explore": "quick exploration"},
        )
    else:
        required = ("contributors", "spec_up_front", "persist_lessons", "quality")
        missing = [key for key in required if key not in answers]
        if missing:
            print(f"init: missing flags for non-interactive mode: {', '.join(missing)}", file=sys.stderr)
            return 2

    suggested, rationale = recommend_workflow(answers)
    suggested_style = workflow_style(suggested)
    suggested_public = public_style_name(suggested_style or "")
    doc_rel = SYSTEM_DOC_PATHS.get(suggested, "")
    doc_path = system_page_path(product_root, suggested)
    print(f"\nRecommendation: {suggested_public}")
    print(f"Steel-man page: {doc_rel}")
    if doc_path.is_file():
        print(f"  (read: {doc_path})")

    workflow_key = suggested
    if args.workflow:
        workflow_key = parse_workflow_choice(args.workflow)
    elif not interactive:
        workflow_key = suggested
    elif interactive and not args.yes:
        print(f"\n{INTERVIEW_QUESTIONS[4]}")
        print(f"Suggested: {suggested_public} ({workflow_key})")
        override = input("Press Enter to accept, or type spec-driven | private-episodic | prof: ").strip()
        if override:
            workflow_key = parse_workflow_choice(override)
            rationale = f"Member chose {public_style_name(workflow_style(workflow_key) or '')} over suggestion {suggested_public}."

    if args.decided_at:
        decided = args.decided_at
    else:
        decided = date.today().isoformat()

    final_rationale = args.rationale or rationale
    dest = write_uyp_config(
        member_root,
        {
            "workflow": workflow_key,
            "decided_at": decided,
            "rationale": final_rationale,
            "answers": answers,
        },
    )
    style = workflow_style(workflow_key)
    print(f"\nWrote {dest}")
    print(f"workflow: {workflow_key} ({public_style_name(style or '')})")
    return 0


def cmd_calibrate(labels: Path, repo: Path) -> int:
    """Measure primary-style agreement on a labeled fixture list."""
    payload = json.loads(labels.read_text(encoding="utf-8"))
    rows = payload.get("sessions") if isinstance(payload, dict) else payload
    labeled = []
    for item in rows:
        labeled.append({"path": str(repo / item["path"]), "style": item["style"]})
    result = agreement(labeled, repo)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


def main() -> int:
    """Parse argv and run one subcommand."""
    parser = argparse.ArgumentParser(description="Prompt-style evaluation")
    parser.add_argument(
        "--root",
        default=str(ROOT),
        help="Member repo root for uyp.json; default product checkout",
    )
    parser.add_argument(
        "--member-root",
        default=None,
        help="Override member repo root for uyp.json (default: --root)",
    )
    parser.add_argument(
        "--prereq-root",
        default=None,
        help="Repo root for prerequisite checks (default: --root)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    count = sub.add_parser("count")
    count.add_argument("--extract", required=True)
    count.add_argument("--write", action="store_true")
    classify = sub.add_parser("classify")
    classify_src = classify.add_mutually_exclusive_group(required=True)
    classify_src.add_argument("--signals", help="session-signals JSONL (does not open the extract)")
    classify_src.add_argument("--extract", help="convenience: count the extract, then classify")
    prereqs = sub.add_parser("prereqs")
    prereqs.add_argument("--style", required=True)
    run = sub.add_parser("run")
    run.add_argument("--extract", required=True)
    run.add_argument("--write", action="store_true")
    summarize = sub.add_parser("summarize")
    summarize.add_argument("--extract", required=True)
    calibrate = sub.add_parser("calibrate")
    calibrate.add_argument("--labels", required=True)
    init = sub.add_parser("init", help="This project needs interview; writes uyp.json")
    init.add_argument("--contributors", choices=("solo", "multi"))
    init.add_argument("--spec-up-front", choices=("yes", "no"))
    init.add_argument("--persist-lessons", choices=("repo", "session"))
    init.add_argument("--quality", choices=("strict", "explore"))
    init.add_argument("--workflow", help="Override workflow: spec-driven | private-episodic | prof")
    init.add_argument("--decided-at", dest="decided_at")
    init.add_argument("--rationale")
    init.add_argument("--yes", action="store_true", help="Accept recommendation without prompting")
    for item in (count, prereqs, run, summarize, calibrate, init):
        item.add_argument(
            "--root",
            dest="sub_root",
            default=None,
            help="Repo root (also accepted before the subcommand)",
        )
    sub.add_parser("prereq-table")
    args = parser.parse_args()
    engine_root = Path(args.root)
    if getattr(args, "sub_root", None):
        args.root = args.sub_root
    prereq_root = resolve_prereq_root(args)
    member_root = resolve_member_root(args)
    if args.cmd == "count":
        return cmd_count(Path(args.extract), args.write, member_root)
    if args.cmd == "classify":
        return cmd_classify(
            Path(args.extract) if args.extract else None,
            Path(args.signals) if args.signals else None,
        )
    if args.cmd == "prereqs":
        return cmd_prereqs(args.style, prereq_root)
    if args.cmd == "prereq-table":
        print(json.dumps(prerequisite_checks(prereq_root), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run":
        return cmd_run(Path(args.extract), args.write, prereq_root, member_root)
    if args.cmd == "summarize":
        return cmd_summarize(Path(args.extract), prereq_root, member_root)
    if args.cmd == "init":
        return cmd_init(args, engine_root)
    return cmd_calibrate(Path(args.labels), prereq_root)


if __name__ == "__main__":
    raise SystemExit(main())