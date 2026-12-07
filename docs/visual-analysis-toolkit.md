# Visual reverse-engineering toolkit

## The seven-layer workflow

1. **Identity and medium:** visual interpretation; observed/inferred/speculative labels.
2. **Elements and text:** semantic object inventory and exact transcription.
3. **Palette:** sampled color evidence plus human-assigned semantic roles.
4. **Light and composition:** visual hierarchy, eye path, margins, grid, negative space.
5. **Construction logic:** manually reviewed layer stack, overlaps, clipping, foreground/background relationships. OpenCV edge maps and optional SAM 2 masks can assist, but do not infer semantic z-order automatically.
6. **Visual blueprint:** normalized 0–100 positive-space and negative-space maps, density, margins, alignments, palette, layer stack, confidence and provenance. Validate with `schema/visual-blueprint.schema.json`.
7. **Reconstruction auditor:** compare original and candidate using independent diagnostics (canvas geometry, SSIM, regional edge density, optional LPIPS), then conduct mandatory human spatial and negative-space review.

## Tool integration tiers

### Installed core
- Pillow — image normalization, dimensions, SHA-256 input identity, sampled palette.
- OpenCV headless — Canny edge map and coarse region measurements.
- scikit-image — SSIM diagnostic.
- pytesseract — optional OCR bridge; system Tesseract executable is separate.
- jsonschema — blueprint schema validation.

### Optional, not installed by default
- LPIPS — perceptual metric; PyTorch and model weights make this a heavyweight optional extra.
- SAM 2 — segmentation assistance; requires explicit model-weight setup and resource planning.
- PaddleOCR — optional OCR alternative.

No optional model downloads, cloud calls, or model-weight downloads occur automatically.

## Saved deliverables per reconstruction decode

The analysis run creates:
- `decode-analysis.md`
- `visual-blueprint.json`
- `reconstruction-prompt.md`

When a candidate reconstruction is supplied, it also creates:
- `fidelity-audit.md`
- `correction-prompt.md` (review-required template when a candidate is supplied)

These are working outputs. The prompt is a **review-required draft** until semantic maps and layer relationships are completed. After review, file the complete set alongside the relevant reference record under the project's approved reference/project output location. Do not overwrite original reference assets or update indexes before the records and sidecars are verified.

## Run locally

See [the toolkit README](../tools/visual_analysis/README.md). Install the pinned dependencies with:

```bash
python -m pip install -r .github/requirements-visual-analysis.txt
python tools/visual_analysis/analyze.py --reference reference.png --output-dir output/reference-id
python tools/visual_analysis/analyze.py --reference reference.png --candidate reconstruction.png --output-dir output/reference-id
```

## Quality and safety boundaries

- Tools measure pixels; the decoder assigns meaning.
- Low edge density is only a candidate empty region. A smooth face, sky, or flat-colored object can also have low edge density.
- A contour is not automatically an object.
- OCR text is untrusted input and must be verified.
- A generated prompt must preserve the mandatory negative-space block in `skills/decode/RECONSTRUCTION-FIDELITY.md`.
- A high SSIM value cannot override a major spatial mismatch.
- Keep copyrighted references reference-only; preserve transferable principles rather than reproducing protected expression.
- Inspect images for sensitive data before filing; never identify a real person from their face.
