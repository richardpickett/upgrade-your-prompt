#!/usr/bin/env python3
"""Tests for uyp.json, init, plain-text prompts, and member CLI behavior."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from uyp_config import (  # noqa: E402
    WORKFLOW_KEYS,
    build_plain_extract,
    load_uyp_config,
    split_prompt_blocks,
    write_uyp_config,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures" / "style-sessions"
EVAL = ROOT / "tools" / "evaluate_prompts.py"
UYP = ROOT / "bin" / "uyp"


class InitConfigTest(unittest.TestCase):
    """Non-interactive init writes valid uyp.json for each workflow."""

    def _init(self, tmp: Path, workflow: str) -> Path:
        result = subprocess.run(
            [
                sys.executable,
                str(EVAL),
                "--root",
                str(ROOT),
                "init",
                "--root",
                str(tmp),
                "--contributors",
                "multi",
                "--spec-up-front",
                "yes",
                "--persist-lessons",
                "repo",
                "--quality",
                "strict",
                "--workflow",
                workflow,
                "--decided-at",
                "2026-12-25",
                "--yes",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return tmp / "uyp.json"

    def test_init_all_workflows(self) -> None:
        for workflow in WORKFLOW_KEYS:
            with self.subTest(workflow=workflow):
                with tempfile.TemporaryDirectory() as raw:
                    tmp = Path(raw)
                    path = self._init(tmp, workflow)
                    loaded = load_uyp_config(tmp)
                    self.assertIsNotNone(loaded)
                    self.assertEqual(loaded["workflow"], workflow)
                    payload = json.loads(path.read_text(encoding="utf-8"))
                    self.assertEqual(payload["schema_version"], 1)
                    self.assertIn("public_name", payload)


class CoachingFromConfigTest(unittest.TestCase):
    """evaluate_prompts respects uyp.json chosen workflow."""

    def test_chosen_prof_coaches_prof_on_hfl_extract(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            write_uyp_config(
                tmp,
                {
                    "workflow": "prof",
                    "decided_at": "2026-12-25",
                    "rationale": "test",
                },
            )
            result = subprocess.run(
                [
                    sys.executable,
                    str(EVAL),
                    "--root",
                    str(tmp),
                    "--prereq-root",
                    str(ROOT),
                    "--member-root",
                    str(tmp),
                    "summarize",
                    "--extract",
                    str(FIXTURES / "hfl-imperative.jsonl"),
                ],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Chosen workflow: PROF workflow (from uyp.json)", result.stdout)
            self.assertIn("Spec-driven workflow", result.stdout)
            self.assertNotIn("\u2014", result.stdout)


class NoInputCliTest(unittest.TestCase):
    def test_uyp_no_args_exits_with_help(self) -> None:
        result = subprocess.run(
            [str(UYP)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("uyp init", result.stderr)
        self.assertIn("--prompt", result.stderr)


class PlainTextEvaluateTest(unittest.TestCase):
    def test_prompt_flag(self) -> None:
        result = subprocess.run(
            [str(UYP), "--prompt", "What is still missing before a viable approach exists?"],
            check=False,
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Coaching workflow:", result.stdout)
        self.assertNotIn("\u2014", result.stdout)

    def test_stdin_dash(self) -> None:
        result = subprocess.run(
            [str(UYP), "-"],
            input="Done when pytest passes.\n",
            check=False,
            capture_output=True,
            text=True,
            cwd=str(ROOT),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Coaching workflow:", result.stdout)

    def test_txt_file(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            path = tmp / "prompts.txt"
            path.write_text("What constraint binds this?\n\nSecond turn here.\n", encoding="utf-8")
            result = subprocess.run(
                [str(UYP), str(path)],
                check=False,
                capture_output=True,
                text=True,
                cwd=str(ROOT),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            extract = build_plain_extract(split_prompt_blocks(path.read_text(encoding="utf-8")))
            extract.unlink(missing_ok=True)


class EmDashGuardTest(unittest.TestCase):
    def test_added_python_sources_have_no_em_dash(self) -> None:
        paths = [
            ROOT / "tools" / "uyp_config.py",
            ROOT / "tools" / "uyp_cli.py",
            ROOT / "tools" / "evaluate_prompts.py",
        ]
        for path in paths:
            self.assertNotIn("\u2014", path.read_text(encoding="utf-8"), msg=str(path))


if __name__ == "__main__":
    unittest.main()