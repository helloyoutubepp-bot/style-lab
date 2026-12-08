# Skill: Ingest visual references

## Purpose
Turn owner-supplied references into traceable, searchable library records without losing provenance, rights, or safety context.

## Mandatory rules
- Read `docs/REFERENCE-DATA-MAP.md` and `docs/IMAGE-SESSION-TRACKING.md` before every ingest. They are mandatory and govern destinations, ownership handoff, and session tracking.
- One source image = one independent reference record and one independent decode. Never combine multiple images into one analysis, blueprint, prompt, card, or sidecar set. A shared batch/session journal is tracking metadata only.
- The owner manually uploads original reference images to GitHub unless the safety/privacy gate requires the source to be withheld. Agents must never upload, replace, rename, move, recompress, or overwrite original image binaries. They may verify the owner's upload and record its exact path and Git blob SHA.
- An original-image upload is pending until the exact repository path and blob are verified. If an original is withheld for privacy, record `withheld_privacy`; do not request or archive the sensitive source. Do not claim ingestion is complete while an ordinary owner upload remains pending.

## Inputs
- Owner-supplied image(s), PDF, GIF, or source URL.
- Optional title, creator, source, license, and story context.
- Batch size: maximum 5 images per batch. The limit applies to one intake batch, not the number of uploads that may arrive over a longer session.

## Steps
1. **Receive and journal.** Register every image in the active session ledger immediately, even when uploads arrive one at a time. Create or update a batch journal for each intake batch of up to five. Record a distinct item row and status for every image. Never assume a later upload belongs to an already decoded image.
2. **Safety gate.** Inspect the image before filing. If secrets, tokens, keys, personal data, or sensitive information appear, stop and flag; do not save. Never identify real people.
3. **Duplicate check.** Compare blob SHA when available; otherwise compare title, source, and tags. Ask before filing a likely lookalike.
4. **Decode.** Follow `skills/decode/SKILL.md` in standard mode by default. For every standard/forensic decode intended for reconstruction, create both the positive-space and negative-space maps plus the density/geometry summary required by `skills/decode/RECONSTRUCTION-FIDELITY.md`. Preserve exact text and uncertainty flags. Do not treat empty regions as gaps to be filled.
5. **Rights decision.** Owner-original or owner-licensed only when supported. Web, stock, copyrighted, or uncertain sources default to `reference-only`; store principles, not reproductions.
6. **Owner-managed original upload.** First apply the safety/privacy decision. If the original must be withheld, do not request an upload; record `image_stored: tier3`, `image_upload_status: withheld_privacy`, an empty `image_path`, null `blob_sha`, and the reason. Otherwise, assign the reference ID and tell the owner the exact expected filename `assets/images/<ref-id>.<ext>`. The owner manually uploads the original through GitHub. Re-read the repository tree and verify the exact file exists before recording `image_path`, `image_stored: tier2`, and the Git blob SHA. Until verified, record `image_stored: tier3`, `image_upload_status: pending_owner_upload`, an empty `image_path`, and null `blob_sha`; this is an incomplete/pending record, not a completed ingest. Do not create a substitute original. Never use Git LFS. The owner may upload later; resume by matching the pending reference ID and source SHA-256.
7. **Create per-reference assets.** Always create the SVG color plate and layout wireframe in `assets/plates/<ref-id>/`. For standard/forensic decodes also save `decode-analysis.md` and `visual-blueprint.json`; save `reconstruction-prompt.md` only when reconstruction is intended. Never place per-reference files directly in the `assets/plates/` root. When reconstruction is intended, the wireframe must show protected negative-space regions.
8. **Create records.** Generate a ref card and, where useful, derived color, layout, and idea cards. Each derived card gets a new ID and `derived_from` lineage. Populate spatial map fields in the ref card when applicable.
9. **Index last.** Write all cards and assets first, then update the appropriate index shard last. Keep each shard at about 200 rows maximum.
10. **Review and PR.** Re-read every written file, verify paths and IDs, and open a branch/PR. Never push directly to main.
11. **Resume.** Update the inbox journal with completed, pending, and blocked items so a later agent can resume without guessing.

## Outputs
Ref card, optional derived cards, SVG plate, wireframe, index rows, and an inbox journal. All claims carry evidence labels.

## Failure handling
Stop on sensitive data. If binary upload is unsupported, use Tier 2 or Tier 3; never pretend an image was stored. If a write fails, stop and report the last verified item. Warn that EXIF/GPS metadata may remain if bytes cannot be processed.

## Examples
- Five supplied references become five independent ref cards and five separate per-reference asset folders, selected derived cards, one shared batch journal with five item rows, and shard updates after all cards are written.
- If five images arrive individually over one session, the session ledger must still register five independent image items and the same one-image/one-record rule applies.
- A copyrighted magazine cover is decoded for layout principles and stored as reference-only, not reproduced as a new library asset.
