import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECKER = Path(__file__).resolve().parents[1] / "scripts" / "check_trial_count.py"


class TrialCountTest(unittest.TestCase):
    def check(self, actual, expected=30):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            protocol = root / "experiment_protocol.json"
            protocol.write_text(
                json.dumps({"design": {"trials_per_cell": 5, "expected_cells": expected}}),
                encoding="utf-8",
            )
            cells = root / "cells"
            # Include a nested group and a non-JSON artifact.
            group = cells / "group"
            group.mkdir(parents=True)
            (cells / "run.log").touch()
            for trial in range(actual):
                (group / f"trial-{trial}.json").write_text("{}", encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(CHECKER), str(protocol), str(cells)],
                capture_output=True,
                text=True,
                check=False,
            )

    def test_six_combinations_with_five_trials_each_pass(self):
        result = self.check(30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("expected 30 trial JSON files, found 30", result.stdout)

    def test_one_missing_trial_fails(self):
        result = self.check(29)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("expected 30 trial JSON files, found 29", result.stdout)

    def test_double_multiplied_count_fails(self):
        result = self.check(150)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("expected 30 trial JSON files, found 150", result.stdout)

    def test_expected_total_must_be_positive_integer(self):
        for expected in ("30", 0, True):
            with self.subTest(expected=expected):
                result = self.check(0, expected)
                self.assertEqual(result.returncode, 2)
                self.assertIn("expected_cells must be a positive integer", result.stderr)


if __name__ == "__main__":
    unittest.main()
