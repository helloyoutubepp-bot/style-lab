# Reference card

Use common fields, with `type: ref`, then add:

```yaml
image_path: ""
image_stored: tier3
image_upload_status: pending_owner_upload
blob_sha: null
asset_layout: per-reference-directory-v1
source_url: ""
source_title: ""
creator: unknown
license: unknown
decode_mode: standard
visual_brief:
  identity: ""
  medium: ""
  purpose: ""
  elements: []
  exact_text: []
  palette: []
  lighting: ""
  composition: ""
  positive_space_map: []
  negative_space_map: []
  density_and_geometry:
    occupied_empty_ratio: ""
    regional_density: []
    margins_and_spacing: ""
    alignment_axes: []
    focal_hierarchy: ""
  camera_language: ""
  design_philosophy: ""
  transfer_notes: []
  reconstruction_artifacts:
    analysis: ""
    visual_blueprint: ""
    reconstruction_prompt: ""
    fidelity_audit: ""
    correction_prompt: ""
overlays_excluded: []
privacy_review: passed
```

For standard or forensic reference decodes intended for reconstruction, populate both spatial maps and the density/geometry summary. Each positive-space entry records element, description, normalized_box `{x1,y1,x2,y2}`, approximate_size, orientation_alignment, overlaps_layers, importance, and confidence. Each negative-space entry records region, normalized_box, approximate_size_shape, fill_state (`empty` or `subtle_background_texture`), boundary_elements, balance_essential, and confidence.

Owner-upload state is `pending_owner_upload`, `verified`, or `withheld_privacy`. Use `withheld_privacy` only when the original was intentionally not retained because the safety/privacy gate identified personal or sensitive content; do not ask the owner to upload that source. The owner manually uploads the original unless it is withheld for privacy; agents only verify its exact path and Git blob SHA. `image_stored: tier3` with `pending_owner_upload`, empty `image_path`, and null `blob_sha` means the original upload is pending. `withheld_privacy` uses the same storage fields but records a deliberate safety-based non-retention, not a pending owner action. After verification, use `image_stored: tier2`, `image_upload_status: verified`, and the exact `assets/images/<ref-id>.<ext>` path plus Git blob SHA. `asset_layout: per-reference-directory-v1` identifies records using the canonical `assets/plates/<ref-id>/` folder. Existing cards must be explicitly marked `legacy-flat-v0` until migrated. New cards must never use the legacy marker.

Storage tier is `tier2` or `tier3` for this owner-managed upload workflow. Never identify people in images. If secrets or personal data are visible, stop and do not file the image. EXIF/GPS metadata may remain unless safely processed; warn the owner when relevant.
