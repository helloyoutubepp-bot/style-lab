"""Smoke-test the Visual Blueprint JSON Schema and required tool imports."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from PIL import Image
import cv2
import numpy
import skimage

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = ROOT / "schema" / "visual-blueprint.schema.json"


def test_schema_is_valid():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)


def test_visual_dependencies_import():
    assert Image is not None
    assert cv2.__version__
    assert numpy.__version__
    assert skimage.__version__
