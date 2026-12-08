# Phase 7 — Validation and Release Readiness

**Status:** proposed implementation on `build/phase-7-validation`  
**Scope:** final foundation-hardening phase for the initial Style Lab build  
**Authority:** this plan extends the initial build brief; it does not rewrite or reinterpret Phases 0–6.

## 1. Goal and boundary

Phase 7 makes the repository repeatably testable and makes visual-review evidence easy to inspect. It closes the largest validation gap left after the initial build.

The system remains a GitHub-native knowledge base. Validation runs in GitHub Actions when relevant repository files change; owners and agents do not need a local CLI. The validation tooling is read-only: it reports failures and creates preview artifacts, but never edits source files, repairs indexes, changes a Bible lifecycle state, activates a Bible, or locks a Bible.

**The library suggests; the Bible decides.** Automated success is not design approval.

## 2. Validation layers

### A. Automated structural and integrity validation

Run on pull requests to `main`, pushes to the validation branch, and manual workflow dispatch.

Required checks:

1. Parse every repository YAML file with duplicate-key detection.
2. Validate required manifest fields and ensure every manifest operation appears in the skill operation map.
3. Verify every manifest index-shard path exists and each shard has the expected top-level structure.
4. Verify every index row has the required fields, unique ID, and an existing target path.
5. Verify each non-archived library card appears in exactly one index row, and that the row ID matches the card ID.
6. Validate common card fields, schema version, allowed type/status/rights values, and six bounded spectrum scores.
7. Validate every complete Bible index entry: human-readable Bible, flattened token file, preview SVG, required token keys, valid palette hex values, color-role ratio total, and allowed lifecycle status.
8. Validate SVG XML and viewBox dimensions for all repository SVG assets.
9. Run high-confidence secret and instruction-injection phrase checks against data areas. These checks are guardrails, not a substitute for GitHub secret scanning or human review.

### B. Visual smoke validation

1. Render each complete preset's `preview.svg` and every SVG recursively under `assets/plates/` (including per-reference subdirectories) to PNG. Use collision-safe output names derived from each source path.
2. Generate seven synthetic, non-factual beat fixtures for each complete preset (hook, dialogue, action, emotional moment, reveal, title card, end card) at 1920×1080 and 1080×1920, using that Bible's palette roles and type tokens; assert title/artifact separation and configured horizontal/bottom safe margins.
3. Build labeled preview and per-Bible/aspect contact sheets and upload the PNGs as a workflow artifact.
4. Fail if a required preview or fixture cannot be rendered or has invalid SVG structure.

The 42 generated fixtures are test compositions with placeholder data, not production storyboards and not evidence from a real case. They exercise the Bible's tokens and basic safe-area composition. The runner may substitute system fonts when the requested family is not installed, so exact font-family rendering is not certified by this check. This proves that previews and test frames can be rendered; it does **not** prove good typography, visual hierarchy, composition, legibility at actual video size, or visual consistency in a finished frame.

### C. Human visual review

For each complete Bible, a reviewer must inspect the generated contact sheet and then inspect representative storyboard frames at 1920×1080 (16:9) and 1080×1920 (9:16). Review all seven test-pack beats: hook, dialogue, action, emotional moment, reveal, title card, and end card.

Record each criterion as **pass / revise / not tested**, with a short note:
- palette and role use;
- typography and legibility at normal viewing size;
- consistency across beats without making every beat identical;
- distinctiveness and fit to the intended spectrum;
- 16:9 and 9:16 safe areas;
- evidence/source-label readability;
- whether visual emphasis could imply unsupported certainty, guilt, or causation.

A generated SVG preview alone cannot satisfy this review. No independent viewer review is claimed unless a separate reviewer actually performs it.

## 3. Pass/fail policy

- **Fail (blocking):** malformed YAML, duplicate YAML keys, missing required files/keys, broken index links, duplicate/mismatched card IDs, unmapped manifest operations, invalid SVG, unrenderable required preview, invalid color token, invalid color-ratio total, or high-confidence secret/injection finding.
- **Pass with documented limitation:** tool cannot test an item that is outside its scope; it must be marked not tested and cannot be described as passed.
- **Human review required:** visual/aesthetic criteria and actual frame legibility. A green Actions run never substitutes for this.
- **Owner-only:** Bible approval, locking, and channel activation remain explicit owner decisions.

## 4. Workflow and artifact behavior

- Workflow: `.github/workflows/style-lab-validation.yml`.
- Validator: `.github/scripts/validate_style_lab.py`.
- Pinned validation dependencies: `.github/requirements-validation.txt`.
- Workflow permissions are read-only.
- The workflow uploads a visual preview artifact on success and, where possible, on failure for diagnosis.
- Validation does not auto-commit, auto-repair, publish, deploy, approve, lock, or activate anything.
- A failed run should be fixed in a new commit on the working branch; do not rewrite history.

## 5. Acceptance criteria for Phase 7

Phase 7 is complete only when all of the following are true:

- [ ] The plan, validator, dependency pins, and workflow are committed through a PR.
- [ ] A real GitHub Actions run executes against the PR branch.
- [ ] All automated structural/integrity checks pass on the current repository state.
- [ ] All complete preset previews and plate SVGs render successfully.
- [ ] All 42 synthetic beat/aspect fixtures render (3 Bibles × 7 beats × 2 aspect ratios).
- [ ] Six per-Bible/aspect contact sheets and the general preview sheet are uploaded as a downloadable artifact.
- [ ] The test report clearly distinguishes automated checks from human visual review.
- [ ] Any remaining limitations are recorded without overstating validation.
- [ ] The PR is reviewed and merged by the owner.

The initial build is not fully verified while the PR remains unmerged or while required checks are failing.

## 6. Explicit non-goals

Phase 7 does not:
- choose or approve a Proofline Style Bible;
- change `channels/proofline/active.yaml` or the provisional Swiss Clean candidate;
- create new visual presets or ingest reference images;
- bundle font files or decide their licenses;
- enable branch protection or change repository settings;
- rewrite the original Phase 0–6 history;
- claim visual approval based on a machine-generated preview.

## 7. Known repository-level owner actions

These are separate from the validator and remain owner/repository-administration tasks:
- configure the `main` branch rules described in the original build brief;
- verify the CODEOWNERS identity is the intended GitHub review account;
- select a repository license (the current file is a placeholder);
- decide whether and when to approve/activate a Bible;
- verify font upstream licenses before bundling font files.

## 8. Completion report format

Record the workflow run URL and commit SHA, counts of YAML files/cards/index rows/Bibles/SVGs, automated results, preview artifact, human review status, failures fixed, limitations, and owner actions still outstanding.
