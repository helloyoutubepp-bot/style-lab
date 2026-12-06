# Style Bible schema

Each Bible version lives at `bibles/<presets|custom>/<slug>/<version>/` and contains `bible.md`, `tokens.yaml`, `preview.svg`, and `tests/`.

## Required human-readable sections
1. Identity: one-line philosophy, mood words, audience.
2. Color system: semantic roles, usage ratios, forbidden pairs, source confidence.
3. Typography: heading/body/accent, hierarchy, sizes, spacing, open-license fallbacks.
4. Composition: grid and frame recipes for title card, lower third, scene, thumbnail; safe areas for 16:9 and 9:16.
5. Shot and light language.
6. Motion and transitions.
7. Spectrum scores.
8. Beat mapping.
9. Do and Don't.
10. Status and version.

Lifecycle: `draft -> testing -> approved -> locked -> retired`. Only the owner can mark approved, locked, or activate. Build agents may create drafts and tests but must not self-approve. Locked folders are immutable; changes create a new version.

Machine-readable fields are defined in `tokens.md`. Tokens must be fully flattened at lock; no unresolved inheritance may remain.
