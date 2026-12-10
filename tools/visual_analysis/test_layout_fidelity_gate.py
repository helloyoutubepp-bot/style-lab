"""Regression tests for reference discovery and layout gate behavior."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import layout_fidelity_gate as gate


def valid_blueprint():
    regions = sorted(gate.REQUIRED_DENSITY_REGIONS)
    return {
        "canvas": {"width_px": 100, "height_px": 100, "aspect_ratio": 1.0},
        "layout_review": {
            "wireframe_canvas": {"width_px": 100, "height_px": 100, "viewBox": "0 0 100 100"},
            "human_visual_signoff": "pending",
        },
        "positive_space_map": [{
            "element": "portrait",
            "normalized_box": {"x1": 10, "y1": 10, "x2": 40, "y2": 80},
            "overlaps_layers": [],
        }],
        "negative_space_map": [{
            "region": "right margin",
            "normalized_box": {"x1": 45, "y1": 0, "x2": 100, "y2": 100},
            "boundary_elements": ["portrait", "canvas edge"],
        }],
        "layer_stack": [{"element": "portrait", "z_order": 0}],
        "density_and_geometry": {
            "regional_density": [
                {"region": region, "density": 0.2, "basis": "visual estimate"}
                for region in regions
            ]
        },
    }


class DiscoveryTests(unittest.TestCase):
    def test_discovers_every_reference_dir_but_not_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("seed", "ref-20261210-ab12", "ref-20261210-cd34", "notes"):
                (root / name).mkdir()
            self.assertEqual(
                [p.name for p in gate.discover_reference_dirs(root)],
                ["ref-20261210-ab12", "ref-20261210-cd34"],
            )

    def test_malformed_ref_folder_is_not_silently_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ref-new-folder").mkdir()
            found = gate.discover_reference_dirs(root)
            self.assertEqual([p.name for p in found], ["ref-new-folder"])
            errors, _ = gate.check_reference(found[0])
            self.assertTrue(any("invalid reference directory ID" in e for e in errors))

    def test_valid_reference_passes_and_bad_negative_space_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "ref-20261210-ab12"
            root.mkdir()
            import json
            (root / "visual-blueprint.json").write_text(
                json.dumps(valid_blueprint()), encoding="utf-8"
            )
            (root / "layout-wireframe.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"/>',
                encoding="utf-8",
            )
            errors, pending = gate.check_reference(root)
            self.assertEqual(errors, [])
            self.assertTrue(pending)
            blueprint = valid_blueprint()
            blueprint["negative_space_map"][0]["normalized_box"]["x2"] = 101
            (root / "visual-blueprint.json").write_text(
                json.dumps(blueprint), encoding="utf-8"
            )
            errors, _ = gate.check_reference(root)
            self.assertTrue(any("negative-space bounds" in e for e in errors))

    def test_changed_reference_detection_reads_git_diff_paths(self):
        fake = type("Result", (), {
            "stdout": "assets/plates/ref-20261210-ab12/visual-blueprint.json\nREADME.md\n"
        })()
        with patch.object(gate.subprocess, "run", return_value=fake):
            self.assertEqual(gate.changed_reference_ids("base-sha"), {"ref-20261210-ab12"})


if __name__ == "__main__":
    unittest.main()
