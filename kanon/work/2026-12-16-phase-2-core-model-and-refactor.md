---
type: work
status: planning
updated: 2026-12-16
---

# Phase 2: Core Model and Refactor

> **Summary:** Decide Kanon's core model, enforcement layers, footprint, standards, work keys, record state and distribution
> (D-2 to D-5, D-12, D-15, D-16), then refactor the engine into that structure (`kanon/docs/roadmap.md`, Phase 2).
> **Decision needed:** None yet: Kritos reviews this plan next.

## 1. Plan

| Field | Value |
|---|---|
| Output | Seven decision records (ADR-018 to ADR-024); the roadmap updated for an npm package in 1.0 (Q-6); the engine restructured into a shared core and replaceable modules with built-in defaults; work keys; a record state model; lint, format, type and coverage gates in CI; a smaller project footprint |
| Inputs | `kanon/docs/roadmap.md` Phase 2; `kanon/work/2026-12-07-inter-phase-roadmap.md` (D-2 to D-5, D-12, D-15, C-2, C-4, C-9, C-13, Q-3, Q-10, Q-12); `kanon/sources.md` sections 21 to 23; owner answers in section 2; ADR-001 to ADR-017; `src/kanon/`, `tests/` |
| Acceptance | Section 1.5 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |
| Group round limit | 2 (owner, 2026-11-16) |

### 1.1 Starting Point

| Finding | Evidence |
|---|---|
| Helpers are duplicated across modules | `_git` is defined in `branch.py`, `desk.py`, `github.py` and `verify.py`; work-file table and section parsing exists separately in `approve.py` (`_split`, `_cells`, `_heading_name`), `desk.py` (`_split`, `_cells`) and `verify.py` (`_sections`, `_table`, `_cell`) |
| Large modules mix concerns | `github.py` 726 lines, `verify.py` 665, `guard.py` 652, `desk.py` 601, `cli.py` 443 (`wc -l src/kanon/*.py`, 2026-12-16) |
| No code-quality tooling | `pyproject.toml` lists only `pytest` as a development dependency; no lint, format, type or coverage configuration; CI (`.github/workflows/check.yml`) runs `pytest` and `kanon verify` |
| Engine material is written into each project | `kanon init` writes `kanon/docs/conduct-and-writing.md` and the five role files (`src/kanon/init.py`, lines 98 and 105) |
| Completion needs a follow-up commit | Commit `0cb1c88` on this branch marks the inter-phase work complete after the merge of pull request #23 (C-13) |
| Test base | 372 tests in 18 files (`tests/`, 2026-12-16) |

### 1.2 Approach

Design first, then one refactor (Q-3 of the inter-phase work). Group A writes the decisions and changes no code. The owner approves them at a review point. Group B then builds them, each item on its own branch. Behaviour stays as in Phase 1 except for the intended changes listed in each item.

### 1.3 Work Items

| ID | Item | Delivers | Acceptance (a wrong result fails) |
|---|---|---|---|
| P2-01 | Core model (D-2) | ADR-018: entities (project, lifecycle, stage, work, artefact, person, decision, action); module interfaces for lifecycle, branch strategy, review policy, host, tracker and harness; one plugin format for built-ins, local installs and later Pantheon entries; two or three package structures with trade-offs for the owner to choose from (Q-1) | Every module interface names its inputs, outputs and the built-in default; every current command maps to the model; the owner's structure choice is recorded |
| P2-02 | Enforcement layers (D-3) | ADR-019: what the guard, `verify`, Kanon's App identity and host branch protection each guarantee, with a test for each guarantee; settles ADR-013. The `guard-bypass-fixes` branch is dropped (Q-4) | Each Phase 1 guard finding (K-360 to K-445) is assigned to a layer; each guarantee names the test that proves it or is labelled untested |
| P2-03 | Project footprint (D-4) | ADR-020: what a project holds (configuration, decisions, work, stage artefacts) and where engine documentation lives; a target file list | The target list is smaller than what `kanon init` writes today; every removed file has a stated new home |
| P2-04 | Engineering standards (D-5) | ADR-021: Kanon's own standards (Ruff lint and format, mypy strict on the shared core and new modules, line and branch coverage of at least 85 percent, duplication and module size rules); for projects, standards as a configurable, swappable profile per ecosystem in the plugin format, which adopts the tools a project already uses (Q-3) | Each rule for Kanon names the tool, its setting and where CI enforces it; a project profile for a second ecosystem (Node.js) is described without engine changes |
| P2-05 | Work keys (D-12) | ADR-022: key format `<PREFIX>-<n>`, prefix chosen at setup, a tracker's key when connected, parts addressed as `<KEY>/<n>`; branch names carrying the key; migration of existing records (work files, ADR references, Review rows) | A mapping from every current code type (P1-, A-, K-, Q-, R-, C-, D-, L-) to the new form; migration keeps every existing link resolvable |
| P2-06 | Record state (D-15) | ADR-023: investigation of where work state lives (written in the work file, derived from Git and host events, or held beside the branch), with each option tried against this repository's history; the chosen method; the write path for interactive marking in Phase 4; approvals keep ADR-003 and ADR-013 identity | The chosen method shows `0cb1c88`'s case (completion after a merge) with no follow-up commit; each option's cost and failure cases are recorded |
| P2-07 | Distribution (D-16) | ADR-024: how Kanon reaches each ecosystem's package manager with one engine: PyPI and npm in 1.0 (Q-6), Java build tools and others after 1.0; options compared (for example per-ecosystem launchers over one engine, prebuilt platform binaries published through npm, or a runtime requirement); what is shared and what is per ecosystem; amends ADR-005 | Each option names its runtime requirement for users, its build and CI cost, and what it duplicates; the chosen option keeps one engine and one record format across ecosystems |
| P2-08 | Tooling baseline | The D-5 tools configured and run on the current code before any refactor; coverage measured; CI gates added; existing violations listed and fixed or recorded | CI fails on a lint, format or type error and on coverage below the threshold; the baseline numbers are recorded in section 4 |
| P2-09 | Shared core | One work-file document model (frontmatter, sections, tables, Decision rows), one Git adapter and one settings loader, replacing the duplicates in section 1.1 | No module defines its own `_git`, section or table parser; tests for the shared core; all existing tests pass |
| P2-10 | Interfaces and defaults | The D-2 interfaces with built-in defaults in the plugin format: the Phase 1 plan and item flow as the default lifecycle and branch strategy, the current review loop, GitHub as host, no tracker, Claude Code as harness; `cli.py` split by command | Each default loads through the same plugin mechanism a later entry would use; a test replaces one default with a stub plugin without engine changes |
| P2-11 | Work keys and migration | D-12 implemented: key allocation, branch names, part addressing; this repository's records migrated by a script | `kanon verify` passes on the migrated repository; the migration script is idempotent; old codes are found only in archived or quoted text |
| P2-12 | Record state | D-15 implemented in `verify`, the Desk and `kanon status` | A work file whose pull request has merged shows as complete with no further commit; a test covers merge, close and change request |
| P2-13 | Footprint and enforcement | D-4: engine material moved out of what `kanon init` writes, `kanon sync` and this repository updated; D-3: the changes ADR-019 requires to the guard, `verify` and CI | `kanon init` on an empty repository writes exactly the ADR-020 list; the ADR-019 tests pass |
| P2-14 | Phase exit | The roadmap exit checks run and recorded | Phase 1 tests pass, except those rewritten for intended changes, which are listed with reasons; footprint and coverage targets met; P2-12's acceptance shown on this work file's own merge |

**Order:** P2-01 first; then P2-02 to P2-07 (review group A); owner design review; then P2-08, P2-09, P2-10, then P2-11 and P2-12, then P2-13, then P2-14 (review groups B1 to B3, section 1.4).

### 1.4 Review Points and Branches

| Point | Content | Owner decides |
|---|---|---|
| Group A | P2-01 to P2-07 (ADRs and the roadmap update) | Approves ADR-018 to ADR-024, the structure option (Q-1) and the roadmap change for npm (Q-6) |
| Group B1 | P2-08, P2-09 | Accepts the baseline and shared core |
| Group B2 | P2-10 to P2-12 | Accepts interfaces, work keys and record state |
| Group B3 | P2-13, P2-14 | Approves the Phase 2 result |

- **Branches and pull requests:** per Q-2. Until P2-11 lands, Phase 2's own work uses the Phase 1 scheme (`kanon/<work>/plan`, `kanon/<work>/<item>`) and current codes.
- **Reviews:** Kritos, at most two rounds per group; findings and cost recorded in sections 4 and 6.

### 1.5 Phase Acceptance

The roadmap's Phase 2 exit: Phase 1 tests pass except those rewritten for the intended changes; footprint and coverage targets in ADR-020 and ADR-021 met; ADR-024's distribution option chosen; a merged work file shows as complete with no further commit. Each item's own acceptance is in section 1.3.

### 1.6 Risks

| Risk | Handling |
|---|---|
| The refactor changes behaviour without notice | P2-08 measures coverage before P2-09 starts; intended changes are listed per item; the Phase 1 tests run on every item |
| Phase 3 work leaks into Phase 2 | The default lifecycle and branch strategy reproduce Phase 1; stages and stage branches wait for Phase 3 |
| Review cost repeats Phase 1's overruns | Group limits of two; cost recorded per group; overruns go to the owner |
| A record state option depends on the host | P2-06 tries each option on local Git history first; host read-back is Phase 5 |
| An npm package in 1.0 adds a second distribution channel and its build cost; npm users may lack Python | P2-07 compares options by user runtime requirement and CI cost before anything is built; the roadmap's Phase 8 carries the npm publishing pipeline |
| Windows and Linux differ | CI keeps its Ubuntu and Windows matrix (`.github/workflows/check.yml`) |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-16 | Q-1 Engine structure. (a) P2-01 proposes two or three package structures with trade-offs and the owner chooses at the group A review; (b) the owner gives a target structure now. Recommended and default: (a) | 2026-12-16: (a) |
| 2026-12-16 | Q-2 Work files and pull requests. (a) this file holds the plan and group A (one pull request for the ADRs); each group B item gets its own work file and pull request; (b) one work file and one pull request for all of Phase 2, as in Phase 1. Recommended and default: (a), since smaller reviews match the owner's direction (`kanon/sources.md` section 21, paragraph 11) | 2026-12-16: (a) |
| 2026-12-16 | Q-3 Starting standards for D-5. (a) Ruff for lint and format, mypy strict on the shared core and new modules, line and branch coverage of at least 85 percent, all gated in CI; (b) no starting point; P2-04 proposes from scratch. Recommended and default: (a), refined in P2-04 | 2026-12-16: (a) for Kanon itself, configurable and swappable for projects, with other ecosystems in view; verbatim in `kanon/sources.md` section 23 |
| 2026-12-16 | Q-4 The `guard-bypass-fixes` branch. (a) Kritos reviews it as input to D-3, and fixes that suit the chosen layers are carried into P2-13; (b) the branch is dropped and the guard redesigned under D-3. Recommended and default: (a) | 2026-12-16: (b), "Drop it"; deletion is owner action A-1 |
| 2026-12-16 | Q-5 "forge" in the Q-3 answer. (a) a typo for Kanon; (b) a planned rename; (c) something separate. No default | 2026-12-16: (a), "Kanon (typo)" |
| 2026-12-16 | Q-6 Other package managers. (a) language-neutral design now, npm and Java after 1.0; (b) npm in 1.0 too; (c) all in 1.0. Recommended and default: (a) | 2026-12-16: (b), "npm in 1.0 too"; D-16 added as P2-07 and the roadmap updated in group A |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Delete the `guard-bypass-fixes` branch on GitHub | Bwalker01 | | no |

### A-1: Delete the Guard Bypass Fixes Branch

1. In a terminal on your computer, in a clone of `Bwalker01/Kanon`, run `git push origin --delete guard-bypass-fixes`. Alternatively, delete it from the repository's Branches page on GitHub.
2. Confirm: `git ls-remote --heads origin` does not list `guard-bypass-fixes`, then reply `done phase-2-core-model-and-refactor A-1`.

## 4. Review

Not yet reviewed.

## 5. Decision

Pending.

## 6. Cost

Recorded when work starts.
