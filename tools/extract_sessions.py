#!/usr/bin/env python3
"""List or extract named ids through the three leftover shape jobs.

Live export is `python3 tools/run_pipeline.py export` (ADR 0007 filename
`session-logs/<agent>--<session_id>.jsonl`). These jobs write that same stem.
A not-found or TODO from one shape does not stop the other shapes.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JOBS = [
    ROOT / "tools" / "extract_omp.py",
    ROOT / "tools" / "extract_cursor.py",
    ROOT / "tools" / "extract_copilot.py",
]


def clean(value: str) -> str:
    return " ".join(str(value).split()) or "-"


def list_sessions() -> int:
    rows = []
    for job in JOBS:
        result = subprocess.run([sys.executable, str(job), "--list"], check=False, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"TODO {job.name} list: exit {result.returncode}", file=sys.stderr)
            continue
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    rows.sort(key=lambda row: row.get("sort") or 0, reverse=True)
    for row in rows[:20]:
        print(
            "\t".join(
                [
                    clean(row.get("at") or ""),
                    clean(row.get("repo") or ""),
                    clean(row.get("topic") or ""),
                    clean(row.get("session_id") or ""),
                    clean(row.get("agent") or ""),
                ]
            )
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="List recent sessions or extract named ids")
    parser.add_argument("ids", nargs="*")
    args = parser.parse_args()
    if not args.ids:
        return list_sessions()
    failed = False
    for session_id in args.ids:
        for job in JOBS:
            result = subprocess.run([sys.executable, str(job), "--id", session_id], check=False)
            if result.returncode != 0:
                print(f"TODO {job.name} {session_id}: exit {result.returncode}")
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
