# Skill: Bible remix

## Purpose
Help the owner refresh a channel's visual identity while protecting continuity, compatibility, and in-progress projects.

## Inputs
Current Bible, desired degree of change, and optional source Bibles or parts.

## Four paths
1. **Same bones, new skin:** clone the current Bible, shift palette and spectrum while preserving layout and type structure.
2. **Pick a preset:** compare the three complete presets and four stubs. Stubs are not usable full Bibles until built.
3. **Custom questionnaire:** use `skills/questionnaire/SKILL.md`, then build options.
4. **Remix parts:** combine elements such as palette from A and type from B only after compatibility checks.

## Steps
1. Read the current channel pointer and history. Check project pins; do not silently change any in-progress project's Bible.
2. Ask what feels stale and what must remain recognizable.
3. Present the four paths and a concise trade-off summary.
4. Clone into a new draft version. Never edit the source or locked folder.
5. For part-swapping, test contrast, tone clash, spectrum mismatch, role semantics, legibility, and visual hierarchy.
6. Produce a preview and run the test pack.
7. Present the candidate for owner review.
8. Activate only after the owner explicitly says activate and names the exact version. Then update active.yaml and append history.yaml.
9. Preserve old versions and project pins.

## Outputs
A draft remix, compatibility report, preview, tests, and an activation-ready change proposal.

## Failure handling
If the current pointer is broken, stop and report. Do not choose a fallback without owner instruction. If the requested combination clashes, explain and propose a compatible alternative. Never activate on an implied preference such as "looks good".
