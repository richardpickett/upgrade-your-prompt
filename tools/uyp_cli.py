#!/usr/bin/env python3
"""User-facing `uyp` CLI: init, pasted prompts, session JSONL."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from uyp_config import build_plain_extract, print_usage_message, split_prompt_blocks  # noqa: E402


def product_root() -> Path:
    """Installed product checkout (engine + prereq oracle)."""
    return ROOT


def member_root(explicit: str | None) -> Path:
    """Member repo root for uyp.json and session sidecars."""
    if explicit:
        return Path(explicit).resolve()
    return Path.cwd()


def run_eval_py(argv: list[str]) -> int:
    """Run evaluate_prompts.py with the given argv tail."""
    eval_py = product_root() / "tools" / "evaluate_prompts.py"
    return subprocess.call([sys.executable, str(eval_py)] + argv)


def run_summarize(extract: Path, member: Path) -> int:
    """Delegate to evaluate_prompts summarize."""
    prereq = product_root()
    return run_eval_py(
        [
            "--root",
            str(member),
            "--prereq-root",
            str(prereq),
            "--member-root",
            str(member),
            "summarize",
            "--extract",
            str(extract),
        ]
    )


def parse_init(argv: list[str], member: Path) -> int:
    """Parse `uyp init` flags and run the interview."""
    parser = argparse.ArgumentParser(prog="uyp init")
    parser.add_argument("--member-root")
    parser.add_argument("--contributors", choices=("solo", "multi"))
    parser.add_argument("--spec-up-front", choices=("yes", "no"))
    parser.add_argument("--persist-lessons", choices=("repo", "session"))
    parser.add_argument("--quality", choices=("strict", "explore"))
    parser.add_argument("--workflow")
    parser.add_argument("--decided-at", dest="decided_at")
    parser.add_argument("--rationale")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)
    if args.member_root:
        member = member_root(args.member_root)
    tail: list[str] = []
    for key in (
        "contributors",
        "spec_up_front",
        "persist_lessons",
        "quality",
        "workflow",
        "decided_at",
        "rationale",
    ):
        val = getattr(args, key, None)
        if val:
            tail.extend([f"--{key.replace('_', '-')}", str(val)])
    if args.yes:
        tail.append("--yes")
    return run_eval_py(["--root", str(product_root()), "init", "--root", str(member)] + tail)


def parse_eval(argv: list[str], member: Path) -> int:
    """Parse evaluate argv: --prompt, file path, or stdin."""
    parser = argparse.ArgumentParser(prog="uyp")
    parser.add_argument("--member-root")
    parser.add_argument("--prompt", action="append", default=[])
    parser.add_argument("path", nargs="?", default=None)
    args = parser.parse_args(argv)
    if args.member_root:
        member = member_root(args.member_root)

    prompts: list[str] = list(args.prompt or [])
    extract: Path | None = None
    temp_extract: Path | None = None

    if args.path == "-":
        prompts.extend(split_prompt_blocks(sys.stdin.read()))
    elif args.path:
        candidate = Path(args.path)
        if not candidate.is_file():
            print(f"uyp: not a file: {candidate}", file=sys.stderr)
            return 2
        if candidate.suffix.lower() == ".jsonl":
            extract = candidate.resolve()
        elif candidate.suffix.lower() in {".txt", ".md"}:
            prompts.extend(split_prompt_blocks(candidate.read_text(encoding="utf-8")))
        else:
            print("uyp: expected .jsonl, .txt, or .md file, or use - for stdin", file=sys.stderr)
            return 2

    if prompts:
        temp_extract = build_plain_extract(prompts)
        extract = temp_extract

    if extract is None:
        print_usage_message()
        return 2

    code = run_summarize(extract, member)
    if temp_extract is not None:
        temp_extract.unlink(missing_ok=True)
    return code


def main(argv: list[str] | None = None) -> int:
    """Dispatch `uyp` or `uyp init`."""
    raw = list(argv if argv is not None else sys.argv[1:])
    member = member_root(None)
    if raw and raw[0] == "init":
        return parse_init(raw[1:], member)
    return parse_eval(raw, member)


if __name__ == "__main__":
    raise SystemExit(main())