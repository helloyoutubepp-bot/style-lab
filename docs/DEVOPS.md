# Git and release operations

## Branch model
- main is the only integration branch and must remain protected.
- Use one short-lived branch per coherent task: ingest/<ref-or-batch-id>, build/<scope>, fix/<issue-or-file-id>, docs/<topic>.
- Branch from latest main. Do not stack unrelated tasks or reuse completed branches.
- Never commit directly to main, force-push, rebase published shared branches, or rewrite history.

## Commit discipline
- Use Conventional Commits: feat, fix, docs, test, chore, refactor.
- One logical change per commit. Keep commits small and descriptive.
- Re-read every changed file from the target branch before claiming success.

## Pull request lifecycle
1. Create a purpose-specific branch from current main.
2. Validate schemas, paths, IDs, image storage and indexes.
3. Re-read all changed files from the branch.
4. Open one PR with summary, files changed, validation, rights/provenance, limitations and risks.
5. Never approve or merge your own PR. Owner reviews and merges.
6. After merge, verify the merge commit and main contents.
7. Delete a short-lived branch only after confirming its PR is merged and it is not protected or used elsewhere. Never delete main or a branch with an open PR.

## Branch hygiene
- Keep main, active task branches, and explicitly retained support branches.
- After each merge, classify branches as protected, active PR, merged/stale, or orphaned.
- Retain branches for open PRs. Delete only merged or owner-confirmed abandoned branches.
- Never mass-delete by prefix. Check PR state and ancestry individually.
- If connector permissions do not expose branch deletion, report exact stale names and provide a GitHub UI action; never claim deletion.

## Repository protections
- Protect main: require PR, owner approval, dismiss stale approvals, require conversation resolution, require linear history, block force pushes and deletion.
- Do not enable auto-merge or bypass protections without owner approval.
- Prefer squash merge for task PRs where linear history is desired.

## Ingestion completion checklist
- Read `docs/REFERENCE-DATA-MAP.md` and `docs/IMAGE-SESSION-TRACKING.md` before decoding or ingesting.
- Canonical card follows `schema/card-common.md` and `schema/ref-card.md`.
- Owner manually uploads the original to `assets/images/<ref-id>.<ext>`; agent verifies and records the exact path and blob SHA. Until then, the record is explicitly pending and ingestion is not complete.
- Every reference has its own `assets/plates/<ref-id>/` directory and independent sidecars.
- Batch/session journals track each image independently; no combined decode records.
- Exactly one index row exists; update index last.
- Re-read every changed path and verify image blob presence when marked verified.
