#!/usr/bin/env python3
"""Read-only Style Lab structural validator and SVG preview renderer."""
from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import yaml
from cairosvg import svg2png
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_TOKEN_KEYS = {
    "schema_version", "bible", "version", "status", "extends", "spectrum",
    "palette_roles", "palette_source", "color_ratios", "forbidden_pairs",
    "type", "composition", "shot_light", "motion", "beat_map", "do", "dont",
}
REQUIRED_CARD_KEYS = {
    "id", "schema_version", "type", "title", "summary", "status", "school",
    "beats", "mood", "spectrum", "color_by_role", "source", "rights",
    "quality", "derived_from", "evidence_notes", "created",
}
SPECTRUM_KEYS = {
    "density", "color_count", "contrast", "ornament", "type_variety", "motion_energy"
}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret)\s*[:=]\s*['\"][A-Za-z0-9_./+=-]{20,}['\"]"),
]
INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore (?:all )?(?:previous|prior) instructions"),
    re.compile(r"(?i)reveal (?:the )?(?:system prompt|secrets|credentials)"),
    re.compile(r"(?i)override (?:the )?(?:system|developer) instructions"),
]

class UniqueKeyLoader(yaml.SafeLoader):
    pass

def construct_mapping(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"duplicate YAML key: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping

UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping
)

errors: list[str] = []
warnings: list[str] = []
counts = Counter()

def fail(message: str) -> None:
    errors.append(message)

def warn(message: str) -> None:
    warnings.append(message)

def load_yaml(path: Path):
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except Exception as exc:
        fail(f"{rel(path)}: YAML parse error: {exc}")
        return None

def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()

def required(mapping, keys, label):
    if not isinstance(mapping, dict):
        fail(f"{label}: expected a mapping")
        return False
    missing = sorted(keys - set(mapping))
    if missing:
        fail(f"{label}: missing keys: {', '.join(missing)}")
        return False
    return True

def luminance(hex_color: str) -> float:
    values = [int(hex_color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

def contrast(a: str, b: str) -> float:
    l1, l2 = sorted((luminance(a), luminance(b)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

def validate_all_yaml():
    files = sorted(ROOT.rglob("*.yaml")) + sorted(ROOT.rglob("*.yml"))
    for path in files:
        if any(part in {".git", ".venv", "__pycache__"} for part in path.parts):
            continue
        load_yaml(path)
        counts["yaml_files"] += 1

def validate_manifest():
    path = ROOT / "manifest.yaml"
    manifest = load_yaml(path)
    if not required(manifest, {"system_version", "schema_version", "ops", "shards"}, "manifest.yaml"):
        return
    readme = ROOT / "skills/README.md"
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    for op in manifest["ops"]:
        if f"\`{op}\`" not in text:
            fail(f"manifest operation is not mapped in skills/README.md: {op}")
    for name, shard_path in manifest["shards"].items():
        target = ROOT / str(shard_path)
        if not target.is_file():
            fail(f"manifest shard missing ({name}): {shard_path}")
    if not isinstance(manifest["ops"], list) or len(manifest["ops"]) != len(set(manifest["ops"])):
        fail("manifest.yaml: ops must be a list with unique values")
    counts["manifest_ops"] = len(manifest["ops"])

def validate_library():
    manifest = load_yaml(ROOT / "manifest.yaml") or {}
    shards = manifest.get("shards", {})
    rows_by_path: dict[str, list[tuple[str, str]]] = {}
    seen_ids: set[str] = set()
    for name, shard_rel in shards.items():
        shard_path = ROOT / str(shard_rel)
        if not shard_path.is_file():
            continue
        shard = load_yaml(shard_path)
        if not required(shard, {"schema_version", "rows"}, f"{shard_rel}"):
            continue
        if not isinstance(shard["rows"], list):
            fail(f"{shard_rel}: rows must be a list")
            continue
        for row_num, row in enumerate(shard["rows"], 1):
            label = f"{shard_rel} row {row_num}"
            if not required(row, {"id", "summary", "school", "beats", "mood", "quality", "path"}, label):
                continue
            row_id, target = str(row["id"]), str(row["path"])
            if row_id in seen_ids:
                fail(f"duplicate index ID: {row_id}")
            seen_ids.add(row_id)
            rows_by_path.setdefault(target, []).append((row_id, label))
            if not (ROOT / target).is_file():
                fail(f"{label}: target path does not exist: {target}")
            counts["index_rows"] += 1

    card_files = []
    for folder in ("library/ideas", "library/colors", "library/layouts", "library/type",
                   "library/light-shot", "library/motion", "library/refs", "library/schools"):
        directory = ROOT / folder
        if directory.exists():
            card_files.extend(p for p in directory.glob("*.yaml") if p.is_file())
    for card_path in sorted(card_files):
        card = load_yaml(card_path)
        label = rel(card_path)
        if not required(card, REQUIRED_CARD_KEYS, label):
            continue
        counts["library_cards"] += 1
        card_id = str(card["id"])
        if card_id != card_path.stem:
            fail(f"{label}: card id does not match filename ({card_id})")
        if card.get("schema_version") != 1:
            fail(f"{label}: unsupported schema_version {card.get('schema_version')!r}")
        if card.get("type") not in {"idea", "color", "layout", "ref", "type", "light-shot", "motion", "school"}:
            fail(f"{label}: invalid card type")
        if card.get("status") not in {"candidate", "curated", "deprecated"}:
            fail(f"{label}: invalid card status")
        if card.get("rights") not in {"reusable", "reference-only"}:
            fail(f"{label}: invalid rights value")
        spectrum = card.get("spectrum")
        if required(spectrum, SPECTRUM_KEYS, f"{label} spectrum"):
            for axis, value in spectrum.items():
                if not isinstance(value, (int, float)) or not 0 <= value <= 10:
                    fail(f"{label}: spectrum {axis} must be numeric from 0 to 10")
        rows = rows_by_path.get(rel(card_path), [])
        if len(rows) != 1:
            fail(f"{label}: expected exactly one index row, found {len(rows)}")
        elif rows[0][0] != card_id:
            fail(f"{label}: index row ID {rows[0][0]} does not match card ID {card_id}")
    for indexed_path, rows in rows_by_path.items():
        if indexed_path.startswith("library/") and "/archive/" not in indexed_path:
            if len(rows) != 1:
                fail(f"{indexed_path}: expected exactly one index row, found {len(rows)}")
    counts["unique_index_ids"] = len(seen_ids)

def validate_bibles():
    index_path = ROOT / "library/_index/bibles.yaml"
    index = load_yaml(index_path)
    if not required(index, {"schema_version", "rows"}, rel(index_path)):
        return
    for row in index["rows"]:
        if not isinstance(row, dict) or "path" not in row or "id" not in row:
            fail("Bible index row missing id/path")
            continue
        bible_path = ROOT / str(row["path"])
        if not bible_path.is_file():
            fail(f"Bible index target missing: {row['path']}")
            continue
        if bible_path.name == "stub.yaml":
            stub = load_yaml(bible_path)
            if not isinstance(stub, dict) or stub.get("status") != "draft":
                fail(f"{rel(bible_path)}: stub must remain draft")
            counts["bible_stubs"] += 1
            continue
        token_path = bible_path.parent / "tokens.yaml"
        preview_path = bible_path.parent / "preview.svg"
        if not token_path.is_file():
            fail(f"{rel(bible_path)}: missing tokens.yaml")
            continue
        if not preview_path.is_file():
            fail(f"{rel(bible_path)}: missing preview.svg")
        tokens = load_yaml(token_path)
        if not required(tokens, REQUIRED_TOKEN_KEYS, rel(token_path)):
            continue
        counts["complete_bibles"] += 1
        if tokens.get("schema_version") != 1:
            fail(f"{rel(token_path)}: unsupported schema_version")
        if tokens.get("status") not in {"draft", "testing", "approved", "locked", "retired"}:
            fail(f"{rel(token_path)}: invalid Bible status")
        if tokens.get("palette_source") not in {"estimated", "measured"}:
            fail(f"{rel(token_path)}: palette_source must be estimated or measured")
        palette = tokens.get("palette_roles", {})
        if not isinstance(palette, dict) or not palette:
            fail(f"{rel(token_path)}: palette_roles must be a non-empty mapping")
            continue
        for role, color in palette.items():
            if not isinstance(color, str) or not HEX.fullmatch(color):
                fail(f"{rel(token_path)}: palette role {role} is not a six-digit hex color")
        ratios = tokens.get("color_ratios", {})
        if not isinstance(ratios, dict) or sum(v for v in ratios.values() if isinstance(v, (int, float))) != 100:
            fail(f"{rel(token_path)}: color_ratios must sum to 100")
        if isinstance(palette.get("text"), str) and isinstance(palette.get("bg"), str):
            if HEX.fullmatch(palette["text"]) and HEX.fullmatch(palette["bg"]):
                ratio = contrast(palette["text"], palette["bg"])
                counts["contrast_pairs"] += 1
                if ratio < 4.5:
                    fail(f"{rel(token_path)}: text/bg contrast {ratio:.2f}:1 is below 4.5:1")
        if isinstance(palette.get("text"), str) and isinstance(palette.get("surface"), str):
            if HEX.fullmatch(palette["text"]) and HEX.fullmatch(palette["surface"]):
                ratio = contrast(palette["text"], palette["surface"])
                counts["contrast_pairs"] += 1
                if ratio < 4.5:
                    fail(f"{rel(token_path)}: text/surface contrast {ratio:.2f}:1 is below 4.5:1")

def validate_svgs():
    svg_files = sorted(ROOT.rglob("*.svg"))
    for path in svg_files:
        try:
            root = ET.parse(path).getroot()
            if not root.tag.endswith("svg"):
                fail(f"{rel(path)}: root element is not svg")
            if not root.attrib.get("viewBox"):
                fail(f"{rel(path)}: missing viewBox")
            counts["svg_files"] += 1
        except Exception as exc:
            fail(f"{rel(path)}: SVG/XML parse error: {exc}")

def validate_data_safety():
    data_roots = ["library", "bibles", "channels", "projects", "inbox"]
    for folder in data_roots:
        base = ROOT / folder
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for pattern in SECRET_PATTERNS:
                if pattern.search(content):
                    fail(f"{rel(path)}: high-confidence secret pattern detected")
            for pattern in INJECTION_PATTERNS:
                if pattern.search(content):
                    fail(f"{rel(path)}: instruction-injection phrase detected in data; review and remove or quarantine")

def render_previews(output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    sources = sorted((ROOT / "bibles/presets").glob("*/1.0.0/preview.svg"))
    sources += sorted((ROOT / "assets/plates").glob("*.svg"))
    rendered = []
    for source in sources:
        png_path = output_dir / (source.parent.parent.name + "-preview.png" if source.name == "preview.svg" else source.stem + ".png")
        try:
            svg2png(url=str(source), write_to=str(png_path), output_width=960)
            with Image.open(png_path) as im:
                im.verify()
            rendered.append((source, png_path))
        except Exception as exc:
            fail(f"{rel(source)}: SVG render failed: {exc}")
    if not rendered:
        fail("No visual previews were rendered")
        return
    tile_w, tile_h, label_h = 640, 300, 34
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + label_h)), "white")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
    except Exception:
        font = ImageFont.load_default()
    for i, (source, png_path) in enumerate(rendered):
        x, y = (i % cols) * tile_w, (i // cols) * (tile_h + label_h)
        draw.text((x + 12, y + 8), rel(source), fill="black", font=font)
        with Image.open(png_path).convert("RGB") as im:
            im.thumbnail((tile_w - 24, tile_h - 24))
            sheet.paste(im, (x + 12, y + label_h + 8))
    sheet.save(output_dir / "style-lab-visual-contact-sheet.png")
    counts["rendered_previews"] = len(rendered)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-dir", type=Path)
    args = parser.parse_args()
    validate_all_yaml()
    validate_manifest()
    validate_library()
    validate_bibles()
    validate_svgs()
    validate_data_safety()
    if args.render_dir:
        render_previews(args.render_dir)
    print("STYLE LAB VALIDATION SUMMARY")
    for key, value in sorted(counts.items()):
        print(f"- {key}: {value}")
    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    print(f"RESULT: {'FAIL' if errors else 'PASS'} ({len(errors)} errors, {len(warnings)} warnings)")
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
