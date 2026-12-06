# Skill: Retrieve design inspiration

## Purpose
Translate a story beat into a small, Bible-compatible inspiration packet. The library suggests; the pinned Bible decides.

## Capability check
For `lab.capabilities`, state whether the current agent can read repository text, search code, view images, write text, write binary, create branches, and open PRs. Mark each yes/no/unsure. If write is false, operate read-only and do not adapt or file feedback.

## Inputs
A request such as:

```yaml
op: retrieve.beat
channel: proofline
bible: active
beat: {type: reveal, emotion: dread, intensity: 7, duration_s: 6, script_excerpt: ""}
constraints: {aspect: "16:9", exclude_ids: []}
mode: inspire
want: [layout, palette, idea, light, image_refs]
n: 3
```

Modes: `inspire`, `reuse`, `adapt`. Resolve `active` through `channels/<channel>/active.yaml`; verify the pointed version exists. For video work, the project's pinned Bible takes precedence over the channel pointer.

## Shared retrieval steps
1. Read `ENTRY.md`, `manifest.yaml`, the relevant index shard, then at most 5 cards and 2 images.
2. Filter by beat, mood, school, spectrum fit, aspect, rights, and `exclude_ids`.
3. Score candidates for story-function fit, Bible compatibility, and confidence. Explain the reason; do not present a ranking as objective truth.
4. If fewer than requested match, widen in order: drop mood, then school, then spectrum. Keep beat and Bible constraints.
5. If still empty, return a gap report and append it to `gaps.yaml` only if write access is authorized.
6. Never allow a library card to override the Bible. A conflict means adapt or reject.

## retrieve.beat
Return up to `n` items in an inspiration packet:
```yaml
packet_id: pkt-YYYYMMDD-xxxx
bible_used: slug@version
items:
  - id: idea-YYYYMMDD-xxxx
    why: ""
    fits_bible: adapt
    adaptations: []
    rights: reference-only
    image: ""
    confidence: inferred
gaps: []
```
Use confidence values observed, inferred, speculative. `fits_bible` is yes, adapt, or no.

## retrieve.by_id
Fetch one exact card ID. Confirm the ID, status, rights, path, and `derived_from`. Do not substitute a similar card if missing; report not found.

## retrieve.palette
Return palette cards or palette roles compatible with the requested Bible. Explain estimated/measured status, ratios, contrast, forbidden pairs, and required remapping. Never imply estimated hex values were measured.

## retrieve.layout
Return layout recipes matching beat and aspect. Explain hierarchy, eye path, safe areas, responsive limits, and any changes needed for Bible compatibility.

## retrieve.idea
Return idea cards by story function, beat, mood, or school. Explain the metaphor and how it advances the narrative rather than merely decorating it.

## idea.adapt
Clone a source card into `projects/<video-id>/adaptations/`, assign a new ID, preserve `derived_from`, and document every transformation. Adapt color by semantic role to match the pinned Bible. Never overwrite the source card. Promote to shared library only after owner approval.

## Rights and output rules
Reuse mode is allowed only for `rights: reusable`. Refuse reuse of reference-only material; offer an original adaptation instead. Output the card path and image path when available. A packet is guidance, not a finished storyboard.

## Failure handling
Report broken active/pinned Bible pointers; do not guess a fallback unless owner directs. Report empty results with widened filters and gaps. Refuse unsupported rights, unsafe data, or schema versions the agent cannot read.

## Example
A reveal beat with dread and intensity 7 may return a torn-paper evidence-reveal layout as `adapt`, explaining how the pinned palette and type hierarchy should be applied.
