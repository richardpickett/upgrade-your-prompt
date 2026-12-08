#!/usr/bin/env python3
"""Extract one Cursor session id.

Latest-session shape (d1c1c8f8-dbdb-4a2a-b602-787250cae80d):
meta.json, prompt_history.json, store.db.
store.db tables: blobs(id, data), meta(key, value).
The meta value is hex-encoded JSON (agent id, root blob id, model name). It is not a turn.
UTF-8 JSON blobs are messages in sqlite rowid order:
  role user|assistant|tool, content string or a list of parts.
  parts: text, reasoning, tool-call (toolName, toolCallId, args), tool-result (toolName, toolCallId, result).
Reasoning parts and system blobs are not stored.
Blobs that are not UTF-8 JSON are left unread. That gap is a missing field, not a crash.
If no JSON messages exist, prompt_history.json (list of strings) is the human-text fallback.
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "session-logs"
CHATS = Path.home() / ".cursor" / "chats"


def find_dir(session_id: str) -> Path | None:
    matches = [p for p in CHATS.glob(f"*/{session_id}") if p.is_dir()]
    return matches[0] if matches else None


def iso_ms(value) -> str | None:
    if not isinstance(value, (int, float)):
        return None
    return datetime.fromtimestamp(value / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def turn(session_id, turn_id, parent, role, text, tool_name=None, tool_arguments=None, tool_result=None) -> dict:
    return {
        "record": "turn",
        "session_id": session_id,
        "turn_id": turn_id,
        "parent_turn_id": parent,
        "role": role,
        "at": None,
        "text": text,
        "tool_name": tool_name,
        "tool_arguments": tool_arguments,
        "tool_result": tool_result,
    }


def json_messages(db_path: Path) -> tuple[list[tuple[str, dict]], int]:
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    found = []
    binary = 0
    try:
        for blob_id, data in con.execute("SELECT id, data FROM blobs ORDER BY rowid"):
            if isinstance(data, str):
                data = data.encode()
            try:
                obj = json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                binary += 1
                continue
            if isinstance(obj, dict) and "role" in obj:
                found.append((blob_id, obj))
            else:
                binary += 1
    finally:
        con.close()
    return found, binary


def turns_from_messages(session_id: str, messages: list[tuple[str, dict]]) -> list[dict]:
    turns = []
    for blob_id, obj in messages:
        role = obj.get("role")
        content = obj.get("content")
        if role == "system":
            continue
        if role == "user":
            if isinstance(content, str):
                text = content
            elif isinstance(content, list):
                text = "\n".join(
                    part.get("text", "")
                    for part in content
                    if isinstance(part, dict) and part.get("type") == "text" and isinstance(part.get("text"), str)
                )
            else:
                text = ""
            turns.append(turn(session_id, blob_id, None, "human", text))
            continue
        if role not in ("assistant", "tool") or not isinstance(content, list):
            continue
        texts = []
        for part in content:
            if not isinstance(part, dict):
                continue
            kind = part.get("type")
            if kind == "text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
            elif kind == "tool-call":
                args = part.get("args")
                turns.append(
                    turn(
                        session_id,
                        part.get("toolCallId") or blob_id,
                        blob_id,
                        "model",
                        "",
                        tool_name=part.get("toolName"),
                        tool_arguments=json.dumps(args, ensure_ascii=False) if args is not None else None,
                    )
                )
            elif kind == "tool-result":
                result = part.get("result")
                turns.append(
                    turn(
                        session_id,
                        blob_id,
                        part.get("toolCallId"),
                        "model",
                        "",
                        tool_name=part.get("toolName"),
                        tool_result=result if isinstance(result, str) else None,
                    )
                )
        if role == "assistant" and texts:
            turns.append(turn(session_id, blob_id, None, "model", "\n".join(texts)))
    return turns


def history_turns(session_id: str, history) -> list[dict] | None:
    if not isinstance(history, list) or any(not isinstance(item, str) for item in history):
        return None
    return [turn(session_id, None, None, "human", text) for text in history]


def list_sessions() -> int:
    if not CHATS.is_dir():
        return 0
    for meta_path in CHATS.glob("*/*/meta.json"):
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        updated = meta.get("updatedAtMs")
        started = meta.get("createdAtMs")
        stamp = updated if isinstance(updated, (int, float)) else started
        row = {
            "at": iso_ms(stamp) or "",
            "sort": stamp if isinstance(stamp, (int, float)) else 0,
            "repo": meta.get("cwd") or "",
            "topic": meta.get("title") or "",
            "session_id": meta_path.parent.name,
            "agent": "cursor",
        }
        print(json.dumps(row, ensure_ascii=False))
    return 0


def extract(session_id: str) -> int:
    directory = find_dir(session_id)
    if directory is None:
        print(f"not-found cursor {session_id}")
        return 0
    meta_path = directory / "meta.json"
    if not meta_path.is_file():
        print(f"TODO cursor {session_id}: meta.json missing")
        return 0
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    missing = ["Timestamp per turn"]
    turns: list[dict] = []
    db_path = directory / "store.db"
    if db_path.is_file():
        messages, binary = json_messages(db_path)
        if binary:
            missing.append("Binary blobs")
        if messages:
            turns = turns_from_messages(session_id, messages)
        elif binary:
            print(f"TODO cursor {session_id}: store.db has no UTF-8 JSON messages")
            return 0
    if not turns:
        history_path = directory / "prompt_history.json"
        if not history_path.is_file():
            print(f"TODO cursor {session_id}: no JSON messages and no prompt_history.json")
            return 0
        history = json.loads(history_path.read_text(encoding="utf-8"))
        turns = history_turns(session_id, history)
        if turns is None:
            print(f"TODO cursor {session_id}: prompt_history.json is not a list of strings")
            return 0
        missing.extend(
            [
                "Turn id",
                "Parent turn id",
                "Model text",
                "Tool name and arguments",
                "Tool result text",
            ]
        )
    header = {
        "record": "session",
        "session_id": session_id,
        "agent": "cursor",
        "started_at": iso_ms(meta.get("createdAtMs")),
        "updated_at": iso_ms(meta.get("updatedAtMs")),
        "workspace": meta.get("cwd"),
        "missing_fields": missing,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / f"cursor--{session_id}.jsonl"
    lines = [json.dumps(header, ensure_ascii=False)]
    lines.extend(json.dumps(item, ensure_ascii=False) for item in turns)
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {dest.relative_to(ROOT)} turns {len(turns)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract one Cursor session id or list sessions")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--id")
    group.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if args.list:
        return list_sessions()
    try:
        return extract(args.id)
    except (OSError, json.JSONDecodeError, sqlite3.DatabaseError) as exc:
        print(f"TODO cursor {args.id}: {exc.__class__.__name__}", file=sys.stderr)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
