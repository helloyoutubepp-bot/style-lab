# Test 001 — Fidelity audit and closure report

## Scope and candidate identity
- Reference: `ref-20261207-7c3e`, 736 × 981 px.
- Final candidate: user-provided second-stage correction, 1152 × 1536 px.
- Candidate upload name: `1000180263.png`; detected binary format: WebP/RIFF.
- Candidate SHA-256: `bc40ba2578c27d8a5c28103e3295ea3a532a07876d7e60c831f365a4512fde49`.
- Method: direct human visual comparison. CLI/SSIM/edge-density audit was not run.
- Candidate binary remains in the conversation attachment; it is not copied into this repository PR.

## First reconstruction — observed findings
Strong match in palette, paper texture, halftone treatment, cut-paper typography and mustard accents. The portrait and paper stack expanded horizontally, reducing blue side margins; the eye strip was too thick; several labels grew or shifted; overall density increased.

## Second-stage correction — observed findings
**Improved:** side margins and central document/portrait relationship moved closer to the reference; key style treatment was retained.

**Remaining mismatches:** portrait remains somewhat oversized; eye strip remains too thick/wide; frame geometry and some labels drift; lower-right circle and bottom underline sit too high; document collage terminates too early, changing the lower composition and leaving more blue area beneath it than the original.

## Separate qualitative ratings
Subjective human-review estimates only:
- Stylistic similarity: approximately 8.5/10.
- Spatial fidelity: approximately 7/10.
- Result: **PARTIAL**, not a strict spatial-fidelity pass.

## Acceptance checklist
| Criterion | Result | Notes |
|---|---|---|
| Correct original image and dimensions | PASS | Stored reference and 736 × 981 dimensions verified. |
| Original byte SHA-256 | PASS | Computed from repository Base64 bytes. |
| Positive-space map | PASS | 15 manually reviewed entries. |
| Negative-space map | PASS | 5 protected regions recorded. |
| Density, margins, layer relationships | PASS | Explicitly marked human estimates. |
| Blueprint schema validation | PASS | Local validation against the committed schema structure; zero errors. |
| Mandatory negative-space block | PASS | Included verbatim in reconstruction prompt. |
| First reconstruction and two-image correction exercised | PASS | Original = Image 1 authority; first result = Image 2 editing target. |
| Candidate binary archived in repository | PARTIAL | Candidate remains attached to conversation; not committed. |
| CLI run with original and candidate | NOT RUN | Original binary could not be staged into the same local runtime. |
| SSIM / edge-density diagnostics | NOT RUN | No metric values are claimed. |
| Human spatial/style findings separated | PASS | Separate observations and scores above. |
| Correction prompt limited to verified mismatches | PASS | Residual mismatches documented; owner declined another generation. |

## Two-image workflow lesson
Correction mode must declare image roles:
1. **Image 1 — Original reference:** authority for composition, positions, scale, margins, spacing and negative space.
2. **Image 2 — Editing target:** existing reconstruction to modify.

The prompt must explicitly say to edit Image 2 using Image 1 as the composition authority. “Use the reference” alone can cause a fresh interpretation instead of editing the intended candidate. This is a workflow requirement, not a guarantee of perfect model behavior.

## Tool limitation / follow-up
The current CLI initializes semantic maps as empty draft arrays. The tool documentation correctly states that object identity, negative-space boundaries and layer order require human review. A reviewed blueprint can be completed separately, but Test 001 did not validate the full CLI run path. Consider, as future work only, allowing reviewed-blueprint input or gating final prompt generation on completed maps. No architecture change is included here.

## Final decision
**TEST 001: PARTIAL.** Human reconstruction and correction workflow exercised; technical end-to-end CLI validation and repository archival of the final candidate binary remain incomplete. The owner elected to stop further image generation. No additional reconstruction is required for this test record.
