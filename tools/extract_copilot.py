#!/usr/bin/env python3
"""Extract one Copilot session id.

Empty requests is a known shape. A non-empty requests array is TODO.
That TODO does not raise.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "session-logs"
CODE = Path.home() / ".config" / "Code" / "User"


def find_file(session_id: str) -> Path | None:
    roots = [
        CODE / "workspaceStorage",
        CODE / "globalStorage" / "emptyWindowChatSessions",
    ]
    patterns = ["*/chatSessions/*.json", "*.json"]
    for root, pattern in zip(roots, patterns):
        if not root.is_dir():
            continue
        for path in root.glob(pattern):
            if path.stem == session_id or session_id in path.name:
                return path
    return None


def repo_for(path: Path) -> str:
    workspace = path.parent.parent / "workspace.json"
    if path.parent.name != "chatSessions" or not workspace.is_file():
        return ""
    try:
        data = json.loads(workspace.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    raw = data.get("folder") or data.get("workspace") or ""
    if not isinstance(raw, str):
        return ""
    if raw.startswith("file://"):
        raw = raw[7:]
    return raw


def list_sessions() -> int:
    roots = [
        CODE / "workspaceStorage",
        CODE / "globalStorage" / "emptyWindowChatSessions",
    ]
    patterns = ["*/chatSessions/*.json", "*.json"]
    for root, pattern in zip(roots, patterns):
        if not root.is_dir():
            continue
        for path in root.glob(pattern):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if not isinstance(data, dict) or "sessionId" not in data:
                continue
            stamp = data.get("lastMessageDate") or data.get("creationDate")
            at = ""
            sort = 0
            if isinstance(stamp, (int, float)):
                at = datetime.fromtimestamp(stamp / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                sort = stamp
            elif isinstance(stamp, str):
                at = stamp
                sort = stamp
            row = {
                "at": at,
                "sort": sort,
                "repo": repo_for(path),
                "topic": "",
                "session_id": data.get("sessionId") or path.stem,
                "agent": "copilot",
            }
            print(json.dumps(row, ensure_ascii=False))
    return 0


def extract(session_id: str) -> int:
    path = find_file(session_id)
    if path is None:
        print(f"not-found copilot {session_id}")
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    requests = data.get("requests")
    if requests:
        print(f"TODO copilot {session_id}: requests body shape is not determined")
        return 0
    header = {
        "record": "session",
        "session_id": data.get("sessionId") or session_id,
        "agent": "copilot",
        "started_at": data.get("creationDate"),
        "updated_at": data.get("lastMessageDate"),
        "workspace": None,
        "missing_fields": ["Human text", "Model text"],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"copilot--{session_id}.jsonl"
    dest.write_text(json.dumps(header, ensure_ascii=False) + "\n", encoding="utf-8")
    shown = dest.relative_to(ROOT) if dest.is_relative_to(ROOT) else dest
    print(f"wrote {shown} turns 0")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract one Copilot session id or list sessions")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--id")
    group.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if args.list:
        return list_sessions()
    try:
        return extract(args.id)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"TODO copilot {args.id}: {exc.__class__.__name__}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
