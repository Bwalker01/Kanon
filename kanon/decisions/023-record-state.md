---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-023: Record State

> **Decision:** A work file states the condition for its completion and local Git supplies the event: a work file whose "Approved on merge of pull request #N" row matches a merge commit on `main` is complete, with no further commit.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-007, ADR-009, ADR-011 and ADR-015.

## Context

- Completing work needs a commit after its merge, as `0cb1c88` did for pull request #23, and the owner asked that it should not (`kanon/sources.md`, section 22).
- Pull requests merge with merge commits only (ADR-014), titled "Merge pull request #N from ...".

## Options

| Option | Cost | Failure cases |
|---|---|---|
| Written in the work file (today) | A commit after every merge, through a pull request or an administrator push to `main` | A forgotten commit leaves the state wrong |
| Held beside the branch (Git notes or a `refs/kanon/` ref) | Fetch and push settings in every clone; the App needs write access to a ref the ruleset does not cover | A clone without the settings sees no state; concurrent writers conflict |
| Derived from local Git (chosen) | `kanon status`, the Desk and `verify` read merge commits on `main` | Squash or rebase merges, shallow clones and reverted merges (below) |

## Decision

| Event | Source in Phase 2 | Later |
|---|---|---|
| Approve plan or item | Decision row written on the work branch before merge | none |
| Approve result, merge, complete | Merge commit on `main` matching the row's pull request number | other hosts' merge formats through the host interface |
| Change request | `kanon request-changes` row on the work branch | host change requests read back, Phase 5 |
| Resolve an action or finding | Row written on the work branch before merge | after merge: interactive marking, Phase 4 |
| Close without merge | none | host read-back, Phase 5 |

- **Effective state:** tools show the derived state. The frontmatter `status` is the last state written on the branch, and `verify` treats `awaiting-approval` with a matching merge as complete.
- **Existing records** are read as they stand; their rows already state the condition (Q-8).
- **Out of scope:** status lines in `README.md` and the roadmap, which are documentation.

## Basis

- Trial on this repository's history, 2026-12-16: of 22 merges into `main`, 10 carried a work file whose row names that merge's pull request number (#4, #6, #9 to #15, #23). Each reads as complete at its merge commit, including #23, the case of `0cb1c88`.
- Owner request, `kanon/sources.md` section 22; inter-phase decision D-15 and Q-12.

## Consequences

- Failure cases: a squash or rebase merge leaves no merge commit, so the written status applies; a shallow clone reports that history is incomplete (verify-shallow-clone); a reverted merge reads as complete until Phase 5.
- P2-12 builds the derivation after P2-11 and tests each event with a Phase 2 source.
- ADR-007 and ADR-015: the merge is the completion event. ADR-009: `status` means the last written state. ADR-011: the Desk shows effective state.
