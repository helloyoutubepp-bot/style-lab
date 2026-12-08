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
    check_palette_shares(validator)
    print("Visual Blueprint schema and core image dependencies: OK")


def check_palette_shares(validator: Draft202012Validator) -> None:
    """Regression: palette_samples shares must be pixel fractions (sum ~1), not counts / sum of indices."""
    from analyze import palette_samples

    fixture = Image.new("RGB", (100, 100), (200, 30, 30))
    fixture.paste((30, 30, 200), (0, 0, 100, 25))  # 25% blue, 75% red
    samples = palette_samples(fixture)
    shares = [sample["share_estimate"] for sample in samples]
    if not all(0 <= share <= 1 for share in shares):
        raise AssertionError(f"palette share outside 0..1: {shares}")
    if abs(sum(shares) - 1.0) > 0.01:
        raise AssertionError(f"palette shares do not sum to ~1: {shares}")
    if abs(shares[0] - 0.75) > 0.01 or abs(shares[1] - 0.25) > 0.01:
        raise AssertionError(f"palette shares do not match fixture 0.75/0.25: {shares}")
    palette_schema = validator.schema["properties"]["palette"]
    Draft202012Validator(palette_schema).validate(samples)
    print("palette_samples share regression: OK")


if __name__ == "__main__":
    main()
