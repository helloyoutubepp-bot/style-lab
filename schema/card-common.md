# Common card schema (version 1)

Every library card includes these top-level YAML fields; card-specific fields follow.

```yaml
id: idea-20261206-a3f9
schema_version: 1
type: idea
title: ""
summary: ""
status: candidate
school: []
beats: []
mood: []
spectrum: {density: 0, color_count: 0, contrast: 0, ornament: 0, type_variety: 0, motion_energy: 0}
color_by_role: true
source: {ref: "", kind: owner-original}
rights: reference-only
quality: {rating: null, uses: 0}
derived_from: []
evidence_notes: ""
created: 2026-12-06
```

- `id`: immutable unique ID; see `ids.md`.
- `schema_version`: integer schema version.
- `type`: idea, color, layout, ref, type, light-shot, motion, or school.
- `title`: concise title; `summary`: one line suitable for an index.
- `status`: candidate, curated, or deprecated.
- `school`, `beats`, `mood`: arrays using `vocab.yaml`; primary school first.
- `spectrum`: six integer scores from 0 to 10, calibrated by `spectrum-anchors.md`.
- `color_by_role`: true when colors use semantic roles rather than channel-specific assignments.
- `source.kind`: owner-original, owner-licensed, web-reference, ai-generated, or client.
- `rights`: reusable or reference-only. Default to reference-only when uncertain.
- `quality.rating`: null until evaluated; otherwise 0–5. `uses`: non-negative count.
- `derived_from`: source card IDs. `evidence_notes`: observed / inferred / speculative basis.
- `created`: ISO date.

Each card appears in exactly one index shard. Index row format: `{id, summary, school, beats, mood, quality, path}`. Card is truth; indexes are derived and repairable.
