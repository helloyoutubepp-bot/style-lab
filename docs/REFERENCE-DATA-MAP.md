# Reference data map and ownership contract

This document is mandatory for every agent before decoding, ingesting, filing, repairing, or validating reference images. It is the canonical map of where each kind of information belongs.

## Non-negotiable ownership rule

The owner manually uploads each original reference image to GitHub unless the safety/privacy gate requires it to be withheld. Agents do not upload, rename, move, recompress, overwrite, or replace original image binaries. Agents may inspect the repository tree, verify an owner-uploaded file, and record its exact path and Git blob SHA. A missing original is either a pending owner action or an explicitly documented privacy/safety withholding; never fabricate or silently substitute an asset.

## One source image, one record

Every independent source image receives exactly one immutable ref-<yyyymmdd>-<4hex> ID and its own:
- canonical card: library/refs/<ref-id>.yaml
- original binary, after owner upload: assets/images/<ref-id>.<ext>
- per-reference asset directory: assets/plates/<ref-id>/
- decode analysis: assets/plates/<ref-id>/decode-analysis.md
- visual blueprint: assets/plates/<ref-id>/visual-blueprint.json
- color plate: assets/plates/<ref-id>/color-plate.svg
- layout wireframe: assets/plates/<ref-id>/layout-wireframe.svg
- reconstruction prompt, only when requested: assets/plates/<ref-id>/reconstruction-prompt.md
- optional fidelity audit/correction prompt, only when a candidate reconstruction is supplied: `assets/plates/<ref-id>/tests/<test-id>/`
- exactly one row in the appropriate index shard

A batch or session journal is a tracking artifact only. It never substitutes for the individual card, decode, blueprint, prompt, or sidecars. Do not compare images or create a combined analysis unless the owner explicitly requests comparison.

## Data ownership and destination map

| Information | Canonical destination | Rule |
|---|---|---|
| Original image bytes | assets/images/<ref-id>.<ext> | Owner uploads manually; agent verifies only |
| Original filename, source SHA-256, dimensions, source/provenance, creator, rights | library/refs/<ref-id>.yaml | Preserve source facts and uncertainty |
| Repository image path and Git blob SHA | Reference card | Populate only after exact uploaded file is verified |
| Structured observations, transcription, confidence, limitations | assets/plates/<ref-id>/decode-analysis.md | One image only |
| Normalized positive/negative space, density, palette, layers | assets/plates/<ref-id>/visual-blueprint.json | One image only; validate against JSON schema |
| Color swatches and semantic roles | assets/plates/<ref-id>/color-plate.svg | Derived from this image only |
| Spatial layout and protected empty regions | assets/plates/<ref-id>/layout-wireframe.svg | Derived from this image only |
| Ready-to-use recreation instructions | assets/plates/<ref-id>/reconstruction-prompt.md | Only when reconstruction is intended |
| Derived reusable color/layout/idea knowledge | library/colors/, library/layouts/, library/ideas/ | New ID and derived_from lineage |
| Per-image intake and processing state | Active session ledger and batch journal | Tracking only; one item row per image |
| Search/discovery pointer | One library/_index/<shard>.yaml row | Update last; card remains source of truth |

## Canonical directory layout

~~~text
assets/
  images/
    <ref-id>.<ext>                 # owner-uploaded original
  plates/
    seed/
      editorial-color-plate.svg
      layout-wireframe.svg
    <ref-id>/
      decode-analysis.md
      visual-blueprint.json
      color-plate.svg
      layout-wireframe.svg
      reconstruction-prompt.md    # only when applicable
      fidelity-audit.md            # only when candidate supplied
      correction-prompt.md         # only when candidate supplied (test folder)
      tests/
        <test-id>/
          decode-analysis.md        # test-specific analysis, if applicable
          visual-blueprint.json    # test-specific blueprint, if applicable
          reconstruction-prompt.md
          fidelity-audit.md
          correction-prompt.md
~~~

Do not create SVG or per-reference files directly in assets/plates/. Shared seed assets belong in assets/plates/seed/. Each reference directory must contain only that reference's artifacts. Test-specific reconstruction runs belong in `tests/<test-id>/` beneath the same reference directory; do not put reference analysis in a global `library/analysis/` tree. Never place two images' decodes in one file or one reference directory.

## Owner upload lifecycle

1. Assign the reference ID and tell the owner the exact destination filename.
2. Continue the decode and create independent text artifacts if the source image is accessible in the current session.
3. If the safety gate requires the original to be withheld, use `image_stored: tier3`, `image_upload_status: withheld_privacy`, empty `image_path`, and null `blob_sha`; do not request the sensitive original. Otherwise, until the owner uploads the original and the exact repository file is verified, card fields are: image_stored: tier3, image_upload_status: pending_owner_upload, image_path: "", blob_sha: null.
4. After verification, update to image_stored: tier2, image_upload_status: verified, exact image_path, and the Git blob SHA. Do not use the source SHA-256 as the Git blob SHA; they are different identifiers.
5. Only then may the original-image storage step be marked complete. Do not change or re-encode the owner's binary.

## Legacy records

All existing per-reference plate SVGs are migrated into assets/plates/<ref-id>/. New and migrated records use the same directory convention. Historical decode-analysis and visual-blueprint files are retained where they already existed; do not fabricate missing historical analyses. New standard/forensic ingests must include both files.

## Conflict resolution

If a card, journal, index, skill, or validator disagrees about a path or ownership rule, follow this map and the owner's current instruction; flag the conflicting source and update it in a reviewed PR. Never guess a destination.
