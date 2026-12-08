# Skill: Repair and consistency audit

## Purpose
Find and safely repair broken references, indexes, schema drift, missing assets, and stale exports without deleting user data.

## Checks
1. Orphan cards: card exists but no index row.
2. Dead rows: index row points to a missing card.
3. Duplicate index rows or duplicate IDs.
4. Missing image/plate assets and broken paths.
5. Schema drift or unsupported schema_version.
6. Index shards over about 200 rows.
7. Stale channel digest versus active Bible pointer.
8. Broken active or project-pinned Bible references.

## Mandatory reference rules
When auditing or repairing reference cards, original-image metadata, session ledgers, or plate assets, first read `docs/REFERENCE-DATA-MAP.md` and `docs/IMAGE-SESSION-TRACKING.md`. Never move or overwrite original image binaries; never mass-migrate legacy plate files as part of routine repair.

## Steps
1. Read manifest and only the relevant shards/folders.
2. Compare IDs and paths without scanning unrelated assets.
3. Classify each finding: safe automatic index repair, owner decision, or blocked.
4. Add missing index rows only after confirming the card exists and validates.
5. Report dead rows; do not delete them automatically.
6. Report missing assets and offer Tier 2/Tier 3 recovery.
7. Never rewrite a locked Bible or change an active pointer during repair.
8. Re-read every repaired file and record exact changes in a PR.

## Outputs
Repair report with finding, evidence, severity, proposed action, applied action, and verification.

## Failure handling
If files changed concurrently or a SHA mismatch occurs, re-read and reconcile. If schema version is newer than the agent understands, refuse to write. Never delete or mass-rename.
