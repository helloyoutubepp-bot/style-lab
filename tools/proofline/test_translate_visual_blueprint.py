#!/usr/bin/env python3
"""Regression tests for the Style Lab -> PROOFLINE translation adapter."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from translate_visual_blueprint import (  # noqa: E402
    BLUEPRINT_SCHEMA,
    EXPORT_SCHEMA,
    build_profile,
    render_prompt_fragment,
)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    reference_id = "ref-20261208-2b3c"
    blueprint_path = ROOT / "assets/plates" / reference_id / "visual-blueprint.json"
    card_path = ROOT / "library/refs" / f"{reference_id}.yaml"
    blueprint_bytes = blueprint_path.read_bytes()
    blueprint = json.loads(blueprint_bytes.decode("utf-8"))
    import yaml

    card = yaml.safe_load(card_path.read_text(encoding="utf-8"))
    original_blueprint = copy.deepcopy(blueprint)
    original_card = copy.deepcopy(card)

    blueprint_schema = load_json(BLUEPRINT_SCHEMA)
    Draft202012Validator.check_schema(blueprint_schema)
    Draft202012Validator(blueprint_schema).validate(blueprint)

    profile = build_profile(
        blueprint,
        card,
        blueprint_path.relative_to(ROOT).as_posix(),
        card_path.relative_to(ROOT).as_posix(),
        blueprint_bytes,
    )
    export_schema = load_json(EXPORT_SCHEMA)
    Draft202012Validator.check_schema(export_schema)
    Draft202012Validator(export_schema).validate(profile)

    assert profile["source"]["reference_id"] == reference_id
    assert profile["source"]["rights"] == "reference-only"
    assert profile["canvas"]["target_aspect_ratio"] == "16:9"
    assert profile["canvas"]["source_orientation"] == "landscape"
    assert profile["composition"]["positive_space_map"] == blueprint["positive_space_map"]
    assert profile["composition"]["negative_space_map"] == blueprint["negative_space_map"]
    assert profile["palette"] == blueprint["palette"]
    assert profile["layer_stack"] == blueprint["layer_stack"]
    assert blueprint == original_blueprint, "Adapter mutated the source Visual Blueprint."
    assert card == original_card, "Adapter mutated the source reference card."

    prompt = render_prompt_fragment(profile)
    assert "DESCRIPTIVE VISUAL METADATA ONLY" in prompt
    assert "PROOFLINE rules take precedence" in prompt
    assert "16:9" in prompt
    assert "reference-only" in prompt

    print("PROOFLINE adapter contract and source immutability: OK")
    print(f"Fixture: {reference_id} (reference-only, not a production asset)")
    print("Target canvas policy: 16:9")


if __name__ == "__main__":
    main()
