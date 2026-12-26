#!/usr/bin/env python3
"""Member `uyp.json` config, init interview, and plain-text prompt extracts."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from signals import (  # noqa: E402
    PUBLIC_STYLE_NAMES,
    STYLE_AIA,
    STYLE_COLLAB,
    STYLE_HFL,
    public_style_name,
)

SCHEMA_VERSION = 1
UYP_FILENAME = "uyp.json"

WORKFLOW_KEYS = ("spec-driven", "private-episodic", "prof")
WORKFLOW_TO_STYLE = {
    "spec-driven": STYLE_HFL,
    "private-episodic": STYLE_AIA,
    "prof": STYLE_COLLAB,
}
STYLE_TO_WORKFLOW = {value: key for key, value in WORKFLOW_TO_STYLE.items()}

SYSTEM_DOC_PATHS = {
    "spec-driven": "docs/systems/spec-driven-workflow.md",
    "private-episodic": "docs/systems/private-episodic-workflow.md",
    "prof": "docs/systems/prof-workflow.md",
}

INTERVIEW_QUESTIONS = (
    "Does this repo have multiple people or agents contributing over time, or is it a solo/private project?",
    "Do you want specs and acceptance checks written up front before coding, or do you prefer learning/iterating as you go?",
    "Does the AI need to preserve reusable process lessons across sessions in the repo itself, or only help within individual sessions?",
    "How strict are your quality gates / repeatability requirements (production/shared system vs quick exploration)?",
    "Which of the three systems fits best right now? (Spec-driven workflow, Private, episodic workflow, PROF workflow)",
)


def workflow_key_from_style(style_code: str) -> str | None:
    """Map an internal style code to a `uyp.json` workflow key."""
    return STYLE_TO_WORKFLOW.get(style_code)


def style_from_workflow_key(key: str) -> str | None:
    """Map a `uyp.json` workflow key to the internal style code."""
    return WORKFLOW_TO_STYLE.get(key)


def uyp_json_path(root: Path) -> Path:
    """Return the expected `uyp.json` path under a repo root."""
    return root / UYP_FILENAME


def load_uyp_config(root: Path) -> dict[str, Any] | None:
    """Load and validate `uyp.json` from `root`, or return None if missing."""
    path = uyp_json_path(root)
    if not path.is_file():
        return None
    payload = json.loads(path.read_text(encoding="utf-8"))
    return normalize_uyp_config(payload, path)


def normalize_uyp_config(payload: dict[str, Any], source: Path | None = None) -> dict[str, Any]:
    """Validate required fields and fill derived `public_name` when absent."""
    version = payload.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ValueError(f"unsupported schema_version {version!r} in {source or UYP_FILENAME}")
    workflow = payload.get("workflow")
    if workflow not in WORKFLOW_KEYS:
        raise ValueError(f"workflow must be one of {WORKFLOW_KEYS}, got {workflow!r}")
    style = style_from_workflow_key(workflow)
    if style is None:
        raise ValueError(f"unknown workflow key {workflow!r}")
    public = payload.get("public_name") or public_style_name(style)
    return {
        "schema_version": SCHEMA_VERSION,
        "workflow": workflow,
        "public_name": public,
        "decided_at": payload.get("decided_at") or "",
        "rationale": payload.get("rationale") or "",
        "answers": payload.get("answers") if isinstance(payload.get("answers"), dict) else {},
        "coaching_style": style,
        "source_path": str(source) if source else "",
    }


def write_uyp_config(root: Path, config: dict[str, Any]) -> Path:
    """Write `uyp.json` atomically under `root`."""
    root.mkdir(parents=True, exist_ok=True)
    workflow = config["workflow"]
    style = style_from_workflow_key(workflow)
    if style is None:
        raise ValueError(f"unknown workflow {workflow!r}")
    out = {
        "schema_version": SCHEMA_VERSION,
        "workflow": workflow,
        "public_name": config.get("public_name") or public_style_name(style),
        "decided_at": config.get("decided_at") or date.today().isoformat(),
        "rationale": config.get("rationale") or "",
    }
    if config.get("answers"):
        out["answers"] = config["answers"]
    dest = uyp_json_path(root)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dest


def recommend_workflow(answers: dict[str, str]) -> tuple[str, str]:
    """Return `(workflow_key, rationale)` from interview answer codes."""
    contributors = answers.get("contributors", "")
    spec_up_front = answers.get("spec_up_front", "")
    persist = answers.get("persist_lessons", "")
    quality = answers.get("quality", "")

    scores = {key: 0 for key in WORKFLOW_KEYS}
    if contributors in ("multi", "team", "shared"):
        scores["prof"] += 2
        scores["spec-driven"] += 1
    elif contributors in ("solo", "private"):
        scores["private-episodic"] += 2

    if spec_up_front in ("yes", "upfront", "spec"):
        scores["spec-driven"] += 3
    elif spec_up_front in ("no", "iterate", "learn"):
        scores["private-episodic"] += 2

    if persist in ("repo", "yes", "durable"):
        scores["prof"] += 2
        scores["spec-driven"] += 1
    elif persist in ("session", "no", "ephemeral"):
        scores["private-episodic"] += 2

    if quality in ("strict", "production", "shared"):
        scores["spec-driven"] += 2
        scores["prof"] += 2
    elif quality in ("explore", "quick", "low"):
        scores["private-episodic"] += 2

    best = max(WORKFLOW_KEYS, key=lambda item: scores[item])
    name = PUBLIC_STYLE_NAMES[style_from_workflow_key(best) or STYLE_HFL]
    rationale = (
        f"Based on your answers, {name} fits best: "
        f"contributors={contributors or 'unspecified'}, "
        f"spec_up_front={spec_up_front or 'unspecified'}, "
        f"persist_lessons={persist or 'unspecified'}, "
        f"quality={quality or 'unspecified'}."
    )
    return best, rationale


def split_prompt_blocks(text: str) -> list[str]:
    """Split plain text into human prompt blocks (blank line separated)."""
    blocks = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            if current:
                blocks.append("\n".join(current).strip())
                current = []
            continue
        current.append(line)
    if current:
        blocks.append("\n".join(current).strip())
    cleaned = [item for item in blocks if item]
    if cleaned:
        return cleaned
    stripped = text.strip()
    return [stripped] if stripped else []


def build_plain_extract(
    prompts: list[str],
    dest: Path | None = None,
    session_id: str = "pasted",
    agent: str = "member",
) -> Path:
    """Build a minimal ADR 0007 JSONL extract from plain-text human prompts."""
    if not prompts:
        raise ValueError("at least one prompt is required")
    lines = [
        json.dumps(
            {
                "record": "session",
                "session_id": session_id,
                "agent": agent,
                "missing_fields": [],
            }
        )
    ]
    for index, text in enumerate(prompts, start=1):
        lines.append(
            json.dumps(
                {
                    "record": "turn",
                    "session_id": session_id,
                    "turn_id": f"h{index}",
                    "role": "human",
                    "text": text,
                }
            )
        )
        lines.append(
            json.dumps(
                {
                    "record": "turn",
                    "session_id": session_id,
                    "turn_id": f"m{index}",
                    "role": "model",
                    "text": "Acknowledged.",
                }
            )
        )
    body = "\n".join(lines) + "\n"
    if dest is None:
        import tempfile

        handle = tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".jsonl",
            delete=False,
            encoding="utf-8",
        )
        handle.write(body)
        handle.close()
        return Path(handle.name)
    dest.write_text(body, encoding="utf-8")
    return dest


def parse_workflow_choice(raw: str) -> str:
    """Normalize a workflow answer or flag to a canonical workflow key."""
    lowered = raw.strip().lower()
    aliases = {
        "spec-driven": "spec-driven",
        "spec": "spec-driven",
        "hfl": "spec-driven",
        "human-front-loaded": "spec-driven",
        "spec-driven workflow": "spec-driven",
        "private-episodic": "private-episodic",
        "private": "private-episodic",
        "episodic": "private-episodic",
        "aia": "private-episodic",
        "agent-internal": "private-episodic",
        "private, episodic workflow": "private-episodic",
        "prof": "prof",
        "prof workflow": "prof",
        "collab": "prof",
        "collaborative": "prof",
    }
    if lowered in WORKFLOW_KEYS:
        return lowered
    if lowered in aliases:
        return aliases[lowered]
    raise ValueError(f"unknown workflow choice {raw!r}; use one of {WORKFLOW_KEYS}")


def system_page_path(product_root: Path, workflow_key: str) -> Path:
    """Resolve the steel-man doc path for a workflow key."""
    rel = SYSTEM_DOC_PATHS.get(workflow_key, "")
    return product_root / rel


def print_usage_message(stream: Any = sys.stderr) -> None:
    """Print actionable usage when `uyp` is invoked without input."""
    lines = [
        "uyp: no prompt or session input provided.",
        "",
        "Pass a pasted prompt:",
        "  uyp --prompt \"your prompt text\"",
        "  uyp --prompt \"first turn\" --prompt \"second turn\"",
        "  echo \"your prompt\" | uyp -",
        "  uyp path/to/prompts.txt",
        "  uyp path/to/prompts.md",
        "",
        "Or evaluate a stored session JSONL:",
        "  uyp path/to/session.jsonl",
        "",
        "Pick your workflow for this repo first:",
        "  uyp init",
        "  python3 tools/evaluate_prompts.py --root <repo> init",
    ]
    print("\n".join(lines), file=stream)