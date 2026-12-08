#!/usr/bin/env python3
"""Extract one omp session id into session-logs/omp--<id>.jsonl.

Shape source: omp session 01a1e27f-a64f-7093-9db3-25e826b5b779.
Line types used: session, message. Roles: user, assistant, toolResult.
Content parts used: text, toolCall. Thinking parts are dropped.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "session-logs"
SESSIONS = Path.home() / ".omp" / "agent" / "sessions"


def find_log(session_id: str) -> Path | None:
    matches = [p for p in SESSIONS.glob(f"*/*_{session_id}.jsonl") if p.is_file()]
    if not matches:
        return None
    return matches[0]


def text_parts(content) -> str:
    if not isinstance(content, list):
        return ""
    chunks = []
    for part in content:
        if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str):
            chunks.append(part["text"])
    return "\n".join(chunks)


def turn(session_id: str, turn_id, parent, role: str, at, text: str, tool_name=None, tool_arguments=None, tool_result=None) -> dict:
    return {
        "record": "turn",
        "session_id": session_id,
        "turn_id": turn_id,
        "parent_turn_id": parent,
        "role": role,
        "at": at,
        "text": text,
        "tool_name": tool_name,
        "tool_arguments": tool_arguments,
        "tool_result": tool_result,
    }


def list_sessions() -> int:
    if not SESSIONS.is_dir():
        return 0
    for path in SESSIONS.glob("*/*.jsonl"):
        session = None
        try:
            with path.open(encoding="utf-8") as handle:
                for line in handle:
                    if not line.strip():
                        continue
                    item = json.loads(line)
                    if item.get("type") == "session":
                        session = item
                        break
        except (OSError, json.JSONDecodeError):
            continue
        if session is None:
            continue
        stamp = session.get("timestamp") or ""
        sort = 0
        if isinstance(stamp, str) and stamp:
            try:
                sort = int(datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp() * 1000)
            except ValueError:
                sort = 0
        row = {
            "at": stamp,
            "sort": sort,
            "repo": session.get("cwd") or "",
            "topic": session.get("title") or "",
            "session_id": session.get("id") or path.stem.split("_", 1)[-1],
            "agent": "omp",
        }
        print(json.dumps(row, ensure_ascii=False))
    return 0


def extract(session_id: str) -> int:
    path = find_log(session_id)
    if path is None:
        print(f"not-found omp {session_id}")
        return 0
    session = None
    turns = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        kind = obj.get("type")
        if kind == "session":
            session = obj
            continue
        if kind != "message":
            continue
        message = obj.get("message") or {}
        role = message.get("role")
        content = message.get("content")
        at = message.get("timestamp") or obj.get("timestamp")
        turn_id = obj.get("id")
        parent = obj.get("parentId")
        if role == "user":
            turns.append(turn(session_id, turn_id, parent, "human", at, text_parts(content)))
        elif role == "assistant":
            body = text_parts(content)
            if body:
                turns.append(turn(session_id, turn_id, parent, "model", at, body))
            if isinstance(content, list):
                for part in content:
                    if not isinstance(part, dict) or part.get("type") != "toolCall":
                        continue
                    args = part.get("arguments")
                    turns.append(
                        turn(
                            session_id,
                            part.get("id") or turn_id,
                            turn_id,
                            "model",
                            at,
                            "",
                            tool_name=part.get("name"),
                            tool_arguments=json.dumps(args, ensure_ascii=False) if args is not None else None,
                        )
                    )
        elif role == "toolResult":
            turns.append(
                turn(
                    session_id,
                    turn_id,
                    parent,
                    "model",
                    at,
                    "",
                    tool_name=message.get("toolName"),
                    tool_result=text_parts(content),
                )
            )
    if session is None:
        print(f"TODO omp {session_id}: session line missing")
        return 0
    header = {
        "record": "session",
        "session_id": session.get("id") or session_id,
        "agent": "omp",
        "started_at": session.get("timestamp"),
        "updated_at": session.get("timestamp"),
        "workspace": session.get("cwd"),
        "missing_fields": [],
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"omp--{session_id}.jsonl"
    lines = [json.dumps(header, ensure_ascii=False)]
    lines.extend(json.dumps(item, ensure_ascii=False) for item in turns)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {dest.relative_to(ROOT)} turns {len(turns)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract one omp session id or list sessions")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--id")
    group.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if args.list:
        return list_sessions()
    try:
        return extract(args.id)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"TODO omp {args.id}: {exc.__class__.__name__}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
