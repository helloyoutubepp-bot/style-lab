"""Executable smoke tests for the Visual Blueprint schema and tool stack."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from PIL import Image
import cv2
import numpy
import skimage

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "schema" / "visual-blueprint.schema.json"


def main() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    valid = {
        "schema_version": "1.0",
        "reference": {"filename": "fixture.png", "sha256": "a" * 64, "source_path": "fixture.png"},
        "canvas": {"width_px": 100, "height_px": 100, "aspect_ratio": 1.0, "orientation": "square"},
        "positive_space_map": [],
        "negative_space_map": [],
        "density_and_geometry": {
            "occupied_empty_ratio_estimate": None,
            "regional_density": [{"region": "r1c1", "density": 0.0, "basis": "test"}],
            "margins": "review",
            "alignment_axes": [],
            "focal_hierarchy": []
        },
        "palette": [{"hex": "#FFFFFF", "role": "unclassified", "measurement": "sampled", "share_estimate": 1.0}],
        "layer_stack": [],
        "confidence_notes": ["test fixture"]
    }
    validator.validate(valid)
    invalid = json.loads(json.dumps(valid))
    invalid["positive_space_map"] = [{
        "element": "invalid box",
        "description": "test",
        "normalized_box": {"x1": -1, "y1": 0, "x2": 20, "y2": 20},
        "orientation_alignment": "none",
        "overlaps_layers": [],
        "importance": "dominant",
        "confidence": "high"
    }]
    if validator.is_valid(invalid):
        raise AssertionError("Schema accepted an out-of-bounds normalized coordinate.")
    assert Image is not None and cv2.__version__ and numpy.__version__ and skimage.__version__
    print("Visual Blueprint schema and core image dependencies: OK")


if __name__ == "__main__":
    main()
