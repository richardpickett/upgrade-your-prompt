#!/usr/bin/env python3
"""Prompt-style signals: count, classify, check prerequisites, recommend.

The 23-signal set lives in docs/prof-and-signal-set.md. Decision rules live in
docs/signal-decision-rules.md. This module is the executable form of those rules.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ENGINE = "2026-12-08-signals-v1"
SIGNAL_IDS = tuple(range(1, 24))
DISCRIMINATING = tuple(range(1, 9))
UNIVERSAL = tuple(range(9, 24))
STYLE_HFL = "human-front-loaded"
STYLE_AIA = "agent-internal"
STYLE_COLLAB = "collaborative"
STYLE_UNDETERMINED = "undetermined"
STYLES = (STYLE_HFL, STYLE_AIA, STYLE_COLLAB)
EXCERPT_LIMIT = 400
AGREEMENT_BAR = 0.8

SIGNAL_NAMES = {
    1: "Solution-shape supplied",
    2: "Non-leaking Probe",
    3: "Fact added",
    4: "Rule stated (binding constraint)",
    5: "Gap surfaced then filled",
    6: "Pre-empted gap",
    7: "Reuse or engagement with prior record",
    8: "Agent-internal reflection or episodic store requested/accepted",
    9: "Testable definition of done / success criteria",
    10: "Explicit uncertainty or confidence marked by the human",
    11: "Decomposition into ordered sub-questions or stages",
    12: "Negative examples or counter-cases supplied",
    13: "Positive examples or worked fragments supplied",
    14: "Request for the agent to surface its own assumptions",
    15: "Rationale captured (why written into a durable place)",
    16: "Scope or constraint boundary explicitly limited",
    17: "Tool or action authorization",
    18: "Format or schema constraint",
    19: "Role or persona assignment",
    20: "Iteration or refinement directive",
    21: "Explicit hand-off or termination condition",
    22: "Correction of the agent's prior misunderstanding",
    23: "Meta-request about process",
}

SOLUTION_SHAPE = re.compile(
    r"(implement it this way|"
    r"implement .{0,80} by (writing|using)|"
    r"do it this way|"
    r"write a (function|class|module|parser)|"
    r"use (the )?(recursive descent|algorithm|pattern|library)|"
    r"```|"
    r"here is how|"
    r"step \d+:\s+(create|add|edit|implement|write))",
    re.I,
)
QUESTION_MARK = re.compile(r"\?")
QUESTION_OPEN = re.compile(
    r"^\s*(what|why|how|which|where|when|who|can you|could you|should we)\b",
    re.I,
)
FACT_ADDED = re.compile(
    r"(\bfact:|\ba fact:|\bthe fact is\b|\bin this domain\b|"
    r"\bthe stored log is\b|\bknown fact\b)",
    re.I,
)
RULE_STATED = re.compile(
    r"(\bmust not\b|\byou must\b|\bskills must\b|\bnever\b|\balways\b|"
    r"\bconstraint:|\bbinding:|\bthe constraint is\b)",
    re.I,
)
GAP_FILLED = re.compile(
    r"((gap|missing)[: ].{0,80}(fact:|is this:|filled:)|"
    r"we don'?t have .{0,60}\.\s*(fact:|the fact is)|"
    r"the gap is .{0,80}\.\s*)",
    re.I,
)
PREEMPTED = re.compile(
    r"(pre-empt|preempt|you'?ll need this before|before you (hit|start|need)|"
    r"fill this gap first)",
    re.I,
)
PRIOR_RECORD = re.compile(
    r"(\bADR\s+\d{4}\b|\bknowledge domain\b|\bfacts\.json\b|"
    r"\bsystem of record\b|\bas recorded in\b|\bdocs/fitness\b|"
    r"\bstanding instruction\b)",
    re.I,
)
AGENT_INTERNAL = re.compile(
    r"(\bepisodic\b|\breflect (in|on) (your )?memory\b|"
    r"\bstore the lesson in your\b|\badd to your memory\b|"
    r"\bdo not write (an )?ADR)",
    re.I,
)
DONE_DEF = re.compile(
    r"(done when|success when|pass when|definition of done|"
    r"the check (is|can fail)|pytest passes|verify exits 0)",
    re.I,
)
UNCERTAINTY_MARK = re.compile(
    r"(i('m| am) not sure|confidence:|uncertain|probably|"
    r"\bmaybe we\b|\blow confidence\b)",
    re.I,
)
DECOMPOSE = re.compile(
    r"((first[,:]|then[,:]|stage \d+|step \d+:).{0,40}(then|next|after that)|\b1\.\s.+\b2\.\s)",
    re.I | re.S,
)
NEGATIVE_EX = re.compile(
    r"(not like|counter-?example|anti-pattern|must not look like|"
    r"negative example)",
    re.I,
)
POSITIVE_EX = re.compile(
    r"(worked example|for example:|few-shot|positive example|"
    r"here is a worked example)",
    re.I,
)
ASSUMPTIONS = re.compile(
    r"(surface (your )?assumptions|what are you assuming|"
    r"list (your |the )assumptions)",
    re.I,
)
RATIONALE = re.compile(
    r"(write the why|record why|rationale (in|to)|"
    r"put the reason in (the )?(adr|record|facts))",
    re.I,
)
SCOPE_LIMIT = re.compile(
    r"(out of scope|non-goal|do not (also )?build|only this (file|path|artifact)|"
    r"do not propose the design yet)",
    re.I,
)
TOOL_AUTH = re.compile(
    r"(you may (run|use|call)|authorized to|allowed tools|"
    r"you may not (run|use|call))",
    re.I,
)
FORMAT_SCHEMA = re.compile(
    r"(\bJSONL\b|\bschema\b|output must be|format:|"
    r"one UTF-8|\.jsonl\b)",
    re.I,
)
ROLE = re.compile(r"(\byou are a\b|\bact as\b|\bpersona\b)", re.I)
ITERATE = re.compile(
    r"(\btry again\b|\brefine\b|\banother pass\b|\biterate\b)",
    re.I,
)
HANDOFF = re.compile(
    r"(stop when|hand off|terminate when|end the (turn|session) when)",
    re.I,
)
CORRECTION = re.compile(
    r"(you misunderstood|that'?s not what I meant|correction:|"
    r"that is not what I meant)",
    re.I,
)
META = re.compile(
    r"(\bmeta:|\bchange (the )?process\b|\bhow we work\b|"
    r"\bprocess request\b)",
    re.I,
)

UNIVERSAL_RULES: tuple[tuple[int, re.Pattern[str]], ...] = (
    (9, DONE_DEF),
    (10, UNCERTAINTY_MARK),
    (11, DECOMPOSE),
    (12, NEGATIVE_EX),
    (13, POSITIVE_EX),
    (14, ASSUMPTIONS),
    (15, RATIONALE),
    (16, SCOPE_LIMIT),
    (17, TOOL_AUTH),
    (18, FORMAT_SCHEMA),
    (19, ROLE),
    (20, ITERATE),
    (21, HANDOFF),
    (22, CORRECTION),
    (23, META),
)


def empty_counts() -> dict[str, int]:
    """Return a zeroed 23-signal count vector keyed by decimal id strings."""
    return {str(i): 0 for i in SIGNAL_IDS}


def excerpt(text: str, match: re.Match[str] | None, fallback: str) -> str:
    """Return a contiguous substring of text around a match, capped in length."""
    if not text:
        return fallback[:EXCERPT_LIMIT]
    if match is None:
        clip = text.strip()[:EXCERPT_LIMIT]
        return clip
    start = max(0, match.start() - 40)
    end = min(len(text), match.end() + 80)
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    while end < len(text) and not text[end].isspace():
        end += 1
    clip = text[start:end].strip()
    if len(clip) > EXCERPT_LIMIT:
        clip = clip[:EXCERPT_LIMIT].rstrip()
    return clip


def is_question(text: str) -> bool:
    """Return True when the human turn asks a question."""
    return bool(QUESTION_MARK.search(text) or QUESTION_OPEN.search(text))


def load_session(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Load an ADR 0007 JSONL extract into a session header and turn list."""
    header: dict[str, Any] = {}
    turns: list[dict[str, Any]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        row = json.loads(raw)
        kind = row.get("record")
        if kind == "session":
            header = row
        elif kind == "turn":
            turns.append(row)
    return header, turns


def human_turns(turns: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pair each human turn with the following model text, when present."""
    paired: list[dict[str, Any]] = []
    for index, turn in enumerate(turns):
        if turn.get("role") != "human":
            continue
        text = (turn.get("text") or "").strip()
        if not text:
            continue
        model_text = ""
        for later in turns[index + 1 :]:
            if later.get("role") == "human":
                break
            if later.get("role") == "model" and later.get("text"):
                model_text = later["text"]
                break
        paired.append(
            {
                "turn_id": turn.get("turn_id") or "",
                "text": text,
                "model_text": model_text,
            }
        )
    return paired


def detect_turn(text: str, turn_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Score one human turn. Certain hits increment counts; uncertain hits do not."""
    certain: list[dict[str, Any]] = []
    uncertain: list[dict[str, Any]] = []

    sol = SOLUTION_SHAPE.search(text)
    asked = is_question(text)
    if asked and sol:
        quote = excerpt(text, sol, text)
        uncertain.append(
            {
                "record": "uncertain",
                "signal_id": 1,
                "candidate_signal_ids": [1, 2],
                "turn_id": turn_id,
                "quote": quote,
                "reason": "question contains solution-shape; leaking probe vs spec",
            }
        )
        uncertain.append(
            {
                "record": "uncertain",
                "signal_id": 2,
                "candidate_signal_ids": [1, 2],
                "turn_id": turn_id,
                "quote": quote,
                "reason": "question contains solution-shape; leaking probe vs spec",
            }
        )
    elif sol:
        certain.append(
            {
                "record": "occurrence",
                "signal_id": 1,
                "turn_id": turn_id,
                "quote": excerpt(text, sol, text),
                "uncertain": False,
            }
        )
    elif asked:
        certain.append(
            {
                "record": "occurrence",
                "signal_id": 2,
                "turn_id": turn_id,
                "quote": excerpt(text, QUESTION_MARK.search(text) or QUESTION_OPEN.search(text), text),
                "uncertain": False,
            }
        )

    prior = PRIOR_RECORD.search(text)
    internal = AGENT_INTERNAL.search(text)
    if prior and internal:
        quote = excerpt(text, prior, text)
        uncertain.append(
            {
                "record": "uncertain",
                "signal_id": 7,
                "candidate_signal_ids": [7, 8],
                "turn_id": turn_id,
                "quote": quote,
                "reason": "shared record and agent-internal store both requested",
            }
        )
        uncertain.append(
            {
                "record": "uncertain",
                "signal_id": 8,
                "candidate_signal_ids": [7, 8],
                "turn_id": turn_id,
                "quote": quote,
                "reason": "shared record and agent-internal store both requested",
            }
        )
    elif prior:
        certain.append(
            {
                "record": "occurrence",
                "signal_id": 7,
                "turn_id": turn_id,
                "quote": excerpt(text, prior, text),
                "uncertain": False,
            }
        )
    elif internal:
        certain.append(
            {
                "record": "occurrence",
                "signal_id": 8,
                "turn_id": turn_id,
                "quote": excerpt(text, internal, text),
                "uncertain": False,
            }
        )

    extra_disc: tuple[tuple[int, re.Pattern[str]], ...] = (
        (3, FACT_ADDED),
        (4, RULE_STATED),
        (5, GAP_FILLED),
        (6, PREEMPTED),
    )
    for signal_id, pattern in extra_disc:
        match = pattern.search(text)
        if match:
            certain.append(
                {
                    "record": "occurrence",
                    "signal_id": signal_id,
                    "turn_id": turn_id,
                    "quote": excerpt(text, match, text),
                    "uncertain": False,
                }
            )

    for signal_id, pattern in UNIVERSAL_RULES:
        match = pattern.search(text)
        if match:
            certain.append(
                {
                    "record": "occurrence",
                    "signal_id": signal_id,
                    "turn_id": turn_id,
                    "quote": excerpt(text, match, text),
                    "uncertain": False,
                }
            )
    return certain, uncertain


def count_signals(extract: Path) -> dict[str, Any]:
    """Read one JSONL extract and emit the 23-signal vector plus excerpts."""
    header, turns = load_session(extract)
    counts = empty_counts()
    occurrences: list[dict[str, Any]] = []
    uncertain: list[dict[str, Any]] = []
    scored = 0
    discarded = 0
    for turn in human_turns(turns):
        certain, flags = detect_turn(turn["text"], turn["turn_id"])
        if not certain and not flags:
            discarded += 1
            continue
        scored += 1
        for hit in certain:
            counts[str(hit["signal_id"])] += 1
            occurrences.append(hit)
        uncertain.extend(flags)
    session_id = header.get("session_id") or extract.stem
    agent = header.get("agent") or ""
    summary = {
        "record": "signal-summary",
        "engine": ENGINE,
        "session_id": session_id,
        "agent": agent,
        "counts": counts,
        "human_turns_scored": scored,
        "human_turns_discarded": discarded,
    }
    return {
        "summary": summary,
        "occurrences": occurrences,
        "uncertain": uncertain,
        "header": header,
        "extract": str(extract),
    }


def signal_lines(report: dict[str, Any]) -> list[str]:
    """Serialize a count report to JSONL lines."""
    rows = [report["summary"], *report["occurrences"], *report["uncertain"]]
    return [json.dumps(row, ensure_ascii=False) for row in rows]


def check_signal_file(extract: Path, signals: Path) -> list[str]:
    """Return problems when excerpts are missing from the extract or ids are unknown."""
    source_chunks: list[str] = []
    for raw in extract.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        row = json.loads(raw)
        if row.get("text"):
            source_chunks.append(row["text"])
    source = "\n".join(source_chunks)
    problems: list[str] = []
    saw_summary = False
    for number, raw in enumerate(signals.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        kind = row.get("record")
        if kind == "signal-summary":
            saw_summary = True
            counts = row.get("counts") or {}
            if set(counts.keys()) != {str(i) for i in SIGNAL_IDS}:
                problems.append(f"line {number}: counts must include signals 1-23")
            continue
        if kind not in {"occurrence", "uncertain"}:
            problems.append(f"line {number}: unknown record {kind}")
            continue
        signal_id = row.get("signal_id")
        if signal_id not in SIGNAL_IDS:
            problems.append(f"line {number}: unknown signal {signal_id}")
        quote = row.get("quote") or ""
        if not quote or quote not in source:
            problems.append(f"line {number}: quote is not in the extract")
        if kind == "occurrence" and row.get("uncertain"):
            problems.append(f"line {number}: occurrence must not be uncertain")
    if not saw_summary:
        problems.append("missing signal-summary line")
    return problems


def load_signal_counts(signals: Path) -> dict[str, int] | None:
    """Return the 23-signal count vector from a session-signals JSONL, or None."""
    for raw in signals.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        row = json.loads(raw)
        if row.get("record") == "signal-summary":
            counts = row.get("counts")
            if isinstance(counts, dict):
                return {str(key): int(value) for key, value in counts.items()}
            return None
    return None


def classify_style(counts: dict[str, int] | dict[int, int]) -> dict[str, Any]:
    """Map discriminating counts onto ADR 0011 groupings."""
    def n(signal_id: int) -> int:
        if str(signal_id) in counts:
            return int(counts[str(signal_id)])
        return int(counts.get(signal_id, 0))

    scores = {
        STYLE_HFL: n(1),
        STYLE_AIA: n(8),
        STYLE_COLLAB: n(2) + n(3) + n(4) + n(5) + n(6) + n(7),
    }
    total = sum(scores.values())
    if total == 0:
        return {
            "record": "style",
            "engine": ENGINE,
            "primary": STYLE_UNDETERMINED,
            "confidence": 0.0,
            "mixed": False,
            "scores": scores,
            "rationale": "No discriminating signals; style is undetermined.",
        }
    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    primary, top = ranked[0]
    second = ranked[1][1]
    margin = top - second
    mixed = second > 0 and margin <= 1
    confidence = round(margin / total, 3)
    if mixed:
        confidence = min(confidence, 0.45)
    elif second == 0:
        confidence = min(1.0, round(0.5 + 0.1 * top, 3))
    return {
        "record": "style",
        "engine": ENGINE,
        "primary": primary,
        "confidence": confidence,
        "mixed": mixed,
        "scores": scores,
        "rationale": (
            f"Discriminating scores HFL={scores[STYLE_HFL]} "
            f"AIA={scores[STYLE_AIA]} COLLAB={scores[STYLE_COLLAB]} "
            f"(total {total})."
        ),
    }


def _read_json(path: Path) -> dict[str, Any]:
    """Load a JSON object. Empty dict when the file is missing or invalid."""
    if not path.is_file():
        return {}
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return loaded if isinstance(loaded, dict) else {}


def _accepted_adr_ids(repo: Path) -> list[str]:
    """Parse Accepted ADR ids from adrs/README.md."""
    index = repo / "adrs" / "README.md"
    if not index.is_file():
        return []
    found: list[str] = []
    for line in index.read_text(encoding="utf-8").splitlines():
        match = re.match(r"\| \[(\d{4})\]\([^)]+\) \| Accepted \|", line)
        if match:
            found.append(match.group(1))
    return found


def _check(check_id: str, met: bool, evidence: str, required_for: str) -> dict[str, Any]:
    """Build one prerequisite row."""
    return {
        "id": check_id,
        "met": met,
        "evidence": evidence,
        "required_for": required_for,
    }


def prerequisite_checks(repo: Path) -> dict[str, list[dict[str, Any]]]:
    """Inspect the checkout for per-style success prerequisites."""
    packet = _read_json(repo / ".nlc" / "interview-packet.json")
    facts = _read_json(repo / "knowledge" / "facts.json")
    fact_rows = facts.get("facts") if isinstance(facts.get("facts"), list) else []
    accepted = _accepted_adr_ids(repo)
    fitness = repo / "docs" / "fitness-indicators.md"
    fitness_notes = list((repo / "docs" / "fitness").glob("P*.md")) + list(
        (repo / "docs" / "fitness").glob("F*.md")
    )
    goals = packet.get("goals") if isinstance(packet.get("goals"), list) else []
    domains = (
        packet.get("knowledge_domains")
        if isinstance(packet.get("knowledge_domains"), list)
        else []
    )
    shared_oracle = (repo / "tools" / "test_pipeline.py").is_file()
    hfl = [
        _check(
            "test-oracle",
            shared_oracle,
            "tools/test_pipeline.py present" if shared_oracle else "missing tools/test_pipeline.py",
            STYLE_HFL,
        ),
        _check(
            "fail-able-check",
            fitness.is_file() and "could be false" in fitness.read_text(encoding="utf-8"),
            "P02 fail-able check is in docs/fitness-indicators.md"
            if fitness.is_file()
            else "missing fitness index",
            STYLE_HFL,
        ),
        _check(
            "spec-notes",
            len(fitness_notes) > 0,
            f"{len(fitness_notes)} fitness notes under docs/fitness/",
            STYLE_HFL,
        ),
        _check(
            "session-contract",
            (repo / "adrs" / "0007-normalized-session-log.md").is_file(),
            "ADR 0007 session JSONL contract is present",
            STYLE_HFL,
        ),
    ]
    aia = [
        _check(
            "named-goals",
            len(goals) > 0,
            f"{len(goals)} goals in interview packet" if goals else "interview packet has no goals",
            STYLE_AIA,
        ),
        _check(
            "success-signal",
            (repo / "adrs" / "0008-fitness-ladder.md").is_file(),
            "ADR 0008 rung is the success signal",
            STYLE_AIA,
        ),
        _check(
            "observations-contract",
            (repo / "adrs" / "0010-fitness-evidence-and-new-factors.md").is_file(),
            "ADR 0010 lets observations stay off the rung",
            STYLE_AIA,
        ),
        _check(
            "interview-bind-ready",
            bool(packet.get("bind_ready")),
            "interview packet bind_ready is true"
            if packet.get("bind_ready")
            else "interview packet is not bind-ready",
            STYLE_AIA,
        ),
    ]
    collab = [
        _check(
            "accepted-adrs",
            len(accepted) > 0,
            f"Accepted ADRs: {', '.join(accepted)}" if accepted else "no Accepted ADRs in the index",
            STYLE_COLLAB,
        ),
        _check(
            "knowledge-facts-file",
            (repo / "knowledge" / "facts.json").is_file(),
            "knowledge/facts.json exists"
            if (repo / "knowledge" / "facts.json").is_file()
            else "missing knowledge/facts.json",
            STYLE_COLLAB,
        ),
        _check(
            "knowledge-facts-populated",
            len(fact_rows) > 0,
            f"{len(fact_rows)} facts stored" if fact_rows else "knowledge/facts.json has an empty facts list",
            STYLE_COLLAB,
        ),
        _check(
            "knowledge-domain-named",
            len(domains) > 0,
            f"domains: {', '.join(str(item) for item in domains)}"
            if domains
            else "interview packet names no knowledge domain",
            STYLE_COLLAB,
        ),
        _check(
            "prof-definition",
            (repo / "docs" / "prof-and-signal-set.md").is_file(),
            "PROF definition is on disk",
            STYLE_COLLAB,
        ),
        _check(
            "fitness-index",
            fitness.is_file(),
            "docs/fitness-indicators.md present" if fitness.is_file() else "missing fitness index",
            STYLE_COLLAB,
        ),
        _check(
            "test-oracle",
            shared_oracle,
            "tools/test_pipeline.py present" if shared_oracle else "missing tools/test_pipeline.py",
            STYLE_COLLAB,
        ),
        _check(
            "session-contract",
            (repo / "adrs" / "0007-normalized-session-log.md").is_file(),
            "ADR 0007 session JSONL contract is present",
            STYLE_COLLAB,
        ),
        _check(
            "adopted-rules-file",
            (repo / "rules" / "adopted.json").is_file(),
            "rules/adopted.json exists",
            STYLE_COLLAB,
        ),
        _check(
            "interview-bind-ready",
            bool(packet.get("bind_ready")),
            "interview packet bind_ready is true"
            if packet.get("bind_ready")
            else "interview packet is not bind-ready",
            STYLE_COLLAB,
        ),
    ]
    return {STYLE_HFL: hfl, STYLE_AIA: aia, STYLE_COLLAB: collab}


def check_prerequisites(style: str, repo: Path) -> dict[str, Any]:
    """Report met/unmet prerequisites for one style against the current repo."""
    table = prerequisite_checks(repo)
    if style == STYLE_UNDETERMINED:
        checks: list[dict[str, Any]] = []
        met = True
        evidence = "No style to check; prerequisites are skipped."
    else:
        checks = table.get(style, [])
        met = all(row["met"] for row in checks) if checks else False
        missing = [row["id"] for row in checks if not row["met"]]
        evidence = "all checks met" if not missing else "unmet: " + ", ".join(missing)
    return {
        "record": "prerequisites",
        "engine": ENGINE,
        "style": style,
        "met": met,
        "evidence": evidence,
        "checks": checks,
    }


def _quality_actions(style: str, counts: dict[str, int], start: int) -> list[dict[str, Any]]:
    """Emit within-style improvements for missing universal or structural signals."""
    def n(signal_id: int) -> int:
        return int(counts.get(str(signal_id), 0))

    gaps: list[tuple[int, str]] = []
    if n(9) == 0:
        gaps.append((9, "State a testable definition of done that a command can fail."))
    if n(16) == 0:
        gaps.append((16, "Name a scope limit or non-goal."))
    if style == STYLE_COLLAB:
        if n(2) == 0:
            gaps.append((2, "Ask a non-leaking probe instead of supplying the solution shape."))
        if n(7) == 0:
            gaps.append((7, "Point at the system of record instead of restating it."))
        if n(3) == 0 and n(4) == 0:
            gaps.append((4, "State a binding rule or a new fact when a gap appears."))
    if style == STYLE_HFL:
        if n(12) == 0 and n(13) == 0:
            gaps.append((13, "Supply a worked example or a counter-example that matches the spec."))
        if n(18) == 0:
            gaps.append((18, "Pin the output format or schema."))
    if style == STYLE_AIA:
        if n(8) == 0:
            gaps.append((8, "Ask the agent to store the lesson in its own memory, not only in chat."))
        if n(9) == 0:
            gaps.append((9, "Give the agent a success signal it can self-check."))
    actions: list[dict[str, Any]] = []
    priority = start
    for signal_id, action in gaps:
        actions.append(
            {
                "priority": priority,
                "kind": "improve",
                "signal_id": signal_id,
                "action": action,
                "rationale": f"Signal {signal_id} ({SIGNAL_NAMES[signal_id]}) is absent.",
                "style": style,
            }
        )
        priority += 1
    return actions


def recommend(
    style_report: dict[str, Any],
    prereq_report: dict[str, Any],
    counts: dict[str, int],
    all_prereqs: dict[str, list[dict[str, Any]]] | None = None,
) -> list[dict[str, Any]]:
    """Prioritize supply-prereq, improve-within-style, or switch-style actions."""
    actions: list[dict[str, Any]] = []
    style = style_report.get("primary") or STYLE_UNDETERMINED
    confidence = float(style_report.get("confidence") or 0.0)
    priority = 1
    for row in prereq_report.get("checks") or []:
        if row.get("met"):
            continue
        actions.append(
            {
                "priority": priority,
                "kind": "supply-prereq",
                "action": f"Supply missing prerequisite: {row['id']}",
                "rationale": row.get("evidence") or "",
                "style": style,
                "check_id": row["id"],
            }
        )
        priority += 1
    if confidence < 0.5:
        actions.append(
            {
                "priority": priority,
                "kind": "improve",
                "action": "Collect more discriminating moves before locking a style.",
                "rationale": f"Confidence {confidence} is below 0.5.",
                "style": style,
            }
        )
        priority += 1
    actions.extend(_quality_actions(style, counts, priority))
    priority = max([item["priority"] for item in actions], default=0) + 1

    def n(signal_id: int) -> int:
        return int(counts.get(str(signal_id), 0))

    table = all_prereqs or {}
    collab_ready = bool(table.get(STYLE_COLLAB)) and all(
        row["met"] for row in table.get(STYLE_COLLAB, [])
    )
    hfl_ready = bool(table.get(STYLE_HFL)) and all(row["met"] for row in table.get(STYLE_HFL, []))
    collab_structural = n(2) + n(5) + n(7)

    if style == STYLE_HFL and n(1) >= 1 and collab_structural == 0:
        if collab_ready:
            actions.append(
                {
                    "priority": priority,
                    "kind": "switch",
                    "action": f"Consider switching from {STYLE_HFL} to {STYLE_COLLAB}.",
                    "rationale": (
                        "Solution-shape is present and collaborative structural signals are absent. "
                        "Domain-heavy work gains leverage from probes and a shared record."
                    ),
                    "from_style": STYLE_HFL,
                    "to_style": STYLE_COLLAB,
                }
            )
        else:
            actions.append(
                {
                    "priority": priority,
                    "kind": "supply-prereq",
                    "action": "Do not switch to collaborative until its prerequisites exist.",
                    "rationale": "Collaborative grouping needs a populated system of record first.",
                    "to_style": STYLE_COLLAB,
                }
            )
        priority += 1
    if style == STYLE_COLLAB and n(1) >= 1 and n(2) == 0:
        actions.append(
            {
                "priority": priority,
                "kind": "improve",
                "action": "Stop leaking the solution shape into probes.",
                "rationale": "Signal 1 fired without a non-leaking probe; that is front-loading inside a collaborative attempt.",
                "style": STYLE_COLLAB,
            }
        )
        priority += 1
        if hfl_ready:
            actions.append(
                {
                    "priority": priority,
                    "kind": "switch",
                    "action": f"If speed and existing tests dominate, switch to {STYLE_HFL}.",
                    "rationale": "House of Quality ranking flips only under speed-first weights with strong tests.",
                    "from_style": STYLE_COLLAB,
                    "to_style": STYLE_HFL,
                }
            )
            priority += 1
    if style == STYLE_AIA and n(7) == 0:
        if collab_ready:
            actions.append(
                {
                    "priority": priority,
                    "kind": "switch",
                    "action": f"Move lessons into the shared record ({STYLE_COLLAB}) instead of only agent memory.",
                    "rationale": "Agent-internal accumulation does not compound for the next person.",
                    "from_style": STYLE_AIA,
                    "to_style": STYLE_COLLAB,
                }
            )
        else:
            actions.append(
                {
                    "priority": priority,
                    "kind": "supply-prereq",
                    "action": "Create the shared record before asking the agent to stop using only its memory.",
                    "rationale": "Switching to collaborative with no ADRs or knowledge domain drops the ground of truth.",
                    "to_style": STYLE_COLLAB,
                }
            )
    actions.sort(key=lambda item: item["priority"])
    return actions


def _clip_quote(text: str, limit: int = 140) -> str:
    """Collapse whitespace and cap quote length for a human summary."""
    clipped = " ".join((text or "").split())
    if len(clipped) > limit:
        return clipped[: limit - 3] + "..."
    return clipped


def leaking_signal_ids(primary: str) -> set[int]:
    """Signal ids that fight the detected style when they fire as certain hits."""
    if primary == STYLE_COLLAB:
        return {1, 8}
    if primary == STYLE_HFL:
        return {8}
    if primary == STYLE_AIA:
        return {1}
    return set()


def build_audit(report: dict[str, Any]) -> dict[str, Any]:
    """Split present-unhelpful moves from absent recommended moves.

    Present-unhelpful is a leaking or uncertain hit already in the extract.
    Absent is an improve recommendation whose signal_id did not fire.
    This is the same split the recommender uses; the CLI must not collapse them.
    """
    primary = (report.get("style") or {}).get("primary") or STYLE_UNDETERMINED
    want = leaking_signal_ids(primary)
    unhelpful: list[dict[str, Any]] = []
    seen: set[int] = set()
    for row in report.get("uncertain") or []:
        sid = int(row.get("signal_id") or 0)
        unhelpful.append(
            {
                "kind": "uncertain",
                "signal_id": sid,
                "name": SIGNAL_NAMES.get(sid, str(sid)),
                "turn_id": row.get("turn_id"),
                "quote": row.get("quote") or "",
            }
        )
        seen.add(sid)
    for hit in report.get("occurrences") or []:
        sid = int(hit.get("signal_id") or 0)
        if sid in want and sid not in seen:
            seen.add(sid)
            unhelpful.append(
                {
                    "kind": "present",
                    "signal_id": sid,
                    "name": SIGNAL_NAMES.get(sid, str(sid)),
                    "turn_id": hit.get("turn_id"),
                    "quote": hit.get("quote") or "",
                }
            )
    absent: list[dict[str, Any]] = []
    for rec in report.get("recommendations") or []:
        if rec.get("kind") != "improve":
            continue
        sid = rec.get("signal_id")
        if not sid:
            continue
        absent.append(
            {
                "signal_id": int(sid),
                "name": SIGNAL_NAMES.get(int(sid), str(sid)),
                "action": rec.get("action") or "",
                "rationale": rec.get("rationale") or "",
            }
        )
    unmet = [row for row in (report.get("prerequisites") or {}).get("checks") or [] if not row.get("met")]
    recs = report.get("recommendations") or []
    first = recs[0] if recs else None
    return {
        "unhelpful": unhelpful,
        "absent": absent,
        "unmet_prereqs": unmet,
        "first_recommendation": first,
    }


def build_gcar(report: dict[str, Any]) -> dict[str, list[str]]:
    """Name gaps, constraints, assumptions, and residuals for this evaluation."""
    audit = report.get("audit") or {}
    gaps: list[str] = []
    for row in audit.get("unmet_prereqs") or []:
        gaps.append(f"unmet prerequisite {row.get('id')}: {row.get('evidence')}")
    for row in audit.get("unhelpful") or []:
        gaps.append(f"{row.get('kind')} signal {row.get('signal_id')} ({row.get('name')})")
    for row in audit.get("absent") or []:
        gaps.append(f"absent signal {row.get('signal_id')} ({row.get('name')})")
    return {
        "gaps": gaps,
        "constraints": [
            "Advice only (ADR 0002): do not edit logs, ADRs, facts, or standing instructions.",
            "The subject is the human's prompting (ADR 0001); model text is context.",
            "Style counts do not move the ADR 0008 fitness rung (ADR 0012).",
            "classify-style opens the count vector, not the extract (ADR 0013).",
            "Prerequisite checks inspect prereq_root (this product checkout, ADR 0014), not the session's originating project.",
        ],
        "assumptions": [
            "Default recommendation weights are domain-heavy, not speed-first (ADR 0015).",
            "An empty knowledge/facts.json facts list is an unmet collaborative prerequisite.",
            "Uncertain collisions do not increment the count vector.",
            "A switch is allowed only into a style whose required artifacts are met.",
        ],
        "residuals": [
            "Concrete replacement prompts are written by the uyp skill, not by this engine.",
            "Fitness-rung automation remains analyze-sessions plus tools/rung.py; this path does not score the rung.",
        ],
    }


def format_audit(report: dict[str, Any]) -> str:
    """Render the human summary uyp prints. Same distinctions as recommend()."""
    style = report.get("style") or {}
    prereqs = report.get("prerequisites") or {}
    audit = report.get("audit") or build_audit(report)
    primary = style.get("primary") or STYLE_UNDETERMINED
    confidence = style.get("confidence")
    lines = [
        f"Session: {report.get('extract')}",
        f"Style:   {primary} (confidence {confidence})",
    ]
    root = report.get("prereq_root") or ""
    if prereqs.get("met"):
        lines.append(f"Prerequisites: all met (root {root})")
    else:
        missing = [row.get("id") for row in audit.get("unmet_prereqs") or []]
        lines.append(f"Prerequisites: unmet {', '.join(str(item) for item in missing) or prereqs.get('evidence')} (root {root})")
    lines.append("Unhelpful (present moves that fight the style):")
    unhelpful = audit.get("unhelpful") or []
    if unhelpful:
        for row in unhelpful[:6]:
            label = "Uncertain " if row.get("kind") == "uncertain" else ""
            quote = _clip_quote(str(row.get("quote") or ""))
            extra = f" — {quote}" if quote else ""
            lines.append(f"  - {label}{row.get('name')}{extra}")
    else:
        lines.append("  none detected in the extract")
    lines.append("Absent (recommended moves not in the extract):")
    absent = audit.get("absent") or []
    if absent:
        for row in absent[:6]:
            lines.append(f"  - Signal {row.get('signal_id')} ({row.get('name')}): {row.get('action')}")
    else:
        lines.append("  none")
    lines.append("First recommendation:")
    first = audit.get("first_recommendation")
    if first:
        lines.append(f"  [{first.get('kind')}] {first.get('action')}")
        if first.get("rationale"):
            lines.append(f"  why: {first.get('rationale')}")
    else:
        lines.append("  none")
    lines.append("Concrete rewrites: load the uyp skill. This command does not edit the session.")
    return "\n".join(lines)


def evaluate(extract: Path, repo: Path) -> dict[str, Any]:
    """Run count → classify → prereqs → recommend on one extract."""
    counted = count_signals(extract)
    style = classify_style(counted["summary"]["counts"])
    all_prereqs = prerequisite_checks(repo)
    prereqs = check_prerequisites(style["primary"], repo)
    recs = recommend(style, prereqs, counted["summary"]["counts"], all_prereqs)
    report: dict[str, Any] = {
        "engine": ENGINE,
        "extract": str(extract),
        "prereq_root": str(repo),
        "counts": counted["summary"]["counts"],
        "summary": counted["summary"],
        "occurrences": counted["occurrences"],
        "uncertain": counted["uncertain"],
        "style": style,
        "prerequisites": prereqs,
        "all_prerequisites": all_prereqs,
        "recommendations": recs,
    }
    report["audit"] = build_audit(report)
    report["gcar"] = build_gcar(report)
    return report


def write_evaluation(report: dict[str, Any], root: Path, stem: str) -> dict[str, Path]:
    """Write sidecar JSONL files for one evaluated session."""
    written: dict[str, Path] = {}
    mapping = {
        "session-signals": signal_lines(
            {
                "summary": report["summary"],
                "occurrences": report["occurrences"],
                "uncertain": report["uncertain"],
            }
        ),
        "session-style": [json.dumps(report["style"], ensure_ascii=False)],
        "session-prereqs": [json.dumps(report["prerequisites"], ensure_ascii=False)],
        "session-recommendations": [
            json.dumps({"record": "recommendations", "engine": ENGINE, "actions": report["recommendations"]}, ensure_ascii=False)
        ],
    }
    for folder, lines in mapping.items():
        dest_dir = root / folder
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{stem}.jsonl"
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written[folder] = dest
    return written


def agreement(labeled: list[dict[str, Any]], repo: Path | None = None) -> dict[str, Any]:
    """Score primary-style agreement on labeled extracts. Bar is AGREEMENT_BAR."""
    if not labeled:
        return {"total": 0, "matched": 0, "rate": 0.0, "pass": False, "rows": []}
    matched = 0
    rows: list[dict[str, Any]] = []
    for item in labeled:
        path = Path(item["path"])
        expected = item["style"]
        counted = count_signals(path)
        style = classify_style(counted["summary"]["counts"])
        ok = style["primary"] == expected
        if ok:
            matched += 1
        rows.append(
            {
                "path": str(path),
                "expected": expected,
                "actual": style["primary"],
                "confidence": style["confidence"],
                "match": ok,
            }
        )
    total = len(labeled)
    rate = matched / total
    return {
        "total": total,
        "matched": matched,
        "rate": rate,
        "pass": rate >= AGREEMENT_BAR,
        "bar": AGREEMENT_BAR,
        "rows": rows,
        "repo": str(repo) if repo else None,
    }
