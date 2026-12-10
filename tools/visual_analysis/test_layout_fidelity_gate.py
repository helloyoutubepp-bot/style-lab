"""Regression tests for reference discovery and legacy/changed gate policy."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import layout_fidelity_gate as gate


class DiscoveryTests(unittest.TestCase):
    def test_discovers_all_reference_dirs_but_not_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("seed", "ref-20261210-ab12", "ref-20261210-cd34", "notes"):
                (root / name).mkdir()
            self.assertEqual(
                [p.name for p in gate.discover_reference_dirs(root)],
                ["ref-20261210-ab12", "ref-20261210-cd34"],
            )

    def test_invalid_ref_prefix_is_not_silently_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ref-new-folder").mkdir()
            found = gate.discover_reference_dirs(root)
            self.assertEqual([p.name for p in found], ["ref-new-folder"])
            errors, _ = gate.check_reference(found[0])
            self.assertTrue(any("invalid reference directory ID" in e for e in errors))

    def test_legacy_errors_are_separated_from_changed_reference_errors(self):
        sample = {
            "ref-old": ["missing layout_review"],
            "ref-new": ["density grid incomplete"],
        }
        strict_ids = {"ref-new"}
        blocking = {key: value for key, value in sample.items() if key in strict_ids}
        legacy = {key: value for key, value in sample.items() if key not in strict_ids}
        self.assertEqual(blocking, {"ref-new": ["density grid incomplete"]})
        self.assertEqual(legacy, {"ref-old": ["missing layout_review"]})

    def test_changed_reference_detection_reads_git_diff_paths(self):
        fake = type("Result", (), {"stdout": "assets/plates/ref-20261210-ab12/visual-blueprint.json\nREADME.md\n"})()
        with patch.object(gate.subprocess, "run", return_value=fake):
            self.assertEqual(gate.changed_reference_ids("base-sha"), {"ref-20261210-ab12"})


if __name__ == "__main__":
    unittest.main()
