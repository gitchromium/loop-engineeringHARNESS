---
name: harness-execute
description: Phase 2 execute protocol — worktree, implementer, verifier council, draft PR.
---

# Harness Execute (Phase 2)

## When to use

After Phase 1 `plan-approved` tag exists. User or Cursor triggers `harness phase2 execute`.

## Protocol

1. **Gate:** `git tag phase1/{run-id}/plan-approved` must exist
2. **Worktree:** `phase2/{run-id}-execute` branch + optional worktree path
3. **Maker:** implementer edits in worktree only — never auto-merge
4. **Checker:** `harness phase2 verify` runs verifier council at `verify_implement` phase
5. **PR:** `harness phase2 propose-pr` opens **draft** PR (or writes `pr-proposal.md` without `gh`)
6. **Human:** review and merge manually

## Artifacts

| Path | Role |
|------|------|
| `runs/{id}/04-execute/implementer-brief.md` | Scope for maker |
| `runs/{id}/05-verify-council/council-brief.md` | Verifier evidence |
| `eval/scores/{id}.json` | Council score hook |

## Denylist

- No auto-merge
- No commits to `main` from harness CLI
- Verifier council must not be the same session as implementer
