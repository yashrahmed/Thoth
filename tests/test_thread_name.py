"""Tests for the thread-name CLI: agent-name prefix from AGENTS.md, validation, and missing name."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parents[1]


def run_cli(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["uv", "run", "-q", "--directory", str(ENGINE_DIR), "thread-name", "--root", str(root), *args],
        text=True,
        capture_output=True,
        check=False,
    )
    if check and proc.returncode != 0:
        raise AssertionError(f"CLI failed ({proc.returncode}): {args}\nstdout={proc.stdout}\nstderr={proc.stderr}")
    return proc


def title(root: Path, raw: str) -> str:
    return json.loads(run_cli(root, "apply", "--title", raw).stdout)["title"]


class TestThreadNameCLI(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.agents = self.root / "AGENTS.md"
        self.agents.write_text("# Instance\n\n**Agent name:** Thoth At Home\n\nOther text.\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_apply_prefix_once(self) -> None:
        self.assertEqual(title(self.root, "Weekly review"), "Thoth At Home | Weekly review")
        self.assertEqual(title(self.root, "  thoth at home | Weekly review "), "Thoth At Home | Weekly review")
        self.assertEqual(title(self.root, "Thoth At Home | Thoth At Home | X"), "Thoth At Home | Thoth At Home | X")

    def test_validate_and_errors(self) -> None:
        val = json.loads(run_cli(self.root, "validate").stdout)
        self.assertEqual(val["agent_name"], "Thoth At Home")
        self.assertEqual(val["title_prefix"], "Thoth At Home | ")

        self.assertNotEqual(run_cli(self.root, "apply", "--title", "  ", check=False).returncode, 0)

        self.agents.write_text("**Agent name:**   \n", encoding="utf-8")
        proc = run_cli(self.root, "validate", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("empty", proc.stderr)

    def test_missing_name_means_no_prefix(self) -> None:
        self.agents.write_text("# Instance\n", encoding="utf-8")
        self.assertEqual(title(self.root, "Plain"), "Plain")
        self.agents.unlink()
        self.assertEqual(title(self.root, "Plain"), "Plain")
        self.assertIsNone(json.loads(run_cli(self.root, "validate").stdout)["agent_name"])


if __name__ == "__main__":
    unittest.main()
