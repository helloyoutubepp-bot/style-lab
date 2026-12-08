#!/usr/bin/env python3
"""Evidence-oriented visual analysis and reconstruction audit for Style Lab."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps
from jsonschema import validate
from skimage.metrics import structural_similarity


def load_rgb(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def palette_samples(image: Image.Image, count: int = 8) -> list[dict]:
    quantized = image.copy()
    quantized.thumbnail((512, 512))
    quantized = quantized.quantize(colors=count, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette() or []
    # getcolors() returns (pixel_count, palette_index) pairs; shares divide by total pixels.
    colors = quantized.getcolors() or []
    total = sum(population for population, _index in colors)
    samples = []
    for population, index in sorted(colors, reverse=True):
        offset = index * 3
        rgb = palette[offset:offset + 3]
        if len(rgb) == 3:
            samples.append({
                "hex": "#{:02X}{:02X}{:02X}".format(*rgb),
                "share_estimate": round(population / max(total, 1), 4),
                "measurement": "sampled",
                "role": "unclassified; assign semantic role during review"
            })
    return samples[:count]


def regional_edge_density(image: Image.Image, grid: int = 5) -> list[dict]:
    rgb = np.asarray(image)
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(gray, 80, 160)
    height, width = edges.shape
    regions = []
    for row in range(grid):
        for col in range(grid):
            x1, x2 = round(col * width / grid), round((col + 1) * width / grid)
            y1, y2 = round(row * height / grid), round((row + 1) * height / grid)
            density = float(np.count_nonzero(edges[y1:y2, x1:x2]) / max((y2-y1)*(x2-x1), 1))
            regions.append({
                "region": f"r{row+1}c{col+1}",
                "normalized_box": {"x1": col*100/grid, "y1": row*100/grid, "x2": (col+1)*100/grid, "y2": (row+1)*100/grid},
                "edge_density": round(density, 5),
                "interpretation": "low-detail candidate; verify visually, not an automatic negative-space label"
            })
    return regions


def optional_ocr(image: Image.Image) -> dict:
    if shutil.which("tesseract") is None:
        return {"available": False, "text": None, "note": "Install the Tesseract system executable to enable OCR."}
    try:
        import pytesseract
        return {"available": True, "text": pytesseract.image_to_string(image).strip(), "note": "OCR is fallible; verify transcription against the reference."}
    except Exception as exc:  # optional integration must not break base analysis
        return {"available": False, "text": None, "note": f"OCR unavailable: {type(exc).__name__}: {exc}"}


def build_prompt(blueprint: dict) -> str:
    canvas = blueprint["canvas"]
    positive = json.dumps(blueprint["positive_space_map"], indent=2)
    negative = json.dumps(blueprint["negative_space_map"], indent=2)
    return f"""# Reconstruction prompt — REVIEW REQUIRED

Reconstruct the supplied reference faithfully. This is not a redesign.

## Canvas
- {canvas['width_px']} × {canvas['height_px']} pixels; {canvas['orientation']}; aspect ratio {canvas['aspect_ratio']:.4f}.

## Positive-space map
{positive}

## Negative-space map
{negative}

## Semantic completion required
The maps above are intentionally empty until the decoder has assigned semantic elements and reviewed candidate regions. Do not treat edge-density measurements as object detection or as proof of negative space. Complete the maps and layer stack before using this prompt.

## Strict composition and negative-space preservation
Negative space is an intentional part of the original artwork and must be preserved with the same importance as visible objects.
Preserve all original empty areas, open background regions, margins, and visual breathing room.
Do not fill negative space with additional objects, decorative details, patterns, textures, text, or collage elements.
Do not enlarge, reposition, duplicate, or redistribute objects to make the composition appear fuller.
Preserve the approximate position, scale, orientation, and spacing of every major element.
Maintain the original occupied-to-empty-space ratio and the original distance between objects and canvas boundaries.
Keep subtle background elements subtle. Do not turn background details into prominent foreground elements.
If the reference leaves an area empty, the reconstruction must leave that area empty too.
Faithfulness takes priority over visual completeness, aesthetic improvement, and creative interpretation.

## Final human review
Confirm all element identities, positions, scale, overlaps, typography, palette roles, and protected empty regions. Remove all unresolved placeholders before generation.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", required=True, type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if not args.reference.is_file():
        parser.error(f"Reference image not found: {args.reference}")
    if args.candidate and not args.candidate.is_file():
        parser.error(f"Candidate image not found: {args.candidate}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    image = load_rgb(args.reference)
    width, height = image.size
    orientation = "square" if width == height else ("landscape" if width > height else "portrait")
    grid = regional_edge_density(image)
    low_detail = sorted(grid, key=lambda item: item["edge_density"])[:5]

    blueprint = {
        "schema_version": "1.0",
        "reference": {"filename": args.reference.name, "sha256": sha256_file(args.reference), "source_path": str(args.reference)},
        "canvas": {"width_px": width, "height_px": height, "aspect_ratio": round(width / height, 6), "orientation": orientation},
        "positive_space_map": [],
        "negative_space_map": [],
        "density_and_geometry": {
            "occupied_empty_ratio_estimate": None,
            "regional_density": [{"region": r["region"], "density": r["edge_density"], "basis": "Canny edge-pixel fraction; not semantic occupancy"} for r in grid],
            "margins": "Requires semantic review and annotation.",
            "alignment_axes": [],
            "focal_hierarchy": []
        },
        "palette": palette_samples(image),
        "layer_stack": [],
        "tool_observations": {
            "low_detail_candidates": low_detail,
            "ocr": optional_ocr(image),
            "edge_density_grid": grid,
            "limitations": ["Contours and low-edge areas are candidates only; semantic maps require review."]
        },
        "confidence_notes": ["Pixel-derived measurements are algorithmic observations, not semantic conclusions.", "Palette shares are estimates from quantized pixels."]
    }

    schema_path = Path(__file__).resolve().parents[2] / "schema" / "visual-blueprint.schema.json"
    validate(instance=blueprint, schema=json.loads(schema_path.read_text(encoding="utf-8")))
    blueprint_path = args.output_dir / "visual-blueprint.json"
    blueprint_path.write_text(json.dumps(blueprint, indent=2) + "\n", encoding="utf-8")
    (args.output_dir / "reconstruction-prompt.md").write_text(build_prompt(blueprint), encoding="utf-8")
    analysis = [
        "# Decode analysis",
        "",
        f"- Reference: `{args.reference.name}`",
        f"- SHA-256: `{blueprint['reference']['sha256']}`",
        f"- Canvas: {width} × {height} ({orientation}, ratio {width/height:.4f})",
        "- Palette: sampled from the artwork; semantic roles require review.",
        "- Regional density: Canny edge-pixel fractions on a 5×5 grid.",
        f"- OCR available: {blueprint['tool_observations']['ocr']['available']}",
        "",
        "## Important limitations",
        "",
        "This report does not identify semantic objects, prove negative-space boundaries, or infer collage layer order. Complete the positive-space map, negative-space map, and layer stack through visual review before treating the prompt as final.",
        "",
        "## Low-detail candidates",
        ""
    ]
    analysis.extend([f"- {r['region']}: edge density {r['edge_density']:.5f}; visually verify." for r in low_detail])
    (args.output_dir / "decode-analysis.md").write_text("\n".join(analysis) + "\n", encoding="utf-8")

    if args.candidate:
        candidate = load_rgb(args.candidate)
        candidate_size = candidate.size
        resized = candidate.resize(image.size, Image.Resampling.LANCZOS)
        a = np.asarray(image)
        b = np.asarray(resized)
        ssim = float(structural_similarity(a, b, channel_axis=2, data_range=255))
        candidate_grid = regional_edge_density(resized)
        diffs = [
            abs(ref["edge_density"] - gen["edge_density"])
            for ref, gen in zip(grid, candidate_grid)
        ]
        audit = [
            "# Fidelity audit",
            "",
            f"- Reference canvas: {width} × {height}",
            f"- Candidate original canvas: {candidate_size[0]} × {candidate_size[1]}",
            f"- Original dimensions match: {candidate_size == image.size}",
            f"- SSIM after resizing candidate to reference dimensions: {ssim:.5f}",
            f"- Mean absolute regional edge-density difference: {float(np.mean(diffs)):.5f}",
            "",
            "## Interpretation",
            "",
            "SSIM is a structural signal, not a complete similarity score. Resizing is used only to compute a comparable structural metric; the original dimension mismatch is reported separately.",
            "Regional edge-density differences are coarse diagnostics and do not establish object identity or protected negative-space preservation.",
            "## Mandatory human checks",
            "",
            "- [ ] Positive-space object positions, scale, and orientation match.",
            "- [ ] Every protected negative-space region remains empty.",
            "- [ ] Layer order and overlaps match.",
            "- [ ] Typography, annotations, margins, and regional density match.",
            "- [ ] No unrequested objects or decorative details were introduced.",
            "- [ ] Spatial and stylistic findings are reported separately.",
            "",
            "A major negative-space or composition violation is a failure even if SSIM is high."
        ]
        (args.output_dir / "fidelity-audit.md").write_text("\n".join(audit) + "\n", encoding="utf-8")
        correction = """# Targeted correction prompt — complete after reviewing the audit

Use the original reference and current reconstruction. Correct only the verified mismatches listed below. Preserve all regions that already match. Do not redesign or add decorative elements.

## Verified spatial mismatches
- [List the exact element, reference position/scale, and candidate error.]

## Verified negative-space violations
- [Identify the protected empty region and what was incorrectly added or changed.]

## Verified style/material mismatches
- [List only observable mismatches.]

## Preserve
- All already-correct object positions, sizes, typography, colors, textures, overlaps, and negative-space regions.

Do not invent corrections for unreviewed or ambiguous regions. Re-run the fidelity audit after applying these targeted changes.
"""
        (args.output_dir / "correction-prompt.md").write_text(correction, encoding="utf-8")

    print(f"Visual analysis written to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
