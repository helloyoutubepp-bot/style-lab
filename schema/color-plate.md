# Color plate card

Use common fields, with `type: color`, then add:

```yaml
palette_source: estimated
swatches:
  - {hex: "#000000", pct: 0, role: bg, confidence: inferred}
temperature: neutral
harmony: ""
contrast_notes: ""
usage_guidance: ""
forbidden_pairs: []
svg_plate: ""
```

Provide 5–8 swatches. Each has a hex value, approximate percentage, semantic role, and confidence. Palette is estimated unless measured programmatically. Exclude watermarks, UI overlays, and other non-artwork elements.
