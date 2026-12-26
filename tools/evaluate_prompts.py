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
"""

from __future__ import annotations

import argparse
import json
import sys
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
    signal_lines,
    write_evaluation,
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


def cmd_run(extract: Path, write: bool, repo: Path) -> int:
    """Run the full evaluate path and print the auditable report."""
    report = evaluate(extract, repo)
    printable = {
        "engine": report["engine"],
        "extract": report["extract"],
        "prereq_root": report["prereq_root"],
        "counts": report["counts"],
        "occurrences": report["occurrences"],
        "uncertain": report["uncertain"],
        "style": report["style"],
        "prerequisites": report["prerequisites"],
        "recommendations": report["recommendations"],
        "audit": report["audit"],
        "gcar": report["gcar"],
    }
    print(json.dumps(printable, ensure_ascii=False, indent=2))
    if write:
        write_evaluation(report, repo, extract.stem)
        dest = repo / "session-signals" / f"{extract.stem}.jsonl"
        problems = check_signal_file(extract, dest)
        if problems:
            for item in problems:
                print(item, file=sys.stderr)
            return 1
    return 0


def cmd_summarize(extract: Path, repo: Path) -> int:
    """Print the human audit summary used by `uyp`."""
    print(format_audit(evaluate(extract, repo)))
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
    parser.add_argument("--root", default=str(ROOT), help="Repo root for writes and prereq checks")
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
    for item in (count, prereqs, run, summarize, calibrate):
        item.add_argument(
            "--root",
            dest="sub_root",
            default=None,
            help="Repo root (also accepted before the subcommand)",
        )
    sub.add_parser("prereq-table")
    args = parser.parse_args()
    repo = Path(getattr(args, "sub_root", None) or args.root)
    if args.cmd == "count":
        return cmd_count(Path(args.extract), args.write, repo)
    if args.cmd == "classify":
        return cmd_classify(
            Path(args.extract) if args.extract else None,
            Path(args.signals) if args.signals else None,
        )
    if args.cmd == "prereqs":
        return cmd_prereqs(args.style, repo)
    if args.cmd == "prereq-table":
        print(json.dumps(prerequisite_checks(repo), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run":
        return cmd_run(Path(args.extract), args.write, repo)
    if args.cmd == "summarize":
        return cmd_summarize(Path(args.extract), repo)
    return cmd_calibrate(Path(args.labels), repo)


if __name__ == "__main__":
    raise SystemExit(main())
