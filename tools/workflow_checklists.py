#!/usr/bin/env python3
"""Richard Pickett approved provisional quality checklists (A5, 2026-12-25)."""

from __future__ import annotations

from typing import Any

PROVISIONAL_CHECKLISTS: dict[str, list[str]] = {
    "spec-driven": [
        "State the exact outcome and scope boundary (what is in and what is out).",
        "Include at least one fail-able acceptance check or concrete input/output example.",
        "Name the real files, interfaces, or constraints the AI must respect.",
        'Put durable rules in the spec or repo, not in "remember this for next time" chat memory.',
    ],
    "private-episodic": [
        'State the goal and what "good enough for this session" looks like (success signal).',
        "Give the minimal context and constraints for this turn without over-specifying the implementation unless you want exact code.",
        "Ask for a concrete artifact or quick check at the end of the turn instead of assuming it worked.",
        "Stay lightweight - do not add heavy repo process unless the project is outgrowing episodic work.",
    ],
}


def checklist_for_workflow(workflow_key: str) -> list[str]:
    """Return the provisional checklist lines for a workflow key, or empty for PROF."""
    return list(PROVISIONAL_CHECKLISTS.get(workflow_key) or [])


def _count(counts: dict[str, int], signal_id: int) -> int:
    return int(counts.get(str(signal_id), 0))


def coaching_cues(workflow_key: str, counts: dict[str, int]) -> list[str]:
    """Emit concrete checklist-indexed cues from missing or conflicting signals."""
    cues: list[str] = []
    if workflow_key == "spec-driven":
        if _count(counts, 9) == 0 or _count(counts, 16) == 0:
            cues.append(
                "Checklist 1: State the exact outcome and what is in vs out of scope."
            )
        if _count(counts, 9) == 0 and _count(counts, 12) == 0 and _count(counts, 13) == 0:
            cues.append(
                "Checklist 2: Add a fail-able acceptance check or a concrete input/output example."
            )
        if _count(counts, 4) == 0 and _count(counts, 18) == 0:
            cues.append(
                "Checklist 3: Name real files, interfaces, output format, or binding constraints."
            )
        if _count(counts, 8) >= 1:
            cues.append(
                'Checklist 4: Move durable rules into the spec or repo instead of chat-only memory.'
            )
        elif _count(counts, 4) == 0:
            cues.append(
                "Checklist 4: State binding rules in the spec or repo artifacts, not only in chat."
            )
    elif workflow_key == "private-episodic":
        if _count(counts, 9) == 0:
            cues.append(
                'Checklist 1 and 3: State the goal and a success signal; ask for a quick check or artifact at end of turn.'
            )
        if _count(counts, 1) >= 1 or _count(counts, 12) >= 1 or _count(counts, 13) >= 1:
            cues.append(
                "Checklist 2: Trim solution-shape or heavy spec detail unless you want exact code this turn."
            )
        if _count(counts, 11) >= 1:
            cues.append(
                "Checklist 4: Avoid heavy staged process; keep this turn lightweight unless the repo is outgrowing episodic work."
            )
        if not cues:
            cues.append(
                "Checklist 3: End the turn by asking for a concrete artifact or a one-line proof it worked."
            )
    return cues


def annotate_recommendations(
    recommendations: list[dict[str, Any]],
    workflow_key: str | None,
    counts: dict[str, int],
) -> list[dict[str, Any]]:
    """Append checklist references to improve rationales when a workflow is chosen."""
    items = checklist_for_workflow(workflow_key or "")
    if not items:
        return recommendations
    cue_text = "; ".join(coaching_cues(workflow_key or "", counts))
    if not cue_text:
        return recommendations
    out: list[dict[str, Any]] = []
    for row in recommendations:
        copied = dict(row)
        if copied.get("kind") == "improve" and copied.get("rationale"):
            copied["rationale"] = f"{copied['rationale']} Provisional checklist: {cue_text}"
        out.append(copied)
    return out


def format_checklist_section(
    workflow_key: str | None,
    public_name: str,
    counts: dict[str, int],
) -> list[str]:
    """Lines to append to `format_audit` for spec-driven and private, episodic workflows."""
    items = checklist_for_workflow(workflow_key or "")
    if not items:
        return []
    lines = [f"Provisional quality checklist ({public_name}):"]
    for index, text in enumerate(items, start=1):
        lines.append(f"  {index}. {text}")
    cues = coaching_cues(workflow_key or "", counts)
    if cues:
        lines.append("Coaching cues for this prompt:")
        for cue in cues[:4]:
            lines.append(f"  - {cue}")
    return lines