# Skill: Library keeper

## Purpose
Maintain canonical cards, vocabulary, IDs, index rows, and quality feedback while preserving lineage and source truth.

## Inputs
- New or existing card, source notes, intended type, and target shard.
- Optional owner curation decision or feedback.

## Mandatory reference rules
When creating or maintaining a reference card or reference assets, first read `docs/REFERENCE-DATA-MAP.md` and `docs/IMAGE-SESSION-TRACKING.md`. Never combine independent image records. Preserve the original-image owner-upload boundary.

## Steps
1. Read `schema/card-common.md`, the relevant type schema, `schema/vocab.yaml`, and `schema/ids.md`.
2. Validate required common fields and card-specific fields. Reject unknown schema versions.
3. Generate a unique ID matching `<type>-<yyyymmdd>-<4hex>`; check for collision before writing.
4. Normalize tags through vocabulary aliases. State every mapping. Add unknown terms to `vocab-proposals.md`; never silently add canonical terms.
5. Record source, rights, evidence, confidence, and `derived_from`. Default uncertain rights to reference-only.
6. Search the target shard and nearby cards for duplicates. Ask before filing a lookalike.
7. Save the card to its canonical folder. Cards are the source of truth.
8. Add exactly one compact index row: `{id, summary, school, beats, mood, quality, path}`. Update the index last.
9. Re-read card and index; verify the ID appears exactly once and the path resolves.
10. Deprecate by changing status and moving to `library/archive/` only with owner-approved handling; never delete.
11. Use one logical change per commit and a PR for review.

## Index row rules
- Keep summaries one line and useful for retrieval.
- Keep each shard near 200 rows; split by school or beat and update manifest pointers if it grows beyond that.
- Never include full card details in index rows.
- Do not index a card before its file exists.

## feedback.record
1. Locate card by exact ID and read current content.
2. Update `quality.rating` (0–5) and increment `quality.uses` only when a real use occurred.
3. Append a concise feedback rationale to the card or its feedback log.
4. Preserve all other fields and lineage; re-read after writing.

## Outputs
Validated card, one index row, optional vocabulary proposal, and verification notes.

## Failure handling
Stop on ID collision, missing source provenance, schema drift, or SHA mismatch. Re-read and reconcile concurrent changes; never overwrite blindly.
