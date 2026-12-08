#!/usr/bin/env python3
"""Evaluate a stored session: count signals, classify style, check prereqs, recommend.

Usage:
  python3 tools/evaluate_prompts.py count --extract <jsonl>
  python3 tools/evaluate_prompts.py classify --extract <jsonl>
  python3 tools/evaluate_prompts.py prereqs --style collaborative
  python3 tools/evaluate_prompts.py run --extract <jsonl> [--write] [--root <repo>]
  python3 tools/evaluate_prompts.py calibrate --labels <json>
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


def cmd_classify(extract: Path) -> int:
    """Print the style classification for one extract."""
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
        "counts": report["counts"],
        "occurrences": report["occurrences"],
        "uncertain": report["uncertain"],
        "style": report["style"],
        "prerequisites": report["prerequisites"],
        "recommendations": report["recommendations"],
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
    classify.add_argument("--extract", required=True)
    prereqs = sub.add_parser("prereqs")
    prereqs.add_argument("--style", required=True)
    run = sub.add_parser("run")
    run.add_argument("--extract", required=True)
    run.add_argument("--write", action="store_true")
    calibrate = sub.add_parser("calibrate")
    calibrate.add_argument("--labels", required=True)
    sub.add_parser("prereq-table")
    args = parser.parse_args()
    repo = Path(args.root)
    if args.cmd == "count":
        return cmd_count(Path(args.extract), args.write, repo)
    if args.cmd == "classify":
        return cmd_classify(Path(args.extract))
    if args.cmd == "prereqs":
        return cmd_prereqs(args.style, repo)
    if args.cmd == "prereq-table":
        print(json.dumps(prerequisite_checks(repo), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "run":
        return cmd_run(Path(args.extract), args.write, repo)
    return cmd_calibrate(Path(args.labels), repo)


if __name__ == "__main__":
    raise SystemExit(main())
