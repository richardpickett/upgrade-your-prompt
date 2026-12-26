#!/usr/bin/env python3
"""Patterns report. Reads analyses only. Does not open extracts or harness stores."""

from __future__ import annotations

import json
from pathlib import Path

from score import score_session
from signals import public_style_name


def build(root: Path) -> str:
    evidence_dir = root / "session-evidence"
    critiques = root / "session-critiques"
    observations = root / "session-observations"
    lines = ["# Patterns report", ""]
    files = sorted(evidence_dir.glob("*.jsonl")) if evidence_dir.is_dir() else []
    if not files:
        lines.append("No analyses yet.")
        lines.append("")
        return "\n".join(lines)
    for path in files:
        series_file = root / "session-series" / f"{path.stem}.jsonl"
        scored = score_session(path, None, series_file)["series"]
        critique = critiques / f"{path.stem}.md"
        if len(scored) == 1:
            lines.append(f"## {path.stem}")
            lines.append("")
            lines.append(f"Headline rung: {scored[0]['headline']}")
        else:
            for index, item in enumerate(scored):
                if index:
                    lines.append("")
                lines.append(f"## {path.stem}, series {item['series']}")
                lines.append("")
                lines.append(f"Headline rung: {item['headline']}")
        if critique.is_file():
            lines.append("")
            lines.append(critique.read_text(encoding="utf-8").strip())
        obs = observations / f"{path.stem}.jsonl"
        if obs.is_file():
            lines.append("")
            lines.append("Observations:")
            for line in obs.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    item = json.loads(line)
                    lines.append(f"- {item.get('kind')}: {item.get('text')}")
        style_path = root / "session-style" / f"{path.stem}.jsonl"
        if style_path.is_file():
            style = json.loads(style_path.read_text(encoding="utf-8").splitlines()[0])
            lines.append("")
            primary = style.get("primary") or "undetermined"
            lines.append(
                f"Primary style: {public_style_name(str(primary))} "
                f"(confidence {style.get('confidence')})"
            )
        rec_path = root / "session-recommendations" / f"{path.stem}.jsonl"
        if rec_path.is_file():
            rec = json.loads(rec_path.read_text(encoding="utf-8").splitlines()[0])
            actions = rec.get("actions") or []
            if actions:
                lines.append("")
                lines.append("Prompt recommendations:")
                for item in actions[:5]:
                    lines.append(
                        f"- ({item.get('kind')}) {item.get('action')}"
                    )
        lines.append("")
    return "\n".join(lines)


def write(root: Path) -> Path:
    dest = root / "patterns-report.md"
    dest.write_text(build(root), encoding="utf-8")
    return dest
