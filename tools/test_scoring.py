#!/usr/bin/env python3
"""Scoring prove fixtures (docs/SCORING-TODO.md, docs/RELEASE-TODO.md). ADR 0008."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import extract_copilot  # noqa: E402
from check_evidence import check  # noqa: E402
from patterns_report import build  # noqa: E402
from run_pipeline import session_list  # noqa: E402
from score import critique, human_prompt_count, prompt_results, score_cases, score_session  # noqa: E402

FIX = ROOT / "fixtures" / "scoring"


def cases(rung: int, good: int, total: int, prefix: str = "h") -> list[dict]:
    """One case per prompt. The first good prompts pass, the rest fail."""
    return [
        {
            "indicator_id": "P01" if rung == 1 else "P02",
            "rung": rung,
            "result": "good" if i < good else "bad",
            "turn_id": f"{prefix}{rung}-{i}",
            "quote": "q",
        }
        for i in range(total)
    ]


def rung_row(score: dict, rung: int) -> dict:
    return next(row for row in score["rungs"] if row["rung"] == rung)


class RungLinesTest(unittest.TestCase):
    def test_one_of_one_is_too_thin(self) -> None:
        score = score_cases(cases(1, 1, 1))
        row = rung_row(score, 1)
        self.assertEqual(row["rate"], 1.0)
        self.assertAlmostEqual(row["strength"], 0.21, places=2)
        self.assertFalse(row["clears"])
        self.assertEqual(score["headline"], 0)

    def test_sixteen_of_sixteen_is_the_headline(self) -> None:
        self.assertEqual(score_cases(cases(1, 16, 16))["headline"], 1)
        below = cases(1, 16, 16) + cases(2, 16, 16) + cases(3, 16, 16)
        score = score_cases(below)
        self.assertEqual(score["headline"], 3)
        for rung in (1, 2, 3):
            self.assertGreaterEqual(rung_row(score, rung)["strength"], 0.8)

    def test_eight_of_ten_is_not_the_headline(self) -> None:
        score = score_cases(cases(1, 16, 16) + cases(2, 8, 10))
        row = rung_row(score, 2)
        self.assertAlmostEqual(row["rate"], 0.8)
        self.assertLess(row["strength"], 0.5)
        self.assertFalse(row["clears"])
        self.assertEqual(score["headline"], 1)
        alone = score_cases(cases(1, 8, 10))
        self.assertEqual(alone["headline"], 0)

    def test_rung_eight_with_two_to_seven_empty(self) -> None:
        score = score_cases(cases(1, 16, 16) + cases(8, 16, 16))
        self.assertEqual(score["headline"], 1)
        self.assertNotIn(8, [row["rung"] for row in score["rungs"]])
        only_high = score_cases(cases(8, 16, 16))
        self.assertEqual(only_high["headline"], 0)

    def test_a_prompt_passes_only_when_every_case_on_that_rung_is_good(self) -> None:
        rows = [
            {"indicator_id": "P03", "rung": 3, "result": "good", "turn_id": "h1", "quote": "a"},
            {"indicator_id": "F07", "rung": 3, "result": "bad", "turn_id": "h1", "quote": "b"},
            {"indicator_id": "P04", "rung": 3, "result": "good", "turn_id": "h2", "quote": "c"},
        ]
        results = prompt_results(rows)
        self.assertEqual(len(results), 2)
        self.assertEqual([r["result"] for r in results], ["bad", "good"])

    def test_many_cases_in_one_prompt_count_once(self) -> None:
        rows = [{"indicator_id": "P01", "rung": 1, "result": "good", "turn_id": "h1", "quote": "q"} for _ in range(16)]
        score = score_cases(rows)
        self.assertEqual(rung_row(score, 1)["total"], 1)
        self.assertEqual(score["headline"], 0)


class FixtureSessionsTest(unittest.TestCase):
    def fixture(self, stem: str) -> tuple[Path, Path, Path]:
        return FIX / f"{stem}.jsonl", FIX / f"{stem}.evidence.jsonl", FIX / f"{stem}.series.jsonl"

    def test_fixture_evidence_quotes_the_extract(self) -> None:
        for stem in ("cursor--question-series", "cursor--question-repeat", "cursor--two-jobs"):
            extract, evidence, _ = self.fixture(stem)
            self.assertEqual(check(extract, evidence), [], stem)

    def test_question_series_passes_p01_and_headline_is_not_zero(self) -> None:
        extract, evidence, series = self.fixture("cursor--question-series")
        scored = score_session(evidence, extract, series)
        self.assertEqual(len(scored["series"]), 1)
        item = scored["series"][0]
        self.assertTrue(all(case["result"] == "good" for case in item["cases"]))
        self.assertNotEqual(item["headline"], 0)
        self.assertEqual(rung_row(item, 1)["rate"], 1.0)
        text = critique("cursor--question-series", scored, human_prompt_count(extract))
        self.assertIn("Headline rung: 1", text)
        self.assertNotIn("too thin", text)

    def test_repeat_in_a_later_session_fails_f20_and_p01_still_passes(self) -> None:
        extract, evidence, series = self.fixture("cursor--question-repeat")
        item = score_session(evidence, extract, series)["series"][0]
        f20 = [c for c in item["cases"] if c["indicator_id"] == "F20"]
        self.assertEqual([c["result"] for c in f20], ["bad"])
        self.assertTrue(all(c["result"] == "good" for c in item["cases"] if c["indicator_id"] == "P01"))
        self.assertEqual(rung_row(item, 1)["rate"], 1.0)
        self.assertEqual(item["headline"], 1)
        text = critique("cursor--question-repeat", {"series": [item]}, human_prompt_count(extract))
        self.assertIn("F20 (rung 8)", text)
        self.assertIn("write the decision down", text)

    def test_one_id_with_two_jobs_is_two_series_not_averaged(self) -> None:
        extract, evidence, series = self.fixture("cursor--two-jobs")
        scored = score_session(evidence, extract, series)
        self.assertEqual([s["series"] for s in scored["series"]], ["1", "2"])
        first, second = scored["series"]
        self.assertEqual(rung_row(first, 1)["rate"], 1.0)
        self.assertAlmostEqual(rung_row(second, 1)["rate"], 0.2)
        self.assertEqual(first["headline"], 1)
        self.assertEqual(second["headline"], 0)
        whole = score_cases(first["cases"] + second["cases"])
        self.assertAlmostEqual(rung_row(whole, 1)["rate"], 0.6)
        text = critique("cursor--two-jobs", scored, human_prompt_count(extract))
        self.assertIn("Series 1: Headline rung: 1", text)
        self.assertIn("Series 2: Headline rung: 0", text)
        self.assertNotIn("60%", text)
        self.assertIn("not finished", text)

    def test_series_start_must_be_in_the_extract(self) -> None:
        extract, evidence, _ = self.fixture("cursor--two-jobs")
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "series.jsonl"
            bad.write_text(json.dumps({"series": "1", "start_turn_id": "nope"}) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                score_session(evidence, extract, bad)

    def test_no_rung_clears_asks_for_a_longer_session(self) -> None:
        text = critique("x", {"series": [{"series": "1", "headline": 0, "rungs": score_cases(cases(1, 1, 1))["rungs"], "cases": cases(1, 1, 1)}]}, 1)
        self.assertIn("No rung clears both lines", text)
        self.assertIn("sample too thin", text)
        self.assertIn("Outcome: not named", text)

    def test_cli_writes_critique_and_report_shows_each_series(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            stem = "cursor--two-jobs"
            for folder, suffix in (("session-logs", ".jsonl"), ("session-evidence", ".evidence.jsonl"), ("session-series", ".series.jsonl")):
                (root / folder).mkdir()
                (root / folder / f"{stem}.jsonl").write_text((FIX / f"{stem}{suffix}").read_text(encoding="utf-8"), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(TOOLS / "score.py"), "--root", str(root), "--agent", "cursor", "--id", "two-jobs"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            text = (root / "session-critiques" / f"{stem}.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# Critique: cursor--two-jobs\n\n## Summary"))
            report = build(root)
            self.assertIn("## cursor--two-jobs, series 1", report)
            self.assertIn("## cursor--two-jobs, series 2", report)
            self.assertNotIn("## cursor--two-jobs\n", report)
            self.assertIn("## cursor--two-jobs, series 1\n\nHeadline rung: 1", report)
            self.assertIn("## cursor--two-jobs, series 2\n\nHeadline rung: 0", report)


class SessionListTest(unittest.TestCase):
    def test_list_prints_id_time_agent_and_human_prompt_count(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "s.jsonl"
            lines = [{"type": "session", "id": "s1", "timestamp": "2026-11-01T00:00:00Z", "cwd": "/w"}]
            for i, role in enumerate(["user", "assistant", "user", "assistant", "user"]):
                lines.append({"type": "message", "id": f"t{i}", "message": {"role": role, "content": [{"type": "text", "text": f"turn {i}"}]}})
            path.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
            broken = Path(tmp) / "broken.json"
            broken.write_text("{not json", encoding="utf-8")
            rows = session_list(
                [
                    {"session_id": "s1", "agent": "omp", "at": "2026-11-01T00:00:00Z", "source": str(path), "kind": "pi"},
                    {"session_id": "b1", "agent": "copilot", "at": None, "source": str(broken), "kind": "copilot"},
                ]
            )
            self.assertEqual(rows[0], {"session_id": "s1", "at": "2026-11-01T00:00:00Z", "agent": "omp", "human_prompts": 3})
            self.assertEqual(rows[1]["human_prompts"], "TODO")


class CopilotTodoTest(unittest.TestCase):
    def store(self, home: Path, session_id: str, requests: list) -> None:
        folder = home / ".config" / "Code" / "User" / "workspaceStorage" / "w1" / "chatSessions"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{session_id}.json").write_text(json.dumps({"sessionId": session_id, "requests": requests}), encoding="utf-8")

    def test_non_empty_requests_is_todo_for_that_id_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.store(home, "busy", [{"message": {"text": "hi"}}])
            self.store(home, "quiet", [])
            old_code, old_out = extract_copilot.CODE, extract_copilot.OUT_DIR
            extract_copilot.CODE = home / ".config" / "Code" / "User"
            extract_copilot.OUT_DIR = home / "session-logs"
            try:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(extract_copilot.extract("busy"), 0)
                    self.assertEqual(extract_copilot.extract("quiet"), 0)
                self.assertIn("TODO copilot busy", out.getvalue())
                self.assertFalse((home / "session-logs" / "copilot--busy.jsonl").exists())
                self.assertTrue((home / "session-logs" / "copilot--quiet.jsonl").exists())
            finally:
                extract_copilot.CODE, extract_copilot.OUT_DIR = old_code, old_out

    def test_todo_does_not_fail_the_other_jobs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.store(home, "busy", [{"message": {"text": "hi"}}])
            env = dict(os.environ, HOME=str(home))
            result = subprocess.run(
                [sys.executable, str(TOOLS / "extract_sessions.py"), "busy"],
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("TODO copilot busy", result.stdout)


if __name__ == "__main__":
    unittest.main()
