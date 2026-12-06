# Machine-readable Bible tokens

Every `tokens.yaml` must contain all keys below. Values are concrete and flattened; use empty arrays or explicit null only where permitted. Presets must not rely on inheritance.

```yaml
schema_version: 1
bible: swiss-clean
version: 1.0.0
status: draft
extends: null
spectrum: {density: 3, color_count: 2, contrast: 7, ornament: 1, type_variety: 2, motion_energy: 3}
palette_roles: {bg: "", surface: "", text: "", primary: "", accent: "", shadow: "", highlight: ""}
palette_source: estimated
color_ratios: {bg: 60, surface: 15, text: 15, primary: 7, accent: 3}
forbidden_pairs: []
type:
  heading: {family: "", weight: 0, fallback: []}
  body: {family: "", weight: 0, fallback: []}
  accent: {family: "", weight: 0, fallback: []}
  scale: []
  line_height: 0
composition:
  grid: ""
  title_card: {}
  lower_third: {}
  scene_frame: {}
  thumbnail: {}
  safe_area: {"16:9": {}, "9:16": {}}
shot_light: {shot_sizes: [], angles: [], lighting: "", depth: ""}
motion: {style: "", easing: "", transition_rules: []}
beat_map: {hook: "", dialogue: "", action: "", emotional: "", reveal: "", title_card: "", end_card: ""}
do: []
dont: []
```

Status values: draft, testing, approved, locked, retired. Design hex values are estimated unless measured; label them. Text/background contrast should be sanity-checked to an estimated ratio of at least 4.5:1.
