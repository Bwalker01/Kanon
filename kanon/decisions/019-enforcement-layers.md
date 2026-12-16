---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-019: Enforcement Layers

> **Decision:** Kanon's guarantees rest on four layers. The host's branch rules, Kanon's App identity and `kanon verify` as a required check are the guarantees; the guard and the harness's deny rules give early warning. Settles ADR-013.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-007 and ADR-013.

## Context

- The guard reads command text, so Phase 1 kept finding bypasses: rounds C5 and C6 left K-420 to K-425 and K-441 to K-445 open (ADR-013, Consequences).
- Assistants other than Claude Code have no hooks, so a hook cannot be the guarantee once other harnesses are supported (roadmap, Phase 7).
- The owner dropped `guard-bypass-fixes` (Q-4).

## Decision

| Layer | Guarantees | Test |
|---|---|---|
| Host branch rules | Nothing reaches `main` except by a pull request that a code owner merges, with merge commits, no force push or deletion, and the check job passing | `tests/test_github.py` (`protect` against recorded responses); live state read by `kanon github check` (untested live for the ruleset) |
| Kanon's App identity | Agents act on the host only as the App, so the person's merge is a separate identity's act (ADR-014, ADR-016) | `tests/test_github.py`, `tests/test_identity.py` |
| `kanon verify`, required in CI and run by the pre-commit hook | Approvals match their hashes, merges follow review, records follow the layout and writing rules | `tests/test_verify.py`, `test_verify_merge.py`, `test_verify_scope.py`, `test_approve.py` |
| Guard and deny rules (Claude Code) | Early warning only: blocks modelled destructive deletions, reviewer writes and `gh` writes; denies `kanon approve` and edits to `kanon.toml` | `tests/test_guard.py`; deny rules: `tests/test_approve.py`, `tests/test_github.py`, written but not exercised live |

- **Guard findings by layer**, assigned by where each fix lives (`kanon/work/2026-11-18-destructive-command-guard.md`; `kanon/work/2026-11-16-phase-1-plan.md`, section 4):
  - Guard (`guard.py`, `tests/test_guard.py`): K-29, K-101 to K-114, K-260 to K-268, K-341, K-343 to K-345, K-351, K-360 to K-363, K-367, K-368, K-384, K-407.
  - Guard, known limits, covered by the host and `verify` layers: K-265 (false blocks), K-420 to K-425, K-441 to K-445.
  - Deny rules (`sync.py`): K-347.
  - `verify`, approvals and the merge hook (`approve.py`, `branch.py`, `verify.py`): K-346, K-348 to K-350, K-364, K-365, K-380 to K-383, K-400, K-401.
  - Host (`github.py`, `desk.py`): K-402 to K-405.
  - K-366 and K-369 are cited in no code or test; P2-13 confirms their layer. K-115 (cost display) is not enforcement.
- **ADR-013:** accepted as written, except that its Consequences no longer point to `guard-bypass-fixes`; its "tamper-evident only" bypasses stay, and the host layer is what makes the merge tamper-proof.
- **CI (amends ADR-007):** the check job, holding tests, `kanon verify` and the ADR-021 gates, is a required status check on `main` in the ruleset.

## Basis

- Owner answer Q-4; inter-phase decision D-3 (`kanon/work/2026-12-07-inter-phase-roadmap.md`).
- `src/kanon/github.py` `protect`; ADR-015 Consequences (ruleset requiring both matrix jobs).

## Consequences

- Fixing a guard bypass is optional work: a missed pattern cannot put unreviewed work on `main`.
- A solo owner bypasses the rules as administrator (K-404), so the host layer holds for others' changes and records the owner's own merges.
- Owner action, recorded in P2-13's work file: add each new required check (ADR-021 jobs) to the `main` ruleset.
- P2-13 adds a test per guarantee where one is missing, including a live check of the ruleset.
