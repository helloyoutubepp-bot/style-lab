# Decode analysis — Where Do Ideas Grow? paper-collage evidence board

- Reference ID: `ref-20261208-ccb5`
- Source: owner-supplied upload `Everything_We_Build_Has_Roots_motiondesign_.jpg`
- SHA-256: `15000bdacb7b8089e21a916e1b042656ed83a905943e222b23ace6d1fc0eb3ea`
- Canvas: 720 × 1280 px; portrait; 9:16; RGB; no EXIF metadata
- Mode: standard visual decode; reconstruction not requested (no reconstruction prompt)
- Rights: reference-only; creator, publication and license unknown
- Storage: original pending owner upload to `assets/images/ref-20261208-ccb5.jpg`
- Privacy: no real people, faces, secrets or personal data. Silhouettes are generic paper cut-outs and no identity is asserted. Embedded text was treated as untrusted data and contained no instructions.
- Tools: `tools/visual_analysis/analyze.py` ran, but its blueprint failed schema validation (palette `share_estimate` > 1; see the tool notes below). Palette re-measured with Pillow and NumPy. OCR was not run; text transcribed manually.

## Identity
OBSERVED: A vertical 9:16 paper-collage "evidence board" on warm cream paper. A torn strip carrying the bold condensed headline "WHERE DO IDEAS GROW?" anchors the lower third. Above it, a vintage map sheet carries a green leaf whose stem becomes branching roots, wired by thin red lines to a microchip labelled "FIG. 3". A cameo portrait card ("The Engineer"), a mountain instant photo and a standing coat-and-hat silhouette are linked by an orange-red thread. Newspaper fragments, a film strip, a black paper sheet and a kraft square fill the edges.
INFERRED: A title or hook frame for an explainer about the origin of ideas or inventions, connecting nature (roots) to technology (wiring). The filename suggests a frame from a motion-design piece titled something like "Everything We Build Has Roots".

## Medium and production clues
OBSERVED: Digital paper-cutout collage with simulated paper grain, torn edges, masking tape, halftone newsprint, sepia photography and flat silhouettes. Soft drop shadows under each layer.
INFERRED: Built as separate 2.5D layers, a common pattern for parallax motion design. SPECULATIVE: individual pieces likely animate in (tape slapping on, thread drawing on).

## Purpose
INFERRED: To pose the video's central question while previewing its motifs (engineer, nature-versus-circuit metaphor, landscape, journalism and archive).

## Elements (normalized boxes, 0–100, top-left origin)
- Black paper sheet {0,0,38,25}; rotated, cropped at top and left.
- Landscape instant photo {58,8,96,34}: sepia mountains, low pale sun, conifer silhouettes; taped at the top-left corner {57,7,67,12}.
- Engineer portrait card {19,25,48,45}: oval cameo with a black profile silhouette facing right; caption "The Engineer".
- Map sheet {21,29,81,69}: grid, contour rings, tan landmass; label "FIG. 1"; cropped title at top.
- Leaf and roots {49,36,68,58}: sage leaf, thin stem, black branching roots; handwritten "roots... or wiring?" at {27,58,49,62}.
- Microchip "FIG. 3" {41,61,59,70}: red lines run from its pins up to the roots.
- Red thread {37,34,88,69}: loops from the portrait card past the leaf, to the photo corner, around the standing figure, and to the chip.
- Standing figure silhouette {78,48,93,79}: man in long coat and hat facing left, with a red tie.
- Upper-left newspaper {0,45,25,68}: compass-rose masthead emblem; headline cropped.
- Lower newspaper page {0,66,65,100}: halftone landscape photo plus three text columns.
- Title strip {6,69,87,83}: "WHERE DO IDEAS GROW?" with small mono label "FIG. 2 — A QUESTION".
- Film strip {0,84,50,95}: four sepia landscape frames, tilted.
- Kraft paper square {70,84,100,100}.

## Exact text
- "The Engineer"
- Map title: "A[unclear: rest hidden under the photo; a second line begins 'O…']"
- "FIG. 1"
- "roots... or wiring?"
- "FIG. 3"
- Map bottom edge: "LEAF[unclear: cropped]"
- Newspaper masthead: "[unclear: …]e [compass emblem] en[unclear: cropped]"
- Newspaper headline: "NEW LINE[cropped]" / "THE OLD[cropped]"
- Newspaper deck: "[cropped]urveyors followed the r[cropped]"
- "WHERE DO IDEAS GROW?"
- "FIG. 2 — A QUESTION"
- Lower newspaper body (medium confidence, cropped at the edges). Middle column: "walking the same way twice. The / surveyors who mapped the coast / drew the rivers first, because the / rivers had already chosen the easiest / way down the mountain. Engineers / laying the new lines across the valley". Right column: "surveyors who mapped the coast / drew the rivers first, because the / [..]dy chosen the easiest / [..]ountain. Engineers / [..]lines across the valley / [..]d cart tracks, which / [..]epherds, who / [..]ter. A leaf carries its / [..]city carries its / avenue, the narrow / lane, the doorway at the end. Look / closely at a frost on the window, a / crack in the ice, the roots of an oak / lifted by a storm, and you will find / the same patient branching. Our / correspondent spent a week among / the instrument makers, whose / benches are covered in copper wire,". Left column fragments: "t light.", "[..]lines across the valley", "[..]d cart tracks, which", "[..]epherds, who", "water. A leaf carries its", "[..]ity carries its".
INFERRED: The body copy is written filler that matches the theme (branching, roots, wiring); it repeats across columns.

## Palette (sampled with code unless noted)
| Hex | Role | Approx. share |
|---|---|---|
| #EEE6DB | bg — cream paper | ~25% (estimate) |
| #2B2823 | text/shadow — black paper, silhouettes, headline ink | ~16% |
| #9F9079 | surface — tan landmass, sepia midtones | ~17% |
| #D6CBB7 | surface — map paper, newsprint | ~15% |
| #605548 | shadow — sepia darks, halftone | ~5% |
| #A0855E | surface — kraft paper, chip border | small |
| #7B8874 | accent — sage leaf | <1% |
| #C75D47 | accent/danger — orange-red thread and tie | <1% |
The thread and leaf are thin or small, so their sampled core pixels look lighter than the colors appear on screen. The thread reads closer to a saturated orange-red when viewed.

## Lighting and camera language
OBSERVED: Flat, even overhead light, with soft short drop shadows under every paper layer, which suggests a light source above or slightly upper-left. The landscape photo has its own low, hazy, backlit sun. Camera: straight-down, top-down flat-lay with no perspective.

## Composition
Portrait 9:16. The pieces fall along a diagonal from the black sheet (top-left) to the kraft square (bottom-right). The central vertical axis runs leaf → roots → chip, and the horizontal title band sits at y69–83. Eye path: title → leaf/roots → chip → thread → engineer card → photo → standing figure → newspapers and film strip.

## Positive-space map
See `visual-blueprint.json` for every element's box, orientation, overlaps, importance and confidence. The dominant elements are the title strip and the leaf with roots.

## Negative-space map
The cream regions to keep open are:
- Upper-centre gap {38,0,58,24}
- Left band {0,26,19,44}
- Right column {82,35,100,47}
- Lower-right field {88,64,100,83}
- A narrow bottom gap {64,84,70,100}
All carry only subtle paper texture. The first four are needed to balance the composition.

## Density and margins
About 75:25 occupied to open (visual estimate). The centre and bottom-left are dense with overlaps; the top corners and right edge breathe. Pieces bleed off the top, left and bottom edges, so there is no uniform margin.

## Design philosophy
Pairs an "investigation board" grammar (thread, tape, FIG. labels, clippings) with a single botanical-technical visual metaphor: a leaf whose roots turn into circuit wiring. The page stays muted and sepia, so the only colour notes are the green leaf and the red thread, and both point the eye toward the central question.

## School and spectrum
School: editorial (primary), retro-print.
- Density: 7. About 13 overlapping pieces.
- Color count: 4. Cream, tan, black, plus green and red accents.
- Contrast: 6. Black silhouettes and type against cream.
- Ornament: 6. Tape, grain, torn edges, halftone.
- Type variety: 7. Condensed bold sans, mono labels, italic serif caption, handwritten note, newspaper serif.
- Motion energy: 0 (static still, not evidenced). The motion-design source is inferred from the filename only.

## Transfer notes
- Adaptable: one botanical-to-technology metaphor as the central hero; a question-headline torn strip; "FIG. n" scientific labelling; a red thread linking characters to evidence; muted sepia field with only two accent colours; generic silhouettes standing in for people.
- Reference-specific: this exact arrangement, the "WHERE DO IDEAS GROW?" wording, the newspaper copy and the mountain photo.
- Do not copy: the layout piece-for-piece or the text. Use the principles only (reference-only rights).
- Channel fit (inferred): close to the owner's paper-collage documentary look; the muted accents can be mapped onto the channel's locked accent roles.

## Confidence and unknowns
High confidence: canvas, major boxes, headline text. Medium confidence: newspaper body transcription, layer order of the thread relative to the figure, rotation angles. Unknown: creator, original publication and license.

## Tool notes
`analyze.py` palette sampling produced `share_estimate` values above 1, so its blueprint could not be saved. Cause (corrected after inspection): `getcolors()` returns `(pixel_count, palette_index)` pairs, and the share denominator summed the palette index (`item[1]`) instead of the pixel count (`item[0]`); the pair order itself was read correctly. Fixed in PR #25 (`fix/analyze-palette-share`). Re-running the fixed tool on this image confirmed the recorded palette values; no measurements were changed.
