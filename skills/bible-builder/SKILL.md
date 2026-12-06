# Skill: Style Bible builder

## Purpose
List, inspect, clone, and draft Style Bibles that turn a visual direction into explicit, testable channel rules.

## Inputs
- Operation: `bible.list`, `bible.get`, `bible.clone`, or `bible.build`.
- Preset slug, source version, questionnaire answers, and optional library references.

## Steps
1. Read `schema/bible.md`, `schema/tokens.md`, and the questionnaire skill.
2. `bible.list`: enumerate Bible slugs, versions, statuses, and paths from the index. Never imply a draft is active.
3. `bible.get`: read the exact requested slug/version and return human-readable and machine-readable content.
4. `bible.clone`: copy a source version into a new custom slug/version, preserve provenance, and set status draft. Never modify the source or a locked version.
5. `bible.build`: collect missing questionnaire answers, combine them with relevant library principles, and draft 2–3 distinct options. Each option includes a complete Bible, flattened tokens, SVG swatch/type preview, and test plan.
6. Use semantic palette roles, explicit usage ratios, forbidden pairs, typography hierarchy and open-license fallbacks, frame recipes, shot/light language, motion rules, beat mapping, do/don't lists, and six spectrum scores.
7. Ensure all token keys are filled. Design hex values are estimated unless measured. Sanity-check text/background contrast to an estimated ratio >=4.5:1.
8. Save each candidate as `bibles/custom/<slug>/<version>/`; preset source files remain unchanged.
9. Run the test pack and set status to testing when owner review is requested. Do not mark approved or locked.
10. Re-read every output and open a PR.

## Presets
Complete presets: `swiss-clean`, `maximal-pop`, `dark-editorial`. Stubs: `retro-print`, `brutalist-raw`, `soft-minimal`, `cinematic-noir`. See their folders for intent and status.

## Owner-only lifecycle actions
- `bible.activate`: only after explicit owner instruction naming the exact slug/version. Update `channels/<name>/active.yaml` and append `history.yaml`; keep in-progress projects pinned to their old versions.
- `bible.lock`: only after explicit owner instruction. Flatten inheritance, validate all required tokens, and create an immutable locked version. Never edit a locked folder.
- `approved`, `locked`, and active pointer changes are never self-authorized by the build agent. A build PR may include a draft candidate and test results only.

## Outputs
Bible markdown, fully populated tokens, SVG preview, test results, and owner decision notes.

## Failure handling
If answers are missing, ask only the unanswered questions. If fonts/license are uncertain, label and provide fallback. If contrast fails, revise colors rather than waive the check. Never invent owner approval.
