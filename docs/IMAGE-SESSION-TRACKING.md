# Image session tracking and independent intake

This document is mandatory whenever the owner supplies one or more reference images for decoding or ingestion.

## Session-level rule

Track all reference images received during one working session, regardless of whether they arrive:
- together in one multi-image upload; or
- one at a time across multiple messages in the same session.

Every newly received image creates a new independent session item immediately. Do not close the intake set after the first upload or assume later images are duplicates or part of a prior image. At each new upload, reconcile the active ledger against all images actually supplied in the session.

## Independent processing

For each item, independently assign/recover its reference ID, inspect safety and provenance, calculate/record source SHA-256 when bytes are available, decode, create the reference card, create its own per-reference directory and artifacts, and create exactly one index row. Never combine two images into one analysis, blueprint, prompt, card, or asset folder. No cross-image comparison unless explicitly requested.

## Ledger location and shape

Use inbox/sessions/<session-id>.yaml for the session ledger. The session ID is a stable date-plus-short-suffix identifier. Keep one item per distinct source image.

~~~yaml
session_id: session-YYYYMMDD-<4hex>
opened: YYYY-MM-DD
status: active
items:
  - item_id: image-001
    reference_id: ref-YYYYMMDD-<4hex>
    received_order: 1
    received_at: YYYY-MM-DD
    source_filename: original-name.ext
    source_sha256: null
    intake_mode: multi_upload | sequential_upload
    decode_status: not_started | in_progress | decoded | blocked
    owner_upload_status: pending_owner_upload | verified | withheld_privacy
    image_path: ""
    outputs:
      card: library/refs/<ref-id>.yaml
      directory: assets/plates/<ref-id>/
    notes: ""
~~~

Do not invent timestamps or hashes. Use null/unknown where not available. Update the ledger after every newly received image and after each material status transition. The batch journal may refer to session item IDs but must not duplicate or merge their decode content.

## Completion and resume

A session item is complete only when its individual card, required sidecars, exact index row, provenance, and validation are verified, and either the owner-uploaded original is verified in the repository or the source is explicitly withheld for privacy with a documented reason. If an ordinary owner upload has not happened yet, keep the item open with pending_owner_upload; the decode may be documented, but ingestion is not complete. A privacy-withheld source is not a pending owner action.

When resuming a session, read the ledger first. Match by reference ID and source SHA-256 where available. Do not decode an already completed item again unless asked; do not drop later sequential uploads merely because an earlier item was completed. Reconcile missing or newly arrived images as separate items.

## Batch versus session

A batch is a convenient group of at most five images processed together. A session may contain multiple batches and sequential arrivals. The batch journal records the batch; the session ledger records the complete set of image arrivals across the session. Both are tracking documents only.

## Batch journal placement and naming

All batch/intake journals belong under `inbox/batches/`; keep the `inbox/` root for its `batches/` and `sessions/` directories only. Name new batch journals `batch-YYYYMMDD-<short-slug>.yaml` or `.md`. Existing historical batch filenames are retained to preserve their recorded identity and references; do not rename them as a bulk cleanup. A journal may contain one or more images, but each image remains a separate item with its own reference ID and independent outputs.
