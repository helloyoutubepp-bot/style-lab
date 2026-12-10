# Layout Fidelity Gate

Schema validity is not proof of faithful composition. This gate separates structural checks from human semantic review.

## Required standard
- Preserve native canvas width, height, orientation and aspect ratio.
- Map salient objects and text independently with normalized 0–100 envelopes.
- Name protected negative-space regions individually and record boundary elements.
- Use specific overlap relationships, never generic all-layer lists.
- Record a meaningful ordered layer stack.
- Use a 3×3 regional density grid with an explicit measurement basis.
- Match SVG width, height and viewBox to native canvas dimensions.
- Record method, limitations and human sign-off in layout_review.

## Automated gate
Run python tools/visual_analysis/layout_fidelity_gate.py. It checks canvas ratio, SVG geometry, bounds, element names, overlap references, layer ordering, density-grid coverage and review metadata. A pass proves structural consistency only; it does not prove coordinates match the artwork.

## Discovery and legacy policy
- Discover every directory whose name begins with `ref-` under `assets/plates/`; validate its canonical `ref-YYYYMMDD-xxxx` ID. The shared `seed/` directory is not a reference and is excluded.
- Every discovered reference is inspected on each run. In pull requests and pushes, references with added, modified, renamed, or deleted files are blocking; unchanged legacy references are fully checked and their findings are printed as non-blocking warnings.
- Legacy warnings are not repairs or approvals. Do not rewrite historical blueprints or wireframes to make CI green. Run the script without a baseline to make every discovered reference blocking.

## Human review
Compare original and wireframe side by side at native aspect ratio. Verify object envelopes, edge crops, margins, scale, gaps, actual occlusion, protected empty regions and density distribution. Keep human_visual_signoff pending until a human actually reviews and approves. CI must never mark it approved.

Density estimates are not raw edge density. Exclude paper, grid and grain from foreground occupancy. Bounding boxes are envelopes, not segmentation masks. Low-detail regions are not automatically empty. A reference is reconstruction-ready only after structural checks and human sign-off.
