# Reconstruction Fidelity Standard

## Purpose and decision rule
This standard records recurring reconstruction failures and defines mandatory corrective behavior. The objective is faithful reconstruction, not aesthetic improvement. Preserve the reference's composition, spatial relationships, visual density, and intentional empty areas.

When choosing between making an image look more complete and preserving the reference, preserve the reference. Empty space is part of the composition, not unused space waiting to be filled.

## Problems this standard addresses
1. **Composition drift:** objects are moved, enlarged, reduced, or repositioned despite accurate appearance.
2. **Negative space gets filled:** intentionally empty regions receive objects, decoration, patterns, textures, text, or collage elements.
3. **Incorrect visual density:** the result becomes busier because objects are enlarged, duplicated, or redistributed.
4. **Descriptive prompts lack spatial precision:** objects and style are described but layout, margins, spacing, and scale are not constrained.
5. **Similarity checks are too general:** stylistic resemblance hides substantial compositional differences.

## Required decoding maps

Every standard or forensic decode intended for reconstruction MUST include both maps. Use normalized coordinates from 0–100, measured from the top-left corner. A bounding box is `{x1,y1,x2,y2}`.

### A. Positive-space map
For each major visible element, record:
- Element name and concise visual description.
- Normalized bounding box.
- Approximate width and height (as canvas percentages).
- Orientation and alignment.
- Overlap and layering relationships.
- Relative visual importance (dominant, secondary, subtle).
- Confidence in the measurement and any uncertainty.

### B. Negative-space map
For each significant empty region, record:
- Region name.
- Normalized bounding box.
- Approximate size and shape.
- Whether completely empty or containing only subtle background texture.
- Nearby elements that define its boundaries.
- Whether the space is essential to the composition's balance.
- Confidence in the boundary estimate.

Do not mistake subtle paper grain or background texture for permission to add foreground objects.

### C. Density and geometry summary
Also record:
- Estimated occupied-to-empty-space ratio.
- Density by major canvas region (e.g. top-left, top-right, center, bottom-left, bottom-right).
- Outer margins and distances between major elements.
- Relative scale of prominent elements.
- Main alignment axes and focal hierarchy.

These are estimates unless measured computationally; label confidence honestly.

## Prompt construction rules
Separate descriptions of what objects look like from instructions for where they must remain. Build the prompt from both maps. State the canvas ratio, object positions and scales, margins, alignments, gaps, overlaps, layer order, visual dominance, density, and protected empty regions. Do not ask the image model to "balance", "complete", "fill", "enhance", or otherwise reinterpret the layout.

### Mandatory prompt block
Include this block verbatim in every reconstruction prompt:

> **Strict composition and negative-space preservation**
>
> Negative space is an intentional part of the original artwork and must be preserved with the same importance as visible objects.
>
> Preserve all original empty areas, open background regions, margins, and visual breathing room.
>
> Do not fill negative space with additional objects, decorative details, patterns, textures, text, or collage elements.
>
> Do not enlarge, reposition, duplicate, or redistribute objects to make the composition appear fuller.
>
> Preserve the approximate position, scale, orientation, and spacing of every major element.
>
> Maintain the original occupied-to-empty-space ratio and the original distance between objects and canvas boundaries.
>
> Keep subtle background elements subtle. Do not turn background details into prominent foreground elements.
>
> If the reference leaves an area empty, the reconstruction must leave that area empty too.
>
> Faithfulness takes priority over visual completeness, aesthetic improvement, and creative interpretation.

## Reconstruction workflow
1. Inspect the actual reference image.
2. Decode visual identity, medium, palette, and elements.
3. Create the positive-space map.
4. Create the negative-space map.
5. Record margins, alignment, object scale, layering, and regional visual density.
6. Write the reconstruction prompt using both maps and the mandatory prompt block.
7. Generate the reconstruction.
8. Compare the result directly with the original reference.
9. Identify spatial mismatches separately from stylistic mismatches.
10. Revise only the mismatched areas; preserve already accurate regions.

## Final fidelity audit
A reconstruction must be checked against every item below before acceptance:
- [ ] Canvas orientation and aspect ratio match.
- [ ] Major objects occupy approximately the same positions.
- [ ] Object scale and orientation are preserved.
- [ ] Margins and distances between elements are preserved.
- [ ] Layering and overlaps are consistent.
- [ ] No major objects have been added, removed, or duplicated.
- [ ] Protected negative-space regions remain empty.
- [ ] Background texture has not become excessive or overly prominent.
- [ ] Occupied-to-empty-space balance is comparable.
- [ ] Typography, annotations, and decorative details remain in their original locations.
- [ ] The image has not been aesthetically redesigned.

A reconstruction fails the spatial-fidelity check if a major spatial mismatch remains, even when style, palette, and object identity are convincing. Report spatial and stylistic scores/findings separately; do not collapse them into one vague similarity judgment.
