# Skill: Style Bible test pack

## Purpose
Evaluate whether a draft Bible remains coherent and usable across representative documentary beats and aspect ratios.

## Seven standard beats
1. Hook
2. Dialogue
3. Action
4. Emotional moment
5. Reveal
6. Title card
7. End card

## Rubric
Score each 0–5 and include a written note:
- Palette adherence
- Text legibility and contrast
- Cross-beat consistency
- Distinctiveness
- Spectrum match
- Aspect safe areas (16:9 and 9:16)

## Steps
1. Read the Bible and flattened tokens; confirm all required fields are present.
2. Prepare a representative frame concept for each of the seven beats. Use the same Bible tokens throughout.
3. Evaluate all six rubric dimensions for every beat, including both aspect safe-area checks.
4. Record conflicts, inaccessible fonts, uncertain licenses, contrast risks, and any values that are estimated.
5. Save results at `bibles/<kind>/<slug>/<version>/tests/results-<yyyymmdd>.md`.
6. State that self-grading is lenient and not independent validation.
7. Require owner sign-off before status can become approved. The agent must not approve or lock a Bible.

## Output
Test report with scores, notes, failures, suggested revisions, self-grading caveat, and explicit owner sign-off status.

## Failure handling
If any required token is missing, fail the structural check before scoring. If a frame cannot be evaluated visually, mark it not tested rather than inventing a score. Never treat passing self-review as owner approval.
