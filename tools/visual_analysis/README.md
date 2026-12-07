# Style Lab Visual Analysis Toolkit

This toolkit provides **measurable image evidence** for the decode → blueprint → prompt → audit workflow. It does not replace visual interpretation or claim that computer-detected regions are semantic objects.

## Core stack

- Pillow: image loading, EXIF orientation, dimensions, sampled palette.
- OpenCV (headless): edge maps and coarse regional edge-density measurements.
- scikit-image: SSIM structural comparison when a reconstruction is supplied.
- JSON Schema: validates the saved visual blueprint.
- Tesseract OCR through pytesseract: optional text extraction. Install the Tesseract system executable separately; OCR is reported unavailable rather than silently skipped.
- GitHub Actions: repository-level validation.

## Optional advanced modules

- LPIPS: optional perceptual comparison. It requires PyTorch and is deliberately not installed in the lightweight core environment.
- SAM 2: optional segmentation-assisted masks. It requires model weights, additional dependencies, and explicit setup; never downloads weights automatically.
- PaddleOCR: optional alternative OCR backend for difficult typography.

These advanced modules are not enabled by default. Add them only after benchmark images demonstrate a measurable benefit.

## Install

```bash
python -m pip install -r .github/requirements-visual-analysis.txt
```

Install the Tesseract executable separately if OCR is required. The CLI works without it and records OCR as unavailable.

## Run

```bash
python tools/visual_analysis/analyze.py --reference path/to/reference.png --output-dir output/ref-001
python tools/visual_analysis/analyze.py --reference path/to/reference.png --candidate path/to/reconstruction.png --output-dir output/ref-001
```

Outputs:
- `decode-analysis.md`
- `visual-blueprint.json`
- `reconstruction-prompt.md`
- `fidelity-audit.md` when `--candidate` is supplied

## Interpretation limits

- Palette values are sampled estimates, not proof of exact source colors.
- Edge-density regions are **candidate low-detail areas**, not authoritative negative-space masks.
- Contours are geometric candidates, not recognized objects.
- OCR can misread stylized, distressed, rotated, or low-resolution text.
- SSIM is one structural signal, not a complete fidelity score.
- The semantic positive-space and negative-space maps must be reviewed and completed by the decoder/human before the prompt is considered final.
- A major negative-space violation is a hard failure even if the overall SSIM is high.

Never write generated analysis into the canonical library automatically. Review safety, rights, semantic labels, and destination paths before filing.
