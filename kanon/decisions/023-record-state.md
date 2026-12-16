---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-023: Record State

> **Decision:** A work file states the condition for its completion and Git supplies the event: when its pull request's merge commit is on `main`, a work file with a matching Result row, or with every item approved, is complete with no further commit.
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
| Change request | `kanon request-changes` row on the work branch; `kanon github sync` writes the host's (kept) | read back without a commit, Phase 5 |
| Resolve an action or finding | Row written on the work branch before merge | after merge: interactive marking, Phase 4 |
| Close without merge | `kanon github sync` writes a row and reopens the work (K-401, kept) | read back without a commit, Phase 5 |

- **Completion rule:** the merge commit "Merge pull request #N" is on `main`, and at that commit the work file has a Result row "Approved on merge of pull request #N", or an approval row for every item in its Work Items with at least one naming #N. The written `status` does not matter. Item rows alone approve only their items.
- **Effective state:** tools show the derived state; the frontmatter `status` is the last state written on the branch.
- **Identity:** approval identity follows ADR-003, ADR-013 and ADR-015: the assistant never approves, and a result is approved by a code owner's merge on the host (ADR-019). A merge commit that exists only in a local clone counts for nobody: `main` is read from the host's copy after a fetch, and `verify` in CI checks the merge it runs on.
- **Existing records** are read as they stand (Q-8); those without a matching Result row, or with items approved outside item branches, keep their written status.
- **Out of scope:** status lines in `README.md` and the roadmap, which are documentation.

## Basis

- Trial on this repository's history, 2026-12-16: of 22 merges into `main`, 10 carried a work file whose row names that merge's pull request. Under the rule, 8 read as complete at the merge: Result rows in #6, #14 and #23 (the case of `0cb1c88`), and single items approved in #9 to #13. Two do not: #15 left items CP-1 and CP-4 without approval rows, and #4's row names neither a result nor an item. Both were treated as complete by their merges and closed by later commits (`5f1dc7b`, `ca4b39b`), which this rule would still need.
- Owner request, `kanon/sources.md` section 22; inter-phase decision D-15 and Q-12.

## Consequences

- Partly merged items: `kanon github pr` writes approval rows only for items merged through item branches (`src/kanon/github.py`, `_mark_on_merge`), so work with other items never meets "every item approved". P2-12 makes it write a Result row on merge in that case.
- Failure cases: a squash or rebase merge leaves no merge commit, so the written status applies; a shallow clone reports that history is incomplete (verify-shallow-clone); a reverted merge reads as complete until Phase 5.
- P2-12 builds the derivation after P2-11 and tests each event with a Phase 2 source.
- ADR-007 and ADR-015: the merge is the completion event. ADR-009: `status` means the last written state. ADR-011: the Desk shows effective state.
