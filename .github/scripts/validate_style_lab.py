#!/usr/bin/env python3
"""Read-only Style Lab structural validator and SVG preview renderer."""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from html import escape as xml_escape
from textwrap import wrap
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
        if f"`{op}`" not in text:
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

def validate_reference_storage():
    """Validate every reference card against its actual repository assets."""
    refs_dir = ROOT / "library/refs"
    for card_path in sorted(refs_dir.glob("ref-*.yaml")):
        card = load_yaml(card_path)
        label = rel(card_path)
        if not isinstance(card, dict) or card.get("type") != "ref":
            continue
        required_storage = {
            "image_path", "image_stored", "blob_sha", "source_url", "source_title",
            "creator", "license", "decode_mode", "privacy_review", "assets",
        }
        missing = sorted(required_storage - set(card))
        if missing:
            fail(f"{label}: missing reference storage/provenance fields: {', '.join(missing)}")
        tier = card.get("image_stored")
        image_path = card.get("image_path")
        blob_sha = card.get("blob_sha")
        if tier not in {"tier1", "tier2", "tier3"}:
            fail(f"{label}: image_stored must be tier1, tier2, or tier3")
        elif tier in {"tier1", "tier2"}:
            if not isinstance(image_path, str) or not image_path.strip():
                fail(f"{label}: {tier} requires a non-empty image_path")
            else:
                target = (ROOT / image_path).resolve()
                try:
                    target.relative_to(ROOT.resolve())
                except ValueError:
                    fail(f"{label}: image_path escapes repository root")
                    target = None
                if target is not None and not target.is_file():
                    fail(f"{label}: image_path does not resolve to a repository file: {image_path}")
                elif target is not None:
                    if target.stat().st_size > 1_000_000:
                        warn(f"{label}: image exceeds the 1 MB target ({target.stat().st_size} bytes)")
                    data = target.read_bytes()
                    actual_sha = hashlib.sha1(
                        b"blob " + str(len(data)).encode("ascii") + b"\0" + data
                    ).hexdigest()
                    if not isinstance(blob_sha, str) or blob_sha != actual_sha:
                        fail(f"{label}: blob_sha does not match Git blob content for {image_path}")
            if tier == "tier2" and isinstance(image_path, str) and not image_path.startswith("assets/images/"):
                fail(f"{label}: tier2 image_path must be under assets/images/")
        elif tier == "tier3":
            if image_path not in ("", None):
                fail(f"{label}: tier3 must not claim a repository image_path")
            if blob_sha is not None:
                fail(f"{label}: tier3 must not use blob_sha for an unarchived original; use source_sha256 for source-byte provenance")
        upload_status = card.get("image_upload_status")
        asset_layout = card.get("asset_layout")
        if upload_status is not None:
            if upload_status not in {"pending_owner_upload", "verified", "withheld_privacy"}:
                fail(f"{label}: image_upload_status must be pending_owner_upload, verified, or withheld_privacy")
            elif upload_status == "pending_owner_upload":
                if tier != "tier3" or image_path not in ("", None) or blob_sha is not None:
                    fail(f"{label}: pending owner upload requires tier3, empty image_path, and null blob_sha")
            elif upload_status == "verified":
                if tier != "tier2" or not isinstance(image_path, str) or not image_path.startswith("assets/images/"):
                    fail(f"{label}: verified owner upload requires tier2 and an assets/images path")
            elif upload_status == "withheld_privacy":
                if tier != "tier3" or image_path not in ("", None) or blob_sha is not None:
                    fail(f"{label}: privacy-withheld originals must remain tier3 with empty image_path and null blob_sha")
        if asset_layout not in {"per-reference-directory-v1", "legacy-flat-v0"}:
            fail(f"{label}: asset_layout must explicitly identify canonical or legacy storage")
        elif asset_layout == "legacy-flat-v0":
            warn(f"{label}: legacy flat asset layout; migrate only through a separately reviewed plan")
        source_sha256 = card.get("source_sha256")
        if source_sha256 is not None and (
            not isinstance(source_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", source_sha256)
        ):
            fail(f"{label}: source_sha256 must be a 64-character lowercase SHA-256")
        sidecars = card.get("assets", {})
        if not isinstance(sidecars, dict):
            fail(f"{label}: assets must be a mapping with color_plate and layout_wireframe")
        else:
            for key in ("color_plate", "layout_wireframe"):
                sidecar = sidecars.get(key)
                if not isinstance(sidecar, str) or not sidecar:
                    fail(f"{label}: missing assets.{key} path")
                elif not (ROOT / sidecar).is_file():
                    fail(f"{label}: assets.{key} does not resolve: {sidecar}")
                elif asset_layout == "per-reference-directory-v1":
                    expected_prefix = f"assets/plates/{card.get('id')}/"
                    expected_name = "color-plate.svg" if key == "color_plate" else "layout-wireframe.svg"
                    if not sidecar.startswith(expected_prefix) or Path(sidecar).name != expected_name:
                        fail(f"{label}: assets.{key} must be {expected_prefix}{expected_name}")
        if asset_layout == "per-reference-directory-v1":
            ref_dir = ROOT / "assets/plates" / str(card.get("id"))
            # Historical references may predate reconstruction-grade analysis files.
            # New standard/forensic ingests require decode-analysis and visual-blueprint in the ingest skill.
            for required_name in ("color-plate.svg", "layout-wireframe.svg"):
                if not (ref_dir / required_name).is_file():
                    fail(f"{label}: canonical per-reference directory missing {required_name}")
        artifacts = card.get("reconstruction_artifacts", {})
        if artifacts:
            if not isinstance(artifacts, dict):
                fail(f"{label}: reconstruction_artifacts must be a mapping")
            else:
                expected_prefix = f"assets/plates/{card.get('id')}/"
                for artifact_name, artifact_path in artifacts.items():
                    if artifact_path in ("", None):
                        continue
                    if not isinstance(artifact_path, str) or not artifact_path.startswith(expected_prefix):
                        fail(f"{label}: reconstruction_artifacts.{artifact_name} must be stored under {expected_prefix}")
                    elif not (ROOT / artifact_path).is_file():
                        fail(f"{label}: reconstruction_artifacts.{artifact_name} does not resolve: {artifact_path}")
        counts["reference_storage_cards"] += 1

    # Root-level per-reference plates are legacy only; prevent new records from using the mixed layout.
    plates_root = ROOT / "assets/plates"
    for path in plates_root.glob("*.svg"):
        fail(f"{rel(path)}: SVG files are not allowed directly in assets/plates/; place shared plates in seed/ and reference plates in <ref-id>/")
    legacy_analysis_root = ROOT / "library/analysis"
    if legacy_analysis_root.exists() and any(p.is_file() for p in legacy_analysis_root.rglob("*")):
        fail("library/analysis contains per-reference analysis artifacts; store them under assets/plates/<ref-id>/")
    known_ids = {p.stem for p in refs_dir.glob("ref-*.yaml")}
    for directory in plates_root.iterdir():
        if directory.is_dir() and directory.name.startswith("ref-") and directory.name not in known_ids:
            fail(f"{rel(directory)}: per-reference asset directory has no matching canonical ref card")


def validate_session_ledgers():
    """Validate sequential and multi-image session ledgers when present."""
    inbox_root = ROOT / "inbox"
    for child in inbox_root.iterdir() if inbox_root.exists() else []:
        if child.is_file() and child.name != ".gitkeep":
            fail(f"{rel(child)}: intake journals must be stored under inbox/batches/")
        elif child.is_dir() and child.name not in {"batches", "sessions"}:
            fail(f"{rel(child)}: inbox root may contain only batches/ and sessions/")
    sessions = ROOT / "inbox/sessions"
    if not sessions.exists():
        return
    for ledger_path in sorted(sessions.glob("*.yaml")):
        ledger = load_yaml(ledger_path)
        label = rel(ledger_path)
        if not required(ledger, {"session_id", "opened", "status", "items"}, label):
            continue
        if ledger.get("status") not in {"active", "complete", "blocked"}:
            fail(f"{label}: invalid session status")
        if not isinstance(ledger.get("items"), list):
            fail(f"{label}: items must be a list")
            continue
        seen_items, seen_refs = set(), set()
        for item in ledger["items"]:
            if not required(item, {"item_id", "reference_id", "received_order", "source_filename", "decode_status", "owner_upload_status", "image_path"}, label + " item"):
                continue
            if item["item_id"] in seen_items or item["reference_id"] in seen_refs:
                fail(f"{label}: duplicate session item or reference ID; each image needs an independent item")
            seen_items.add(item["item_id"])
            seen_refs.add(item["reference_id"])
            if item.get("decode_status") not in {"not_started", "in_progress", "decoded", "blocked"}:
                fail(f"{label}: invalid decode_status for {item['item_id']}")
            if item.get("owner_upload_status") not in {"pending_owner_upload", "verified", "withheld_privacy"}:
                fail(f"{label}: invalid owner_upload_status for {item['item_id']}")
            if item.get("owner_upload_status") == "verified":
                image_path = item.get("image_path")
                if not isinstance(image_path, str) or not image_path.startswith("assets/images/") or not (ROOT / image_path).is_file():
                    fail(f"{label}: verified owner image path missing for {item['item_id']}")
            elif item.get("owner_upload_status") in {"pending_owner_upload", "withheld_privacy"}:
                if item.get("image_path") not in ("", None):
                    fail(f"{label}: pending or privacy-withheld image must not claim a repository image path for {item['item_id']}")
        counts["session_ledgers"] += 1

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
    sources += sorted((ROOT / "assets/plates").rglob("*.svg"))
    rendered = []
    for source in sources:
        if source.name == "preview.svg":
            png_name = source.parent.parent.name + "-preview.png"
        else:
            # Include the relative directory to prevent same-named sidecars in different refs overwriting each other.
            png_name = rel(source).replace("/", "__").rsplit(".", 1)[0] + ".png"
        png_path = output_dir / png_name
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

    def contact_sheet(items, destination: Path, tile_w: int, tile_h: int):
        cols = 2
        label_h = 34
        rows = (len(items) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tile_w, rows * (tile_h + label_h)), "white")
        draw = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 16)
        except Exception:
            font = ImageFont.load_default()
        for i, (label, png_path) in enumerate(items):
            x, y = (i % cols) * tile_w, (i // cols) * (tile_h + label_h)
            draw.text((x + 10, y + 8), label, fill="black", font=font)
            with Image.open(png_path) as source_image:
                im = source_image.convert("RGB")
                im.thumbnail((tile_w - 20, tile_h - 20))
                sheet.paste(im, (x + 10, y + label_h + 8))
        sheet.save(destination)

    contact_sheet(
        [(rel(source), png) for source, png in rendered],
        output_dir / "style-lab-visual-contact-sheet.png", 640, 300
    )
    counts["rendered_previews"] = len(rendered)

    # Generate synthetic, non-factual test frames from each Bible's role tokens.
    # These fixtures test rendering and aspect-safe composition; they are not production storyboards.
    beats = ["hook", "dialogue", "action", "emotional", "reveal", "title_card", "end_card"]
    frame_groups = {}
    for token_path in sorted((ROOT / "bibles/presets").glob("*/1.0.0/tokens.yaml")):
        tokens = yaml.load(token_path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        if not isinstance(tokens, dict):
            continue
        slug = str(tokens.get("bible", token_path.parent.parent.name))
        palette = tokens.get("palette_roles", {})
        bg = palette.get("bg", "#F1EBDD")
        surface = palette.get("surface", "#FFFFFF")
        text_color = palette.get("text", "#17191C")
        primary = palette.get("primary", "#244A5C")
        accent = palette.get("accent", "#A8322B")
        shadow = palette.get("shadow", "#B7B0A3")
        highlight = palette.get("highlight", "#F2C14E")
        type_tokens = tokens.get("type", {})
        heading_font = xml_escape(str(type_tokens.get("heading", {}).get("family", "sans-serif")))
        body_font = xml_escape(str(type_tokens.get("body", {}).get("family", "sans-serif")))
        beat_map = tokens.get("beat_map", {})
        for aspect, width, height in [("16x9", 1920, 1080), ("9x16", 1080, 1920)]:
            group_items = []
            for beat in beats:
                concept = str(beat_map.get(beat, beat.replace("_", " ").title()))
                max_chars = 19 if aspect == "16x9" else 20
                lines = wrap(concept, width=max_chars)[:3] or [beat.title()]
                margin = int(width * (0.08 if aspect == "16x9" else 0.10))
                title_size = 56 if aspect == "16x9" else 60
                line_gap = int(title_size * 1.18)
                title_y = int(height * (0.29 if aspect == "16x9" else 0.27))
                title_x = margin
                title_svg = "".join(
                    f'<text x="{title_x}" y="{title_y + i * line_gap}" font-family="{heading_font},Arial,sans-serif" font-size="{title_size}" font-weight="700" fill="{text_color}">{xml_escape(line)}</text>'
                    for i, line in enumerate(lines)
                )
                if aspect == "16x9":
                    card_x, card_y = int(width * 0.57), int(height * 0.27)
                    card_w, card_h = int(width * 0.34), int(height * 0.48)
                    meta_y = int(height * 0.12)
                    footer_y = int(height * 0.88)
                else:
                    card_x, card_y = int(width * 0.10), int(height * 0.52)
                    card_w, card_h = int(width * 0.80), int(height * 0.27)
                    meta_y = int(height * 0.10)
                    footer_y = int(height * 0.88)

                # Explicit geometry checks for the declared aspect-safe margins.
                estimated_title_width = max(len(line) for line in lines) * title_size * 0.62
                estimated_title_bottom = title_y + (len(lines) - 1) * line_gap + title_size
                if card_x < margin or card_x + card_w > width - margin:
                    fail(f"synthetic frame safe-area failure ({slug}/{beat}/{aspect}): artifact exceeds horizontal inset")
                if footer_y + 26 > height - int(height * (0.08 if aspect == "16x9" else 0.10)):
                    fail(f"synthetic frame safe-area failure ({slug}/{beat}/{aspect}): footer exceeds bottom reserve")
                if aspect == "16x9" and title_x + estimated_title_width > card_x - int(width * 0.025):
                    fail(f"synthetic frame collision ({slug}/{beat}/{aspect}): title enters artifact column")
                if aspect == "9x16" and estimated_title_bottom > card_y - int(height * 0.03):
                    fail(f"synthetic frame collision ({slug}/{beat}/{aspect}): title enters artifact zone")
                counts["safe_area_checks"] += 1

                shapes = [
                    f'<rect width="{width}" height="{height}" fill="{bg}"/>',
                    f'<rect x="{margin}" y="{int(height*0.055)}" width="{int(width*0.075)}" height="14" fill="{accent}"/>',
                    f'<text x="{margin}" y="{meta_y}" font-family="{body_font},Arial,sans-serif" font-size="24" letter-spacing="3" fill="{primary}">STYLE LAB / {xml_escape(slug.upper())}</text>',
                    title_svg,
                    f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="10" fill="{shadow}" opacity=".35"/>',
                    f'<rect x="{card_x}" y="{card_y-12}" width="{card_w}" height="{card_h}" rx="10" fill="{surface}" stroke="{primary}" stroke-opacity=".45" stroke-width="3"/>',
                    f'<text x="{card_x+42}" y="{card_y+70}" font-family="{body_font},Arial,sans-serif" font-size="28" font-weight="700" fill="{primary}">{xml_escape(beat.replace("_"," ").upper())} / TEST FRAME</text>',
                    f'<rect x="{card_x+42}" y="{card_y+100}" width="{int(card_w*.70)}" height="8" fill="{primary}" opacity=".55"/>',
                    f'<rect x="{card_x+42}" y="{card_y+138}" width="{int(card_w*.83)}" height="7" fill="{primary}" opacity=".45"/>',
                    f'<rect x="{card_x+42}" y="{card_y+170}" width="{int(card_w*.58)}" height="7" fill="{shadow}" opacity=".55"/>',
                    f'<rect x="{card_x+42}" y="{card_y+int(card_h*.61)}" width="{int(card_w*.28)}" height="{int(card_h*.18)}" rx="5" fill="{primary}"/>',
                    f'<rect x="{card_x+int(card_w*.73)}" y="{card_y+int(card_h*.61)}" width="{int(card_w*.17)}" height="{int(card_h*.18)}" rx="5" fill="{highlight}"/>',
                    f'<text x="{margin}" y="{footer_y}" font-family="{body_font},Arial,sans-serif" font-size="22" fill="{text_color}">SYNTHETIC TEST FRAME · PLACEHOLDER DATA · NOT PRODUCTION ART</text>',
                ]
                if beat == "dialogue":
                    shapes.append(f'<text x="{card_x+60}" y="{card_y+int(card_h*.48)}" font-family="{heading_font},Georgia,serif" font-size="76" fill="{accent}">“ ”</text>')
                    shapes.append(f'<text x="{card_x+60}" y="{card_y+int(card_h*.90)}" font-family="{body_font},Arial,sans-serif" font-size="20" fill="{text_color}">ATTRIBUTION / SOURCE LABEL</text>')
                elif beat == "action":
                    for step in range(3):
                        cx = card_x + int(card_w*(.22 + step*.28))
                        cy = card_y + int(card_h*.48)
                        shapes.append(f'<circle cx="{cx}" cy="{cy}" r="30" fill="{accent if step == 1 else primary}"/>')
                        shapes.append(f'<text x="{cx}" y="{cy+9}" text-anchor="middle" font-family="Arial,sans-serif" font-size="24" fill="{surface}">{step+1}</text>')
                elif beat == "emotional":
                    shapes.append(f'<circle cx="{card_x+int(card_w*.82)}" cy="{card_y+int(card_h*.32)}" r="{int(card_h*.16)}" fill="{highlight}" opacity=".8"/>')
                elif beat == "reveal":
                    shapes.append(f'<rect x="{card_x+int(card_w*.68)}" y="{card_y+int(card_h*.20)}" width="{int(card_w*.20)}" height="12" fill="{accent}"/>')
                    shapes.append(f'<text x="{card_x+42}" y="{card_y+int(card_h*.90)}" font-family="{body_font},Arial,sans-serif" font-size="20" fill="{text_color}">SOURCE / RECORD IDENTIFIER</text>')
                elif beat == "title_card":
                    shapes.append(f'<rect x="{margin}" y="{int(height*.76)}" width="{int(width*.16)}" height="12" fill="{accent}"/>')
                svg = (
                    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
                    + "".join(shapes) + "</svg>"
                )
                frame_dir = output_dir / "frames" / slug / aspect
                frame_dir.mkdir(parents=True, exist_ok=True)
                svg_path = frame_dir / f"{beat}.svg"
                png_path = frame_dir / f"{beat}.png"
                svg_path.write_text(svg, encoding="utf-8")
                try:
                    svg2png(bytestring=svg.encode("utf-8"), write_to=str(png_path))
                    with Image.open(png_path) as im:
                        im.verify()
                    group_items.append((f"{slug} · {beat} · {aspect}", png_path))
                    counts["generated_test_frames"] += 1
                except Exception as exc:
                    fail(f"synthetic frame render failed ({slug}/{beat}/{aspect}): {exc}")
            frame_groups[(slug, aspect)] = group_items

    for (slug, aspect), items in frame_groups.items():
        if len(items) != len(beats):
            fail(f"{slug} {aspect}: expected {len(beats)} rendered beat frames, found {len(items)}")
            continue
        sheet_path = output_dir / f"{slug}-seven-beat-{aspect}-contact-sheet.png"
        contact_sheet(items, sheet_path, 640, 360)
        counts["beat_contact_sheets"] += 1

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-dir", type=Path)
    args = parser.parse_args()
    validate_all_yaml()
    validate_manifest()
    validate_library()
    validate_reference_storage()
    validate_session_ledgers()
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
