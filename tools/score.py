#!/usr/bin/env python3
"""Score one analyzed session from its evidence file. ADR 0008.

Judgment is not done here. The analysis stage (analyze-sessions) writes
session-evidence/<agent>--<id>.jsonl, one line per observed case:
indicator_id, rung, result (good|bad), turn_id, quote.

This module turns those cases into the rung:

- A human prompt passes a rung only when every case on that rung in that
  prompt is good. The prompt is the turn_id of the case.
- Per rung: n = prompts that had a case on that rung, k = prompts that
  passed it, rate = k/n, strength = Wilson 95% lower bound.
- Headline = highest rung at or above 80% rate and 50% strength, with every
  lower occupied rung clearing both, in a contiguous block from rung 1
  (tools/rung.py).
- One id that changes jobs is several series. A series starts at a new
  finished condition that does not continue the previous one. The analysis
  marks each case with "series" (default "1") and lists the series in
  session-series/<agent>--<id>.jsonl, one line per series:
  {"series": "1", "start_turn_id": "...", "outcome": "...", "finished": true}.
  Each series is scored on its own. Series are not averaged.

The critique (session-critiques/<agent>--<id>.md) reads the evidence file.
Summary and rung on top. Advice only. No area score and no composite.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from rung import headline  # noqa: E402

RATE_LINE = 0.8
STRENGTH_LINE = 0.5


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def human_turn_ids(extract: Path) -> list[str]:
    """Human turn ids in log order."""
    ids = []
    for row in read_jsonl(extract):
        if row.get("record") == "turn" and row.get("role") == "human":
            ids.append(str(row.get("turn_id")))
    return ids


def human_prompt_count(extract: Path) -> int:
    """A human prompt is one human turn. The count is not a score."""
    return len(human_turn_ids(extract))


def turn_order(extract: Path) -> dict[str, int]:
    order = {}
    for index, row in enumerate(read_jsonl(extract)):
        if row.get("record") == "turn" and row.get("turn_id") is not None:
            order.setdefault(str(row["turn_id"]), index)
    return order


def load_series(path: Path | None) -> list[dict]:
    if path is None or not path.is_file():
        return []
    return read_jsonl(path)


def assign_series(cases: list[dict], series: list[dict], order: dict[str, int] | None) -> "OrderedDict[str, list[dict]]":
    """Group cases by their series field. No series field and no series file: one series.

    The series file gives the order, the start turn, and the outcome. When the
    extract is at hand, every start turn must be in it.
    """
    groups: "OrderedDict[str, list[dict]]" = OrderedDict()
    if series and order is not None:
        for item in series:
            start = str(item.get("start_turn_id"))
            if start not in order:
                raise ValueError(f"series {item.get('series')}: start_turn_id {start} is not in the extract")
    for item in series:
        groups[str(item.get("series"))] = []
    for case in cases:
        name = str(case.get("series", "1"))
        if series and name not in groups:
            raise ValueError(f"case {case.get('indicator_id')}: series {name} is not in the series file")
        groups.setdefault(name, []).append(case)
    if not groups:
        groups["1"] = []
    return groups


def prompt_results(cases: list[dict]) -> list[dict]:
    """One row per (rung, prompt). Good only when every case on that rung in that prompt is good."""
    by_key: "OrderedDict[tuple[int, str], bool]" = OrderedDict()
    for index, case in enumerate(cases):
        rung = int(case["rung"])
        turn = case.get("turn_id")
        key = (rung, str(turn) if turn is not None else f"#case{index}")
        good = case.get("result") == "good"
        by_key[key] = by_key.get(key, True) and good
    return [{"rung": rung, "turn_id": turn, "result": "good" if ok else "bad"} for (rung, turn), ok in by_key.items()]


def score_cases(cases: list[dict]) -> dict:
    return headline(prompt_results(cases))


def score_session(evidence: Path, extract: Path | None = None, series_file: Path | None = None) -> dict:
    cases = read_jsonl(evidence)
    series = load_series(series_file)
    order = turn_order(extract) if extract is not None and extract.is_file() else None
    groups = assign_series(cases, series, order)
    meta = {str(item.get("series")): item for item in series}
    out = []
    for name, group in groups.items():
        score = score_cases(group)
        info = meta.get(name, {})
        out.append(
            {
                "series": name,
                "start_turn_id": info.get("start_turn_id"),
                "outcome": info.get("outcome"),
                "finished": info.get("finished"),
                "headline": score["headline"],
                "rungs": score["rungs"],
                "cases": group,
            }
        )
    return {"series": out}


def pct(value: float) -> str:
    return f"{round(value * 100)}%"


def remediation(indicator: str, root: Path = ROOT) -> str:
    """The plain-language note for a factor, from docs/fitness/<id>.md."""
    note = root / "docs" / "fitness" / f"{indicator}.md"
    if not note.is_file():
        return ""
    paragraphs = [p.strip() for p in note.read_text(encoding="utf-8").split("\n\n") if p.strip()]
    body = [p for p in paragraphs if not p.startswith("#") and not re.match(r"Rung \d+ ", p)]
    return " ".join(body[-1].split()) if body else ""


def rung_line(item: dict) -> str:
    why = []
    if item["rate"] < RATE_LINE:
        why.append("rate under 80%")
    if item["strength"] < STRENGTH_LINE:
        why.append("sample too thin: strength under 50%")
    verdict = "clears" if item["clears"] else "does not clear (" + "; ".join(why) + ")"
    return (
        f"| {item['rung']} | {item['total']} | {item['good']} | {pct(item['rate'])} | "
        f"{pct(item['strength'])} | {verdict} |"
    )


def critique(stem: str, scored: dict, prompts: int | None, root: Path = ROOT) -> str:
    lines = [f"# Critique: {stem}", "", "## Summary", ""]
    multi = len(scored["series"]) > 1
    for item in scored["series"]:
        label = f"Series {item['series']}: " if multi else ""
        lines.append(f"- {label}Headline rung: {item['headline']}")
    if prompts is not None:
        lines.append(f"- Human prompts in the session: {prompts}. The count is not a score.")
    if multi:
        lines.append("- This id holds more than one job. Each series is scored on its own. The rungs are not averaged.")
    lines.append("- Advice only. Nothing here changes the session, the repo, or standing instructions.")
    lines.append("")
    for item in scored["series"]:
        title = f"## Series {item['series']}" if multi else "## Rungs"
        lines.extend([title, ""])
        if item.get("start_turn_id"):
            lines.append(f"Starts at turn `{item['start_turn_id']}`.")
            lines.append("")
        outcome = item.get("outcome")
        if outcome and item.get("finished") is not False:
            lines.append(f"Outcome: {outcome}")
        elif outcome:
            lines.append(f"Outcome: {outcome} The session does not show that the work finished, so the work is not finished.")
        else:
            lines.append("Outcome: not named. The outcome cannot be named from the analysis, so the work is not finished.")
        lines.append("")
        lines.append(f"Headline rung: {item['headline']}")
        lines.append("")
        if item["rungs"]:
            lines.append("| Rung | n | k | Pass rate | Strength | Line |")
            lines.append("| --- | --- | --- | --- | --- | --- |")
            for row in item["rungs"]:
                lines.append(rung_line(row))
            lines.append("")
            occupied = sorted({int(c["rung"]) for c in item["cases"]})
            shown = {row["rung"] for row in item["rungs"]}
            hidden = [r for r in occupied if r not in shown]
            if hidden:
                lines.append(
                    "Rungs with cases above the contiguous block from rung 1 are not counted toward the headline: "
                    + ", ".join(str(r) for r in hidden)
                    + "."
                )
                lines.append("")
        else:
            lines.append("No observed cases.")
            lines.append("")
        if not any(row["clears"] for row in item["rungs"]):
            lines.append("No rung clears both lines. A longer session would show more prompts on each rung.")
            lines.append("")
        bad = [c for c in item["cases"] if c.get("result") == "bad"]
        if bad:
            lines.extend(["### What to change", ""])
            seen = set()
            for case in bad:
                indicator = case.get("indicator_id")
                lines.append(f"- {indicator} (rung {case.get('rung')}), turn `{case.get('turn_id')}`: \"{case.get('quote')}\"")
                if indicator not in seen:
                    seen.add(indicator)
                    advice = remediation(str(indicator), root)
                    if advice:
                        lines.append(f"  {advice}")
            lines.append("")
        good = [c for c in item["cases"] if c.get("result") == "good"]
        if good:
            lines.extend(["### What held", ""])
            for case in good:
                lines.append(f"- {case.get('indicator_id')} (rung {case.get('rung')}), turn `{case.get('turn_id')}`: \"{case.get('quote')}\"")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def paths(root: Path, stem: str) -> dict[str, Path]:
    return {
        "extract": root / "session-logs" / f"{stem}.jsonl",
        "evidence": root / "session-evidence" / f"{stem}.jsonl",
        "series": root / "session-series" / f"{stem}.jsonl",
        "critique": root / "session-critiques" / f"{stem}.md",
    }


def write_critique(root: Path, agent: str, session_id: str) -> Path:
    stem = f"{agent}--{session_id}"
    p = paths(root, stem)
    extract = p["extract"] if p["extract"].is_file() else None
    scored = score_session(p["evidence"], extract, p["series"])
    prompts = human_prompt_count(extract) if extract is not None else None
    p["critique"].parent.mkdir(parents=True, exist_ok=True)
    p["critique"].write_text(critique(stem, scored, prompts, root), encoding="utf-8")
    return p["critique"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Score one analyzed session and write its critique")
    parser.add_argument("--agent", required=True)
    parser.add_argument("--id", required=True)
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--json", action="store_true", help="print the scores instead of writing the critique")
    args = parser.parse_args()
    root = Path(args.root)
    stem = f"{args.agent}--{args.id}"
    p = paths(root, stem)
    if not p["evidence"].is_file():
        print(f"missing evidence {p['evidence']}")
        return 1
    try:
        if args.json:
            extract = p["extract"] if p["extract"].is_file() else None
            scored = score_session(p["evidence"], extract, p["series"])
            for item in scored["series"]:
                item.pop("cases")
            print(json.dumps(scored, indent=2))
            return 0
        dest = write_critique(root, args.agent, args.id)
    except ValueError as exc:
        print(str(exc))
        return 1
    print(dest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
