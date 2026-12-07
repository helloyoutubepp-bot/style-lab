# Reference card

Use common fields, with `type: ref`, then add:

```yaml
image_path: ""
image_stored: tier3
blob_sha: null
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

Storage tier is `tier1`, `tier2`, or `tier3`. Never identify people in images. If secrets or personal data are visible, stop and do not file the image. EXIF/GPS metadata may remain unless safely processed; warn the owner when relevant.
