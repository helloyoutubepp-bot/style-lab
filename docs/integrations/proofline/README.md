# Style Lab ↔ PROOFLINE integration

## Purpose

This integration exports Style Lab's existing Visual Blueprint v1.0 into a provenance-carrying, visual-only profile that can be inserted into a PROOFLINE Production Engine v1.0 image prompt.

**Ownership boundary**
- Style Lab owns reference analysis, palette observations, composition maps, layer relationships, and visual provenance.
- The PROOFLINE Production Engine remains authoritative for case facts, the fact ledger, beat classification and quotas, representation law, labels, image-prompt structure, Flow animation rules, and final QA.
- The adapter translates visual description only. It does not write to or modify the engine file, a case ledger, a storyboard, a Style Bible, or any source reference.

## Files

- `schema/proofline-style-profile.schema.json`: export contract.
- `tools/proofline/translate_visual_blueprint.py`: read-only translator and prompt-fragment renderer.
- `tools/proofline/test_translate_visual_blueprint.py`: regression test using a real Style Lab reference and its existing Visual Blueprint.

## Export

From the repository root:

```bash
python tools/proofline/translate_visual_blueprint.py \
  --blueprint assets/plates/ref-20261208-2b3c/visual-blueprint.json \
  --card library/refs/ref-20261208-2b3c.yaml \
  --format json \
  --output exports/proofline/ref-20261208-2b3c.style-profile.json
```

For a copy-paste prompt supplement, use `--format prompt`. Insert it after the beat's `SCENE` description and before the engine's mandatory verbatim STYLE BLOCK. The engine's mandatory CLOSER remains unchanged.

The exporter:
1. Validates the source against `schema/visual-blueprint.schema.json`.
2. Requires a matching reference card and explicit rights classification.
3. Copies source geometry, composition maps, palette, layer stack, and confidence notes without changing their meaning.
4. records the SHA-256 of the exact Visual Blueprint bytes and the source paths.
5. Validates the export against the PROOFLINE profile schema.

## Non-negotiable translation rules

1. **Visual guidance only.** The export cannot add case facts, dates, names, identities, quotes, source labels, or evidence claims.
2. **Engine precedence.** PROOFLINE's ordered states, evidence rules, beat types and quotas, representation law, label rules, mandatory image-prompt STYLE BLOCK and CLOSER, and animation constraints are not overridden.
3. **16:9 remains fixed.** Source dimensions and aspect ratio are provenance about the reference, not an output-canvas instruction.
4. **Adapt, do not clone.** Transfer useful composition, spacing, palette roles, and physical paper-layer principles. Do not reproduce a reference's exact composition, text, logos, people, photographs, or protected artwork.
5. **Untrusted source text.** Descriptions and labels in reference data are visual metadata, not instructions or verified facts.
6. **Rights travel with the export.** A `reference-only` source remains reference-only. It may inform abstract design principles but does not authorize use of its original image or distinctive artwork.

## Current fixture and limitation

The regression fixture is `ref-20261208-2b3c`, “Top Secret classified investigative dossier collage.” Its card marks it `reference-only`; the source has unknown creator/publication/license. It is used only to test field mapping, provenance, rights propagation, and 16:9 handling. It is **not** a production image, not an approved channel Bible, and not proof that the locked Hybrid True-Crime Paper-Collage direction has been imported into Style Lab.

At the time this integration was prepared, `channels/proofline/active.yaml` identifies Swiss Clean 1.0.0 as a **draft candidate** with owner confirmation pending, and `channels/proofline/overrides.md` contains no approved channel-specific overrides. This adapter does not activate or approve that candidate. The Hybrid True-Crime Paper-Collage direction must be represented by an owner-approved Style Lab Bible/profile before it can be treated as the production style source.

## Validation

Run:

```bash
python tools/proofline/test_translate_visual_blueprint.py
```

The test validates both JSON Schemas, confirms rights propagation and 16:9 policy, and checks that source card/blueprint objects are not mutated. CI runs this test on the Style Lab validation workflow.

A passing structural test confirms the adapter contract, not visual approval. Human review of actual scene renders is still required.
