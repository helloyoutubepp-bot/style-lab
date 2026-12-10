# Running and reviewing Style Lab validation

Style Lab validation runs automatically on pull requests that change repository content and on pushes to `main`. No local command-line setup is required.

## What a green check means

The workflow checks YAML syntax and duplicate keys, manifest-to-skill coverage, index integrity, library-card structure, Bible token requirements, palette contrast sanity, SVG validity, and selected high-confidence data-safety patterns. It also renders the SVG previews and synthetic visual test frames.

A green check means these automated checks passed for the commit. It does **not** approve a Style Bible or prove that the design is aesthetically good.

## Where to find the visual files

1. Open the pull request in GitHub.
2. Open the **Checks** tab and select **Style Lab validation**.
3. Open the completed workflow run.
4. Find **Artifacts** near the bottom and download `style-lab-visual-review-<run number>`.
5. Open the general preview sheet and the six per-Bible/aspect sheets:
   - `swiss-clean-seven-beat-16x9-contact-sheet.png`
   - `swiss-clean-seven-beat-9x16-contact-sheet.png`
   - `maximal-pop-seven-beat-16x9-contact-sheet.png`
   - `maximal-pop-seven-beat-9x16-contact-sheet.png`
   - `dark-editorial-seven-beat-16x9-contact-sheet.png`
   - `dark-editorial-seven-beat-9x16-contact-sheet.png`

The artifact also contains individual full-resolution PNGs and SVG source fixtures.

## Reference layout gate and legacy records

The layout gate discovers every `assets/plates/ref-*` directory automatically and excludes the shared `seed/` folder. All references are inspected. New or modified reference folders must pass the current structural rules; unchanged legacy folders with older-format findings are listed as warnings and are not rewritten. This preserves historical records while ensuring new work cannot bypass validation. A local run without a baseline treats every reference as blocking.

## Human review is still required

The 42 beat fixtures are synthetic test compositions with placeholder data. They are not finished storyboard frames, do not represent a real case, and do not establish narrative or evidence accuracy.

Before a Bible is approved for production, a human reviewer must inspect the frames at full resolution, record pass/revise/not-tested findings against the seven-beat rubric, and check real story-specific frames. Independent viewer review must be identified as such; do not imply it happened when it did not.

## If a check fails

Read the failed step and its error message, fix the source on the working branch, and push a new commit. The validator is read-only and never repairs files automatically. Do not bypass a failure by changing the expected result without documenting why.

## Owner-only decisions

Passing checks do not change Bible status. Only the owner may approve, lock, or activate a Bible. Repository branch rules, CODEOWNERS identity, and license selection remain separate owner tasks.


## Visual reconstruction toolkit

Install the analysis stack locally with `python -m pip install -r .github/requirements-visual-analysis.txt`. The PR validation workflow installs it and checks the Visual Blueprint JSON Schema plus required imports. To analyze a reference, run:

```bash
python tools/visual_analysis/analyze.py --reference reference.png --output-dir output/reference-id
python tools/visual_analysis/analyze.py --reference reference.png --candidate reconstruction.png --output-dir output/reference-id
```

The CLI creates `decode-analysis.md`, `visual-blueprint.json`, and a review-required `reconstruction-prompt.md`; with a candidate it also creates `fidelity-audit.md`. A prompt is not final until semantic positive/negative-space maps and layer order are reviewed. Tesseract OCR is optional and requires a separately installed system executable. LPIPS, SAM 2, and PaddleOCR are documented optional extensions and are not installed by default.
