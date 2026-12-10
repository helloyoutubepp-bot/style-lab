"""Structural layout gate; a pass is not semantic visual approval.

Every canonical ref-* directory is inspected. Unchanged legacy findings are
reported without rewriting historical records; changed/new references are
blocking until they satisfy the current layout contract.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLATES_ROOT = ROOT / "assets" / "plates"
REFERENCE_ID = re.compile(r"^ref-\d{8}-[0-9a-f]{4}$")
REQUIRED_DENSITY_REGIONS = {
    "top-left", "top-center", "top-right",
    "middle-left", "center", "middle-right",
    "bottom-left", "bottom-center", "bottom-right",
}


def discover_reference_dirs(plates_root: Path = PLATES_ROOT) -> list[Path]:
    """Discover canonical reference directories, excluding shared seed assets."""
    if not plates_root.is_dir():
        raise SystemExit(f"LAYOUT FIDELITY GATE FAILED: missing {plates_root}")
    return sorted(
        path for path in plates_root.iterdir()
        if path.is_dir() and path.name.startswith("ref-")
    )


def changed_reference_ids(baseline_ref: str) -> set[str]:
    """Return ref IDs with any added, modified, renamed, or deleted files vs baseline."""
    try:
        result = subprocess.run(
            ["git", "diff", "--no-renames", "--name-only", f"{baseline_ref}...HEAD"],
            cwd=ROOT, check=True, capture_output=True, text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"LAYOUT FIDELITY GATE FAILED: cannot compare baseline {baseline_ref}: {exc}")
    changed = set()
    for raw_path in result.stdout.splitlines():
        parts = Path(raw_path).parts
        if len(parts) >= 3 and parts[0:2] == ("assets", "plates") and parts[2].startswith("ref-"):
            changed.add(parts[2])
    return changed


def check_reference(reference_dir: Path) -> tuple[list[str], bool]:
    """Return (structural_errors, pending_human_signoff) for one reference."""
    rid = reference_dir.name
    errors: list[str] = []
    if not REFERENCE_ID.fullmatch(rid):
        errors.append(f"{rid}: invalid reference directory ID; expected ref-YYYYMMDD-xxxx")

    blueprint_path = reference_dir / "visual-blueprint.json"
    wireframe_path = reference_dir / "layout-wireframe.svg"
    missing = [
        name for name, path in (
            ("visual-blueprint.json", blueprint_path),
            ("layout-wireframe.svg", wireframe_path),
        ) if not path.is_file()
    ]
    if missing:
        errors.append(f"{rid}: missing " + " and ".join(missing))
        return errors, False

    try:
        blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
        canvas = blueprint["canvas"]
        width, height = canvas["width_px"], canvas["height_px"]
        if (
            isinstance(width, bool) or isinstance(height, bool)
            or not isinstance(width, int) or not isinstance(height, int)
            or width <= 0 or height <= 0
        ):
            return errors + [f"{rid}: invalid canvas dimensions"], False

        ratio = canvas["aspect_ratio"]
        if not isinstance(ratio, (int, float)) or abs(ratio - width / height) > 0.0001:
            errors.append(f"{rid}: aspect ratio mismatch")

        review = blueprint.get("layout_review")
        if not isinstance(review, dict):
            errors.append(f"{rid}: missing or invalid layout_review")
            review = {}
        expected_canvas = {
            "width_px": width,
            "height_px": height,
            "viewBox": f"0 0 {width} {height}",
        }
        if review and review.get("wireframe_canvas") != expected_canvas:
            errors.append(f"{rid}: wireframe metadata mismatch")

        positive_space = blueprint["positive_space_map"]
        layer_stack = blueprint["layer_stack"]
        if not isinstance(positive_space, list) or not isinstance(layer_stack, list):
            raise TypeError("positive_space_map and layer_stack must be arrays")

        names = [item["element"] for item in positive_space]
        layer_names = [item["element"] for item in layer_stack]
        known_names = set(names) | set(layer_names)
        if len(names) != len(set(names)):
            errors.append(f"{rid}: duplicate positive-space element names")
        if [item["z_order"] for item in layer_stack] != list(range(len(layer_stack))):
            errors.append(f"{rid}: invalid layer-stack z-order")
        if len(layer_names) != len(set(layer_names)):
            errors.append(f"{rid}: duplicate layer-stack element names")

        for element in positive_space:
            name = element["element"]
            box = element["normalized_box"]
            coords = [box[key] for key in ("x1", "y1", "x2", "y2")]
            if not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in coords):
                errors.append(f"{rid}: non-numeric bounds for {name}")
            elif not (0 <= box["x1"] < box["x2"] <= 100 and 0 <= box["y1"] < box["y2"] <= 100):
                errors.append(f"{rid}: invalid bounds for {name}")
            overlaps = element.get("overlaps_layers")
            if not isinstance(overlaps, list):
                errors.append(f"{rid}: overlaps_layers must be an array for {name}")
                continue
            for target in overlaps:
                if not isinstance(target, str) or not target.strip() or target not in known_names or target == name:
                    errors.append(f"{rid}: invalid overlap target {target!r} for {name}")

        negative_space = blueprint["negative_space_map"]
        if not isinstance(negative_space, list):
            raise TypeError("negative_space_map must be an array")
        negative_names = [item["region"] for item in negative_space]
        if len(negative_names) != len(set(negative_names)):
            errors.append(f"{rid}: duplicate negative-space region names")
        for region in negative_space:
            region_name = region["region"]
            box = region["normalized_box"]
            coords = [box[key] for key in ("x1", "y1", "x2", "y2")]
            if not all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in coords):
                errors.append(f"{rid}: non-numeric negative-space bounds for {region_name}")
            elif not (0 <= box["x1"] < box["x2"] <= 100 and 0 <= box["y1"] < box["y2"] <= 100):
                errors.append(f"{rid}: invalid negative-space bounds for {region_name}")
            boundaries = region.get("boundary_elements")
            if not isinstance(boundaries, list) or not boundaries or not all(isinstance(x, str) and x.strip() for x in boundaries):
                errors.append(f"{rid}: missing boundary elements for negative-space region {region_name}")

        density = blueprint["density_and_geometry"]["regional_density"]
        if not isinstance(density, list):
            raise TypeError("regional_density must be an array")
        regions = [item["region"] for item in density]
        if len(regions) != len(set(regions)) or set(regions) != REQUIRED_DENSITY_REGIONS:
            errors.append(f"{rid}: density grid must contain each named 3x3 region exactly once")

        try:
            svg_root = ET.parse(wireframe_path).getroot()
            if (
                svg_root.attrib.get("width") != str(width)
                or svg_root.attrib.get("height") != str(height)
                or svg_root.attrib.get("viewBox", "").split() != ["0", "0", str(width), str(height)]
            ):
                errors.append(f"{rid}: SVG native geometry mismatch")
        except (ET.ParseError, OSError) as exc:
            errors.append(f"{rid}: invalid SVG: {exc}")

        pending = review.get("human_visual_signoff") != "approved"
        return errors, pending

    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return errors + [f"{rid}: malformed or incomplete blueprint: {exc}"], False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--baseline-ref",
        default=os.environ.get("LAYOUT_FIDELITY_BASE_SHA"),
        help="Git base SHA/ref; unchanged legacy findings are reported, changed refs block.",
    )
    args = parser.parse_args(argv)

    reference_dirs = discover_reference_dirs()
    if not reference_dirs:
        raise SystemExit("LAYOUT FIDELITY GATE FAILED: no ref-* directories found under assets/plates")

    discovered_ids = {path.name for path in reference_dirs}
    strict_ids = changed_reference_ids(args.baseline_ref) if args.baseline_ref else discovered_ids
    errors_by_id: dict[str, list[str]] = {}
    pending = []
    for directory in reference_dirs:
        errors, needs_signoff = check_reference(directory)
        if errors:
            errors_by_id[directory.name] = errors
        if needs_signoff:
            pending.append(directory.name)

    deleted = sorted(strict_ids - discovered_ids)
    blocking = {rid: errs for rid, errs in errors_by_id.items() if rid in strict_ids}
    legacy = {rid: errs for rid, errs in errors_by_id.items() if rid not in strict_ids}
    for rid in deleted:
        blocking[rid] = [f"{rid}: reference directory was removed or is no longer discoverable"]

    print(f"Discovered and inspected {len(reference_dirs)} reference directories.")
    print(f"Strictly validated {len(strict_ids)} changed/new reference directories.")
    if legacy:
        print(f"LEGACY FINDINGS: {sum(map(len, legacy.values()))} issue(s) across {len(legacy)} unchanged reference(s); no historical files were modified.")
        for rid in sorted(legacy):
            for error in legacy[rid]:
                print(f"  - {error}")
    if blocking:
        print(f"LAYOUT FIDELITY GATE FAILED: {sum(map(len, blocking.values()))} blocking issue(s) across {len(blocking)} changed/new reference(s).")
        for rid in sorted(blocking):
            for error in blocking[rid]:
                print(f"  - {error}")
        return 1

    print("Layout Fidelity Gate passed for all changed/new references.")
    if pending:
        print("Human visual sign-off pending (not an automated approval): " + ", ".join(pending))
    print("Unchanged legacy findings are reported above and are not silently repaired.")
    print("Structural pass is not semantic visual approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
