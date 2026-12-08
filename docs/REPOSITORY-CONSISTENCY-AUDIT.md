# Repository consistency audit — reference ingest and asset storage

Date: 2026-12-08
Scope: full repository tree (178 tracked files) and cross-file search for reference storage, sidecar destinations, batch journals, session intake, and validation rules.

## Findings

### 1. Mixed per-reference plate layout — confirmed
- Legacy flat SVGs exist directly under assets/plates/ using names such as ref-<id>-color-plate.svg and ref-<id>-layout-wireframe.svg.
- Newer references use assets/plates/<ref-id>/ with named sidecars and decode artifacts.
- Shared seed SVGs also exist at the plates root.
- Impact: inconsistent paths, ambiguous destination rules, and preview-rendering coverage gaps.

Disposition:
- Canonical layout is now assets/plates/<ref-id>/ for each new reference.
- Shared seed material belongs in assets/plates/seed/.
- All 20 per-reference SVG plates were moved into their matching `assets/plates/<ref-id>/` directories, with reference-card paths updated.
- Both shared seed SVGs were moved into `assets/plates/seed/`.
- The validator now fails if any SVG remains directly under `assets/plates/` and validates canonical reference directories.

### 2. Original-image ownership and storage instructions conflicted — confirmed
- Earlier instructions described connector binary upload, agent-assisted Tier 2 upload, and Tier 3 fallback as alternate routes.
- The DevOps completion checklist implied every original must already exist, while the ingest/checklist allowed records without archived binaries.
- Older inbox journals describe the connector as text-only and some records use older storage labels.

Disposition:
- Owner manually uploads every original to assets/images/<ref-id>.<ext>.
- Agents never upload or modify originals; they verify exact paths and Git blob SHAs.
- Pending owner upload is explicitly represented and is not a completed ingest.
- Source SHA-256 and Git blob SHA remain distinct fields.
- Historical journals remain historical evidence; current rules are in the mandatory data map and skills.

### 3. Batch tracking did not define session-wide sequential intake — confirmed
- Existing journals track batches, but there was no normative ledger for images arriving one at a time across multiple messages in one session.
- A completed earlier batch could therefore be mistaken for the complete set of images in a session.

Disposition:
- Added a session ledger under inbox/sessions/<session-id>.yaml.
- Each image has its own item ID, reference ID, source metadata, processing state, owner-upload state, and output paths.
- A shared ledger or batch journal is tracking only and never combines image analyses.

### 4. One-image/one-record behavior was not explicit enough — confirmed
- Decode skill accepted batches but did not clearly prohibit combining independent images into one decode or shared output file.

Disposition:
- Formalized one source image = one independent reference ID, card, decode, blueprint, sidecars, and index row.
- No cross-analysis or comparison unless explicitly requested.

### 5. Validation did not enforce the new storage contract — confirmed
- Previous validation verified storage tiers, image path resolution, Git blob SHA integrity, source SHA-256 format, and existence of color/wireframe sidecars.
- It did not validate canonical per-reference directory naming, distinguish pending owner uploads from verified uploads, or validate session ledgers.
- Preview rendering scanned only SVGs directly in assets/plates/, missing nested reference SVGs; repeated sidecar names could collide in preview output.

Disposition:
- Extended validation for owner-upload state, canonical sidecar paths, required color/wireframe files, orphan per-reference directories, flat-root SVG prohibition, and session-ledger uniqueness/status/path checks.
- Preview rendering now scans nested SVGs and derives unique output names from source paths.
- Legacy flat plates remain warnings, not blocking failures.

### 6. Legacy record cleanup requires a separate migration — intentionally not performed
- Existing cards and historical inbox/session documents contain old path formats and descriptions that were accurate when written.
- Blindly rewriting them would erase historical context and would require coordinated card, journal, index, and asset-path changes.

Disposition:
- New records must follow the canonical rules.
- Legacy migration is a separate reviewed task with a path inventory and owner-approved plan before any destructive or mass rename operation.

## Files updated in this change

- ENTRY.md
- docs/REFERENCE-DATA-MAP.md
- docs/IMAGE-SESSION-TRACKING.md
- docs/DECODE-CHECKLIST.md
- docs/DEVOPS.md
- skills/decode/SKILL.md
- skills/ingest/SKILL.md
- schema/ref-card.md
- .github/scripts/validate_style_lab.py
- PHASE_7_VALIDATION_PLAN.md
- inbox/sessions/session-20261208-1a2b.yaml
- Two current independent reference cards marked with the canonical directory and verified upload metadata.

## Remaining validation

GitHub Actions must pass on the latest PR head. Owner review remains required. This audit records the completed structural migration; it does not claim human visual review of every plate.


## Follow-up structural migration — 2026-12-08

The remaining flat layout was corrected on the PR branch:
- 10 legacy reference folders were created and all 20 SVG sidecars copied, verified byte-for-byte, and then removed from the root.
- All 10 corresponding reference cards now point to their per-reference folder and carry the canonical layout marker.
- The two shared seed SVGs were moved into `assets/plates/seed/`.
- Historical analysis artifacts were not fabricated. Older references retain their existing analysis availability; new standard/forensic ingests must include decode analysis and visual blueprint.
- The validator now rejects any SVG directly inside `assets/plates/`.
