# Skill: Ingest visual references

## Purpose
Turn owner-supplied references into traceable, searchable library records without losing provenance, rights, or safety context.

## Inputs
- Owner-supplied image(s), PDF, GIF, or source URL.
- Optional title, creator, source, license, and story context.
- Batch size: maximum 5 images per batch.

## Steps
1. **Receive and journal.** Create or update an inbox journal for each batch of up to five. Record filenames, source details, and processing status.
2. **Safety gate.** Inspect the image before filing. If secrets, tokens, keys, personal data, or sensitive information appear, stop and flag; do not save. Never identify real people.
3. **Duplicate check.** Compare blob SHA when available; otherwise compare title, source, and tags. Ask before filing a likely lookalike.
4. **Decode.** Follow `skills/decode/SKILL.md` in standard mode by default. For every standard/forensic decode intended for reconstruction, create both the positive-space and negative-space maps plus the density/geometry summary required by `skills/decode/RECONSTRUCTION-FIDELITY.md`. Preserve exact text and uncertainty flags. Do not treat empty regions as gaps to be filled.
5. **Rights decision.** Owner-original or owner-licensed only when supported. Web, stock, copyrighted, or uncertain sources default to `reference-only`; store principles, not reproductions.
6. **Choose image storage tier.**
   - Tier 1: connector accepts binary; store at `assets/images/<ref-id>.<ext>`.
   - Tier 2: text-only connector; ask owner to upload exact named file through GitHub web UI, then write sidecar.
   - Tier 3: neither path works; store full decode, source URL/description, SVG color plate, and wireframe in `assets/plates/`.
   Record `image_stored: tier1|tier2|tier3` on every ref card. Target <=1 MB; if larger, downscale only if supported and note original location. Never use Git LFS.
7. **Always create text assets.** Produce an SVG color plate and layout wireframe even when the original image is stored at Tier 1. When reconstruction is intended, the wireframe must show protected negative-space regions as well as occupied elements.
8. **Create records.** Generate a ref card and, where useful, derived color, layout, and idea cards. Each derived card gets a new ID and `derived_from` lineage. Populate spatial map fields in the ref card when applicable.
9. **Index last.** Write all cards and assets first, then update the appropriate index shard last. Keep each shard at about 200 rows maximum.
10. **Review and PR.** Re-read every written file, verify paths and IDs, and open a branch/PR. Never push directly to main.
11. **Resume.** Update the inbox journal with completed, pending, and blocked items so a later agent can resume without guessing.

## Outputs
Ref card, optional derived cards, SVG plate, wireframe, index rows, and an inbox journal. All claims carry evidence labels.

## Failure handling
Stop on sensitive data. If binary upload is unsupported, use Tier 2 or Tier 3; never pretend an image was stored. If a write fails, stop and report the last verified item. Warn that EXIF/GPS metadata may remain if bytes cannot be processed.

## Examples
- Five supplied references become five ref cards, selected derived cards, one batch journal, and shard updates after all cards are written.
- A copyrighted magazine cover is decoded for layout principles and stored as reference-only, not reproduced as a new library asset.
