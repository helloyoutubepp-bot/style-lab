# Skill index and operation map

| Manifest operation | Skill |
|---|---|
| `lab.capabilities` | `retrieve/SKILL.md#capability-check` |
| `retrieve.beat` | `retrieve/SKILL.md#retrievebeat` |
| `retrieve.by_id` | `retrieve/SKILL.md#retrieveby_id` |
| `retrieve.palette` | `retrieve/SKILL.md#retrievepalette` |
| `retrieve.layout` | `retrieve/SKILL.md#retrievelayout` |
| `retrieve.idea` | `retrieve/SKILL.md#retrieveidea` |
| `idea.adapt` | `retrieve/SKILL.md#ideaadapt` |
| `ingest.image` | `ingest/SKILL.md` |
| `bible.list`, `bible.get`, `bible.clone`, `bible.build` | `bible-builder/SKILL.md` |
| `bible.remix` | `bible-remix/SKILL.md` |
| `bible.test` | `test-pack/SKILL.md` |
| `bible.activate`, `bible.lock` | `bible-builder/SKILL.md#owner-only-lifecycle-actions` |
| `feedback.record` | `library-keeper/SKILL.md#feedbackrecord` |
| `repair.run` | `repair/SKILL.md` |

All operations are constrained by `ENTRY.md`, `AGENTS.md`, and the current owner instruction. The agent may describe owner-only actions but may not perform them without explicit owner authorization.
