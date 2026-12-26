#!/usr/bin/env python3
"""Tests for the 23-signal count vector, style classifier, prereqs, and recommender."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from patterns_report import build  # noqa: E402
from signals import (  # noqa: E402
    AGREEMENT_BAR,
    ENGINE,
    PUBLIC_STYLE_NAMES,
    SIGNAL_IDS,
    STYLE_COLLAB,
    STYLE_HFL,
    STYLE_UNDETERMINED,
    agreement,
    check_prerequisites,
    check_signal_file,
    classify_style,
    count_signals,
    evaluate,
    format_audit,
    load_signal_counts,
    public_style_name,
    signal_lines,
    write_evaluation,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures" / "style-sessions"


def write_session(path: Path, session_id: str, humans: list[str]) -> Path:
    """Write a minimal ADR 0007 JSONL extract."""
    lines = [
        json.dumps(
            {
                "record": "session",
                "session_id": session_id,
                "agent": "cursor",
                "missing_fields": [],
            }
        )
    ]
    for index, text in enumerate(humans, start=1):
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
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


class CountSignalsTest(unittest.TestCase):
    def test_vector_has_twenty_three_keys(self) -> None:
        report = count_signals(FIXTURES / "hfl-imperative.jsonl")
        self.assertEqual(set(report["summary"]["counts"]), {str(i) for i in SIGNAL_IDS})
        self.assertEqual(report["summary"]["engine"], ENGINE)

    def test_count_requires_excerpt_in_extract(self) -> None:
        report = count_signals(FIXTURES / "collab-probes.jsonl")
        self.assertGreater(report["summary"]["counts"]["2"], 0)
        self.assertTrue(report["occurrences"])
        source = (FIXTURES / "collab-probes.jsonl").read_text(encoding="utf-8")
        for hit in report["occurrences"]:
            self.assertIn(hit["quote"], source)
            self.assertTrue(hit["turn_id"])

    def test_uncertain_does_not_increment_counts(self) -> None:
        report = count_signals(FIXTURES / "uncertain-leak.jsonl")
        self.assertEqual(report["summary"]["counts"]["1"], 0)
        self.assertEqual(report["summary"]["counts"]["2"], 0)
        self.assertTrue(report["uncertain"])
        ids = {row["signal_id"] for row in report["uncertain"]}
        self.assertEqual(ids, {1, 2})

    def test_empty_turn_is_discarded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_session(Path(tmp) / "s.jsonl", "s", ["ok", "thanks"])
            report = count_signals(path)
            self.assertEqual(report["summary"]["human_turns_discarded"], 2)
            self.assertEqual(report["summary"]["human_turns_scored"], 0)
            self.assertEqual(sum(report["summary"]["counts"].values()), 0)

    def test_quote_check_rejects_invented_excerpt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            extract = write_session(Path(tmp) / "s.jsonl", "s", ["What is still missing?"])
            counted = count_signals(extract)
            fake = Path(tmp) / "signals.jsonl"
            lines = signal_lines(counted)
            lines.append(
                json.dumps(
                    {
                        "record": "occurrence",
                        "signal_id": 1,
                        "turn_id": "h1",
                        "quote": "not in the log",
                        "uncertain": False,
                    }
                )
            )
            fake.write_text("\n".join(lines) + "\n", encoding="utf-8")
            problems = check_signal_file(extract, fake)
            self.assertTrue(any("quote" in item for item in problems))


class AdrStatusTest(unittest.TestCase):
    def test_operating_adrs_are_accepted(self) -> None:
        superseded = {"0003", "0004"}
        index = (ROOT / "adrs" / "README.md").read_text(encoding="utf-8")
        for path in sorted((ROOT / "adrs").glob("*.md")):
            if path.name == "README.md":
                continue
            adr_id = path.name.split("-", 1)[0]
            text = path.read_text(encoding="utf-8")
            if adr_id in superseded:
                self.assertRegex(text, r"Status:\s*Superseded")
                self.assertIn(f"| [{adr_id}]({path.name}) | Superseded |", index)
                continue
            self.assertRegex(text, r"Status:\s*Accepted")
            self.assertIn(f"| [{adr_id}]({path.name}) | Accepted |", index)

    def test_session_log_filename_uses_agent_prefix(self) -> None:
        text = (ROOT / "adrs" / "0007-normalized-session-log.md").read_text(encoding="utf-8")
        self.assertIn("session-logs/<agent>--<session_id>.jsonl", text)
        self.assertNotIn("session-logs/<session-id>.jsonl", text)


class ClassifyStyleTest(unittest.TestCase):
    def test_formulas_and_undetermined(self) -> None:
        style = classify_style({str(i): 0 for i in SIGNAL_IDS})
        self.assertEqual(style["primary"], STYLE_UNDETERMINED)
        self.assertEqual(style["confidence"], 0.0)
        hfl = classify_style({**{str(i): 0 for i in SIGNAL_IDS}, "1": 3})
        self.assertEqual(hfl["primary"], STYLE_HFL)
        self.assertGreaterEqual(hfl["confidence"], 0.5)

    def test_classify_cli_reads_signals_without_extract(self) -> None:
        counted = count_signals(FIXTURES / "hfl-imperative.jsonl")
        with tempfile.TemporaryDirectory() as tmp:
            signals = Path(tmp) / "cursor--hfl.jsonl"
            signals.write_text("\n".join(signal_lines(counted)) + "\n", encoding="utf-8")
            self.assertEqual(load_signal_counts(signals)["1"], counted["summary"]["counts"]["1"])
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools" / "evaluate_prompts.py"),
                    "classify",
                    "--signals",
                    str(signals),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["primary"], STYLE_HFL)

    def test_calibration_set_meets_bar(self) -> None:
        labels = json.loads((FIXTURES / "labels.json").read_text(encoding="utf-8"))
        labeled = [{"path": ROOT / item["path"], "style": item["style"]} for item in labels["sessions"]]
        result = agreement(labeled)
        self.assertGreaterEqual(result["rate"], AGREEMENT_BAR)
        self.assertTrue(result["pass"])
        self.assertEqual(result["matched"], result["total"])


class PrerequisiteTest(unittest.TestCase):
    def test_this_repo_reports_facts_populated(self) -> None:
        report = check_prerequisites(STYLE_COLLAB, ROOT)
        by_id = {row["id"]: row for row in report["checks"]}
        self.assertIn("knowledge-facts-populated", by_id)
        self.assertTrue(by_id["knowledge-facts-populated"]["met"])
        self.assertTrue(report["met"])
        self.assertTrue(by_id["accepted-adrs"]["met"])
        self.assertTrue(by_id["test-oracle"]["met"])


class RecommendTest(unittest.TestCase):
    def test_spec_driven_fixture_has_no_switch_to_prof(self) -> None:
        """ADR 0018: do not direct Spec-driven users toward PROF workflow."""
        counted = count_signals(FIXTURES / "hfl-imperative.jsonl")
        self.assertEqual(counted["summary"]["counts"]["1"], 1)
        hfl = evaluate(FIXTURES / "hfl-imperative.jsonl", ROOT)
        self.assertTrue(hfl["prerequisites"]["met"])
        kinds = [item["kind"] for item in hfl["recommendations"]]
        self.assertNotIn("switch", kinds)
        self.assertFalse(
            any(item.get("to_style") == STYLE_COLLAB for item in hfl["recommendations"])
        )
        collab = evaluate(FIXTURES / "collab-probes.jsonl", ROOT)
        self.assertTrue(collab["prerequisites"]["met"])
        self.assertNotIn("supply-prereq", [item["kind"] for item in collab["recommendations"]])
        self.assertTrue(any(item["kind"] == "improve" for item in collab["recommendations"]))

    def test_empty_checkout_has_no_style_switch_actions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            report = evaluate(FIXTURES / "hfl-imperative.jsonl", repo)
            switches = [item for item in report["recommendations"] if item["kind"] == "switch"]
            self.assertEqual(switches, [])
            self.assertFalse(
                any(item.get("to_style") == STYLE_COLLAB for item in report["recommendations"])
            )
            self.assertTrue(any(item["kind"] == "supply-prereq" for item in report["recommendations"]))
            self.assertEqual(report["prereq_root"], str(repo))


class AuditViewTest(unittest.TestCase):
    def test_heldout_collab_absent_is_not_unhelpful(self) -> None:
        report = evaluate(FIXTURES / "heldout-collab.jsonl", ROOT)
        self.assertEqual(report["audit"]["unhelpful"], [])
        absent_ids = {row["signal_id"] for row in report["audit"]["absent"]}
        self.assertIn(9, absent_ids)
        self.assertEqual(report["recommendations"][0]["kind"], "improve")
        self.assertEqual(report["recommendations"][0]["signal_id"], 9)
        text = format_audit(report)
        self.assertIn("Unhelpful (present moves that fight the style):", text)
        self.assertIn("none detected in the extract", text)
        self.assertIn("Absent (recommended moves not in the extract):", text)
        self.assertIn("Signal 9", text)
        self.assertIn("Prerequisites: all met", text)
        self.assertIn("gcar", report)
        self.assertTrue(report["gcar"]["constraints"])
        self.assertTrue(any("prereq_root" in item for item in report["gcar"]["constraints"]))

    def test_uncertain_leak_is_present_unhelpful(self) -> None:
        report = evaluate(FIXTURES / "uncertain-leak.jsonl", ROOT)
        self.assertEqual(report["counts"]["1"], 0)
        self.assertEqual(report["counts"]["2"], 0)
        kinds = {row["kind"] for row in report["audit"]["unhelpful"]}
        self.assertIn("uncertain", kinds)
        text = format_audit(report)
        self.assertIn("Uncertain", text)

    def test_uyp_smoke_prints_style_and_first_rec(self) -> None:
        result = subprocess.run(
            [str(ROOT / "bin" / "uyp"), str(FIXTURES / "heldout-collab.jsonl")],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Coaching workflow:", result.stdout)
        self.assertIn(PUBLIC_STYLE_NAMES[STYLE_COLLAB], result.stdout)
        self.assertNotIn("collaborative", result.stdout)
        self.assertIn("First recommendation:", result.stdout)
        self.assertIn("Absent", result.stdout)
        self.assertNotIn("none detected in the discriminating moves", result.stdout)
        self.assertNotIn("\u2014", result.stdout)


class MemberFacingCliTest(unittest.TestCase):
    """ADR 0016 public names and zero em-dashes in CLI output."""

    def test_public_style_name_maps_all_styles(self) -> None:
        self.assertEqual(public_style_name(STYLE_HFL), "Spec-driven workflow")
        self.assertEqual(public_style_name(STYLE_COLLAB), "PROF workflow")

    def test_hfl_cli_uses_public_name_and_no_prof_switch(self) -> None:
        result = subprocess.run(
            [str(ROOT / "bin" / "uyp"), str(FIXTURES / "hfl-imperative.jsonl")],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Spec-driven workflow", result.stdout)
        self.assertNotIn("human-front-loaded", result.stdout)
        self.assertNotIn("\u2014", result.stdout)
        lowered = result.stdout.lower()
        self.assertNotIn("switch to collaborative", lowered)
        self.assertNotIn("switch to prof", lowered)
        self.assertNotIn("prof workflow", lowered)


class EndToEndTest(unittest.TestCase):
    def test_held_out_sessions_are_auditable(self) -> None:
        labels = json.loads((FIXTURES / "heldout-labels.json").read_text(encoding="utf-8"))
        labeled = [{"path": ROOT / item["path"], "style": item["style"]} for item in labels["sessions"]]
        result = agreement(labeled)
        self.assertTrue(result["pass"])
        for item in labels["sessions"]:
            extract = ROOT / item["path"]
            report = evaluate(extract, ROOT)
            for key in (
                "counts",
                "occurrences",
                "uncertain",
                "style",
                "prerequisites",
                "recommendations",
                "audit",
                "gcar",
                "prereq_root",
            ):
                self.assertIn(key, report)
            self.assertEqual(report["style"]["primary"], item["style"])
            source = extract.read_text(encoding="utf-8")
            for hit in report["occurrences"]:
                self.assertIn(hit["quote"], source)
            self.assertTrue(report["prerequisites"]["checks"])
            self.assertTrue(report["recommendations"])
            self.assertIn(report["recommendations"][0]["kind"], {"supply-prereq", "improve"})

    def test_write_sidecars_and_validate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            extract = write_session(
                root / "collab.jsonl",
                "collab",
                [
                    "What is still missing before a viable approach exists? "
                    "The constraint is that skills must not edit standing instructions."
                ],
            )
            report = evaluate(extract, ROOT)
            written = write_evaluation(report, root, extract.stem)
            problems = check_signal_file(extract, written["session-signals"])
            self.assertEqual(problems, [])
            style = json.loads(written["session-style"].read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(style["primary"], STYLE_COLLAB)
            evidence_dir = root / "session-evidence"
            evidence_dir.mkdir()
            (evidence_dir / f"{extract.stem}.jsonl").write_text(
                json.dumps({"indicator_id": "P01", "rung": 1, "result": "good"}) + "\n",
                encoding="utf-8",
            )
            text = build(root)
            self.assertIn("Primary style: PROF workflow", text)
            self.assertFalse((root / "session-logs").exists())


if __name__ == "__main__":
    unittest.main()
