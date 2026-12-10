"""Structural layout gate; a pass is not semantic visual approval.

Discover every per-reference directory under assets/plates. Never silently skip
a directory because it is absent from a hand-maintained ID list.
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLATES_ROOT = ROOT / "assets" / "plates"

REQUIRED_DENSITY_REGIONS = {
    "top-left",
    "top-center",
    "top-right",
    "middle-left",
    "center",
    "middle-right",
    "bottom-left",
    "bottom-center",
    "bottom-right",
}
GENERIC_OVERLAP_TARGETS = {
    "overlays or intersects earlier layers",
    "adjacent elements and canvas edge",
}


def discover_reference_dirs():
    """Return all reference directories, including legacy/incomplete ones."""
    if not PLATES_ROOT.is_dir():
        raise SystemExit(f"LAYOUT FIDELITY GATE FAILED: missing {PLATES_ROOT}")
    return sorted(path for path in PLATES_ROOT.iterdir() if path.is_dir())


def check_reference(reference_dir):
    """Return (errors, pending_signoff) for one reference directory."""
    rid = reference_dir.name
    errors = []
    blueprint_path = reference_dir / "visual-blueprint.json"
    wireframe_path = reference_dir / "layout-wireframe.svg"

    if not blueprint_path.is_file() or not wireframe_path.is_file():
        missing = []
        if not blueprint_path.is_file():
            missing.append("visual-blueprint.json")
        if not wireframe_path.is_file():
            missing.append("layout-wireframe.svg")
        return [f"{rid}: missing " + " and ".join(missing)], False

    try:
        blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
        canvas = blueprint["canvas"]
        width = canvas["width_px"]
        height = canvas["height_px"]
        if not isinstance(width, int) or not isinstance(height, int) or width <= 0 or height <= 0:
            return [f"{rid}: invalid canvas dimensions"], False

        if abs(canvas["aspect_ratio"] - width / height) > 0.0001:
            errors.append(f"{rid}: aspect ratio mismatch")

        review = blueprint.get("layout_review")
        if not review:
            errors.append(f"{rid}: missing layout_review")
        else:
            expected_canvas = {
                "width_px": width,
                "height_px": height,
                "viewBox": f"0 0 {width} {height}",
            }
            if review.get("wireframe_canvas") != expected_canvas:
                errors.append(f"{rid}: wireframe metadata mismatch")

        positive_space = blueprint["positive_space_map"]
        layer_stack = blueprint["layer_stack"]
        names = [item["element"] for item in positive_space]
        known_names = set(names) | {item["element"] for item in layer_stack}
        if len(names) != len(set(names)):
            errors.append(f"{rid}: duplicate element names")
        if [item["z_order"] for item in layer_stack] != list(range(len(layer_stack))):
            errors.append(f"{rid}: invalid z-order")

        for element in positive_space:
            name = element["element"]
            box = element["normalized_box"]
            if not (
                0 <= box["x1"] < box["x2"] <= 100
                and 0 <= box["y1"] < box["y2"] <= 100
            ):
                errors.append(f"{rid}: invalid bounds {name}")
            for target in element["overlaps_layers"]:
                if (
                    target not in known_names
                    or target == name
                    or target.lower() in GENERIC_OVERLAP_TARGETS
                ):
                    errors.append(f"{rid}: invalid/generic overlap target {target}")

        density_regions = {
            item["region"] for item in blueprint["density_and_geometry"]["regional_density"]
        }
        if density_regions != REQUIRED_DENSITY_REGIONS:
            errors.append(f"{rid}: density grid incomplete")

        pending = bool(review) and review.get("human_visual_signoff") != "approved"

        try:
            svg_root = ET.parse(wireframe_path).getroot()
            if (
                svg_root.attrib.get("width") != str(width)
                or svg_root.attrib.get("height") != str(height)
                or svg_root.attrib.get("viewBox", "").split()
                != ["0", "0", str(width), str(height)]
            ):
                errors.append(f"{rid}: SVG native geometry mismatch")
        except (ET.ParseError, OSError) as exc:
            errors.append(f"{rid}: invalid SVG: {exc}")

        return errors, pending

    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return [f"{rid}: malformed or incomplete blueprint: {exc}"], False


def main():
    reference_dirs = discover_reference_dirs()
    if not reference_dirs:
        raise SystemExit(
            "LAYOUT FIDELITY GATE FAILED: no reference directories found under assets/plates"
        )

    errors = []
    pending = []
    for reference_dir in reference_dirs:
        reference_errors, needs_signoff = check_reference(reference_dir)
        errors.extend(reference_errors)
        if needs_signoff:
            pending.append(reference_dir.name)

    if errors:
        print(
            "LAYOUT FIDELITY GATE FAILED for "
            f"{len(reference_dirs)} reference directories:"
        )
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)

    print(
        "Layout Fidelity Gate structural checks passed for "
        f"{len(reference_dirs)} reference directories."
    )
    if pending:
        print("Human visual sign-off pending: " + ", ".join(pending))
    print("Structural pass is not semantic approval.")


if __name__ == "__main__":
    main()
