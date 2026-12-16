---
type: work
status: awaiting-approval
updated: 2026-12-16
---

# Phase 2: Core Model and Refactor

> **Summary:** Decide Kanon's core model, enforcement layers, footprint, standards, work keys, record state and distribution
> (D-2 to D-5, D-12, D-15, D-16), then refactor the engine into that structure (`kanon/docs/roadmap.md`, Phase 2).
> **Decision needed:** Review and merge pull request #24 on GitHub; the merge is the approval.

## 1. Plan

| Field | Value |
|---|---|
| Output | This file: the Phase 2 plan and group A, which delivers seven decision records (ADR-018 to ADR-024) and the roadmap update for npm in 1.0 (Q-6). Group B, in its own work files (section 1.4): the engine restructured into a shared core and replaceable modules with built-in defaults; work keys; a record state model; lint, format, type and coverage gates in CI; a smaller project footprint |
| Inputs | `kanon/docs/roadmap.md` Phase 2; `kanon/work/2026-12-07-inter-phase-roadmap.md` (D-2 to D-5, D-12, D-15, C-2, C-4, C-9, C-13, Q-3, Q-10, Q-12, section 1.2); `kanon/sources.md` sections 21 to 24; owner answers in section 2; ADR-001 to ADR-017; `src/kanon/`, `tests/` |
| Acceptance | Section 1.5 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |
| Group round limit | 2 (owner, 2026-11-16) |

### 1.1 Starting Point

| Finding | Evidence |
|---|---|
| Git access and document parsing are duplicated | `_git` is defined in `branch.py`, `desk.py`, `github.py` and `verify.py`, and `subprocess.run(["git", ...])` is also called directly in `approve.py`, `github.py`, `init.py`, `usage.py` and `verify.py`; work-file section and table parsing exists separately in `approve.py` (`_split`, `_cells`, `_heading_name`), `desk.py` (`_split`, `_cells`), `verify.py` (`_sections`, `_table`, `_cell`), `branch.py` and `usage.py` |
| Large modules mix concerns | `github.py` 726 lines, `verify.py` 665, `guard.py` 652, `desk.py` 601, `cli.py` 443 (`wc -l src/kanon/*.py`, 2026-12-16) |
| No code-quality tooling | `pyproject.toml` lists only `pytest` as a development dependency; no lint, format, type or coverage configuration; CI (`.github/workflows/check.yml`) runs `pytest` and `kanon verify` |
| Engine material and templates are written into each project | `kanon init` writes `kanon/docs/conduct-and-writing.md`, the five role files, `kanon/docs/roadmap.md`, `kanon/docs/learnings.md` and `kanon/sources.md` (`src/kanon/init.py`, lines 96 to 106) |
| Completion needs a follow-up commit | Commit `0cb1c88` on this branch marks the inter-phase work complete after the merge of pull request #23 (inter-phase C-13) |
| Approvals pin record text | An approval stores a SHA-256 of the plan or result text, and `verify` fails when that text changes (`src/kanon/approve.py`, `digest` and `check`); 12 of 21 work files carry such a hash, the others record approvals in chat or by merge; open work files can carry a plan approval hash before they merge (for example `kanon/work/2026-11-30-cloud-agent-parity.md` on its branch) |
| Test base | 737 tests collected in 16 test files; 735 pass and 2 are skipped (`uv run pytest`, round P1, 2026-12-16) |

### 1.2 Approach

Design first, then one refactor (inter-phase Q-3). Group A writes the decisions and the roadmap update and changes no code; the owner approves them by merging this file's pull request. Group B then builds them, one work file and pull request per item (Q-2). Behaviour stays as in Phase 1 except for the intended changes each item lists.

### 1.3 Work Items

**Group A (this file, decisions only):**

| ID | Item | Delivers | Acceptance (a wrong result fails) |
|---|---|---|---|
| P2-01 | Core model (D-2) | ADR-018: entities (project, lifecycle, stage, work, artefact, person, decision, action); module interfaces for lifecycle, branch strategy, review policy, host, tracker, harness and project standards profile (P2-04); one plugin format for built-ins, local installs and later Pantheon entries; the Phase 2 trust boundary for plugins (only built-ins and local paths named in `kanon.toml` load; enforcement modules cannot be replaced by a plugin; pinning and review wait for Phase 6); two or three package structures with trade-offs for the owner (Q-1); amends ADR-004 | Every interface names its inputs, outputs and built-in default; every current command maps to the model; the trust boundary is stated; the owner's structure choice is recorded |
| P2-02 | Enforcement layers (D-3) | ADR-019: what the guard, `verify`, Kanon's App identity and host branch protection each guarantee, with a test for each guarantee; settles ADR-013; amends ADR-007 (`verify` as a required check). The `guard-bypass-fixes` branch is dropped (Q-4) | Every guard finding in `kanon/work/2026-11-18-destructive-command-guard.md` and `kanon/work/2026-11-16-phase-1-plan.md` is assigned to a layer, including the open K-420 to K-425 and K-441 to K-445 recorded as known limits in ADR-013, whose reference to the dropped branch is removed; each guarantee names its test or is labelled untested; any host setting it needs is listed for an owner action |
| P2-03 | Project footprint (D-4) | ADR-020: what a project holds (configuration, decisions, work, stage artefacts) and where engine documentation and templates live; a target file list; amends ADR-009 | The target list is smaller than the files in section 1.1 row 4; every removed file has a stated new home |
| P2-04 | Engineering standards (D-5) | ADR-021: Kanon's own standards (Ruff lint and format, mypy strict on the shared core and new modules, line and branch coverage of at least 85 percent by the phase exit, duplication and module size rules); for projects, a standards profile per ecosystem through the P2-01 interface, configurable and swappable, which adopts the tools a project already uses (Q-3); Phase 2 builds the Python profile and describes a Node.js profile; the setup scan is Phase 7; amends ADR-007 (CI gates) | Each rule for Kanon names the tool, its setting and where CI enforces it; the Node.js profile is described against the interface without engine changes |
| P2-05 | Work keys (D-12) | ADR-022: key format `<PREFIX>-<n>`, prefix chosen at setup, a tracker's key when connected, parts addressed as `<KEY>/<n>`; branch names carrying the key; keys apply only to records created after P2-11 lands, and every existing record keeps its current codes (Q-8); the migration of old codes is recorded as technical debt in the roadmap backlog (P2-07); amends ADR-001 and ADR-009 | The rule for when keys start is stated; no existing record is changed by the decision; the backlog item names the scope of a later migration (work files, decisions, documents) and that Git history, commit messages and source comments stay out of it |
| P2-06 | Record state (D-15) | ADR-023: where work state lives (written in the work file, derived from local Git, or held beside the branch), each option tried against this repository's history; for each event (complete, resolve, merge, approve, close without merge, change request) the Phase 2 source or the phase it is deferred to (Phase 4 write path for resolve; Phase 5 host read-back for close and change request), so the model meets the roadmap's Phase 2 row and the write path follows in Phase 4; status lines in `README.md` and the roadmap are documentation and out of scope; the write path for interactive marking in Phase 4; approvals keep ADR-003 and ADR-013 identity; existing state records (for example "Approved on merge of pull request #N" rows) read as they stand, with no existing record changed (Q-8); amends ADR-007, ADR-009, ADR-011 and ADR-015 | Each option's cost and failure cases are recorded; every event has a source or a stated deferral with its reason; the chosen method shows commit `0cb1c88`'s case with no follow-up commit |
| P2-07 | Distribution (D-16) and roadmap | ADR-024: how Kanon reaches each ecosystem's package manager with one engine: PyPI and npm in 1.0 (Q-6), Java build tools and others after 1.0; options compared (for example per-ecosystem launchers over one engine, prebuilt platform binaries published through npm, or a runtime requirement); what is shared and what is per ecosystem; npm package name availability; amends ADR-005 and ADR-006. Roadmap update: a backlog section with the old-code migration as technical debt (Q-8); 1.0 Adoption row (PyPI and npm); Phase 2 row (adds D-16, drops `guard-bypass-fixes`); Phase 8 row (publishing to PyPI and npm); Phase 7 row if setup covers Node.js projects; After 1.0 (Java and other package managers) | Each option names its runtime requirement for users, build and CI cost and what it duplicates; the chosen option keeps one engine and one record format; the roadmap rows listed match ADR-024, Q-4, Q-6 and Q-8 |

**Group B (one work file and pull request per item, created after this file merges):**

| ID | Item | Delivers | Acceptance (a wrong result fails) |
|---|---|---|---|
| P2-08 | Tooling baseline | The ADR-021 tools configured and run on the current code before any refactor; coverage measured; CI gates added with the coverage gate at the measured baseline, rising to 85 percent by P2-14; mypy on the modules that exist, strict from P2-09 for the shared core; existing violations fixed or recorded | A deliberate lint, format, type and coverage violation each fail CI in a test pull request; baseline numbers recorded in the P2-08 work file |
| P2-09 | Shared core | One work-file document model (frontmatter, sections, tables, Decision rows), one Git adapter and one settings loader, replacing every duplicate in section 1.1 row 1 | A test that searches the source fails if any module other than the Git adapter runs `git`, or any module other than the document model parses sections or tables; all existing tests pass |
| P2-10 | Interfaces and defaults | The ADR-018 interfaces with built-in defaults in the plugin format: the Phase 1 plan and item flow as the default lifecycle and branch strategy, the current review loop, GitHub as host, no tracker, Claude Code as harness, the Python standards profile; `cli.py` split by command | Each default loads through the plugin mechanism a later entry would use; a test replaces one default with a stub plugin without engine changes; a test shows an enforcement module cannot be replaced |
| P2-11 | Work keys | ADR-022 implemented: key allocation, branch names, part addressing; no migration of existing records (Q-8) | A record created after P2-11 lands uses a work key and its branch name carries it; every existing record under `kanon/` is byte-identical to before P2-11; `kanon verify` passes on `main` and on each open branch |
| P2-12 | Record state | ADR-023 implemented in `verify`, the Desk and `kanon status`, after P2-11 (state derived from Git depends on branch names carrying keys); existing state records read as they stand | A test per event in ADR-023 with a Phase 2 source; a work file whose pull request has merged shows as complete with no further commit |
| P2-13 | Footprint and enforcement | ADR-020: engine material moved out of what `kanon init` writes, `kanon sync` and this repository updated; ADR-019: the changes it requires to the guard, `verify` and CI; any host setting it requires recorded as an owner action | `kanon init` on an empty repository writes exactly the ADR-020 list; the ADR-019 tests pass |
| P2-14 | Phase exit | The roadmap's Phase 2 exit checks run and recorded in the P2-14 work file, which merges after P2-13 | Phase 1 tests pass, except those rewritten for intended changes, which are listed with reasons; footprint and coverage targets met; the P2-14 work file shows as complete on its own merge with no further commit, observed after the merge with `kanon status` and recorded in the Phase 3 plan's starting point |

**Order:** P2-01; then P2-02 to P2-07; owner merges this file's pull request; then P2-08, P2-09, P2-10, P2-11, P2-12, P2-13 and P2-14 in that order.

### 1.4 Delivery, Reviews and Branches

| Part | Work file | Review | Owner approves |
|---|---|---|---|
| Group A | This file | Kritos, at most two rounds over P2-01 to P2-07 | Merge of this file's pull request: ADR-018 to ADR-024, the structure option (Q-1) and the roadmap update |
| P2-08 to P2-14 | One file each, `kanon/work/<date>-phase-2-<item>.md`, created by `kanon new` after this file merges, each planned, reviewed and approved under the project rules | Kritos, at most two plan rounds and two result rounds per file | Merge of each item's pull request |

- **This file** records group A's reviews (section 4), decision (section 5) and cost (section 6), and is complete when its pull request merges. Each group B file records its own; P2-14 records the phase exit.
- **Branches:** until P2-11 lands, Phase 2 work uses the Phase 1 scheme (`kanon/<work>/plan`, `kanon/<work>/<item>`) and current codes.

### 1.5 Phase Acceptance

The roadmap's Phase 2 exit, checked in P2-14: Phase 1 tests pass except those rewritten for the intended changes; footprint and coverage targets in ADR-020 and ADR-021 met; a merged work file shows as complete with no further commit. This file is accepted when group A's acceptance checks in section 1.3 pass and the owner merges its pull request.

### 1.6 Risks

| Risk | Handling |
|---|---|
| The refactor changes behaviour without notice | P2-08 measures coverage before P2-09 starts; intended changes are listed per item; the Phase 1 tests run on every item |
| Phase 3 work leaks into Phase 2 | The default lifecycle and branch strategy reproduce Phase 1; stages and stage branches wait for Phase 3 |
| Review cost repeats Phase 1's overruns | Round limits of two; cost recorded per work file; overruns go to the owner |
| A record state event depends on the host | P2-06 names a Phase 2 source or a deferral for each event; host read-back is Phase 5 |
| Changing codes breaks approved records | No existing record is migrated (Q-8); P2-11 checks every existing record is byte-identical; a later migration is a backlog item with its own plan |
| Old and new codes appear side by side after P2-11 | Expected under Q-8; the backlog item covers a later migration; open branches keep their names until they merge, since renaming by push and delete closes their pull requests |
| Plugins run third-party code and could weaken enforcement | P2-01's trust boundary: only built-ins and local paths named in `kanon.toml` load, and enforcement modules are not replaceable; P2-10 tests this |
| An npm package in 1.0 adds a second distribution channel and its build cost; npm users may lack Python | P2-07 compares options by user runtime requirement and CI cost before anything is built; the roadmap's Phase 8 row gains npm publishing in P2-07 |
| Windows and Linux differ | CI keeps its Ubuntu and Windows matrix (`.github/workflows/check.yml`) |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-16 | Q-1 Engine structure. (a) P2-01 proposes two or three package structures with trade-offs and the owner chooses at the group A review; (b) the owner gives a target structure now. Recommended and default: (a) | 2026-12-16: (a) |
| 2026-12-16 | Q-2 Work files and pull requests. (a) this file holds the plan and group A (one pull request for the ADRs); each group B item gets its own work file and pull request; (b) one work file and one pull request for all of Phase 2, as in Phase 1. Recommended and default: (a), since smaller reviews match the owner's direction (`kanon/sources.md` section 21, paragraph 11) | 2026-12-16: (a) |
| 2026-12-16 | Q-3 Starting standards for D-5. (a) Ruff for lint and format, mypy strict on the shared core and new modules, line and branch coverage of at least 85 percent, all gated in CI; (b) no starting point; P2-04 proposes from scratch. Recommended and default: (a), refined in P2-04 | 2026-12-16: (a) for Kanon itself, configurable and swappable for projects, with other ecosystems in view; verbatim in `kanon/sources.md` section 23 |
| 2026-12-16 | Q-4 The `guard-bypass-fixes` branch. (a) Kritos reviews it as input to D-3, and fixes that suit the chosen layers are carried into the build; (b) the branch is dropped and the guard redesigned under D-3. Recommended and default: (a) | 2026-12-16: (b), "Drop it"; deletion is owner action A-1 |
| 2026-12-16 | Q-5 "forge" in the Q-3 answer. (a) a typo for Kanon; (b) a planned rename; (c) something separate. No default | 2026-12-16: (a), "Kanon (typo)" |
| 2026-12-16 | Q-6 Other package managers. (a) language-neutral design now, npm and Java after 1.0; (b) npm in 1.0 too; (c) all in 1.0. Recommended and default: (a) | 2026-12-16: (b), "npm in 1.0 too"; D-16 added as P2-07 with the roadmap update |
| 2026-12-16 | Q-7 Approved records under work keys (review G-2; widened by Q-8). Approvals hash the record text, so renaming codes inside approved work files fails `verify`. (a) migrate only open records; completed records keep their codes, and an old-to-new map lets tools and readers resolve them; (b) migrate everything and the owner re-approves each changed record; (c) change what the approval hash covers so identifiers are normalised first (amends ADR-013, decided in P2-02). Recommended and default: (a), since it changes no completed approved text and needs no re-approval | 2026-12-16: (a), "Migrate open only" |
| 2026-12-16 | Q-8 Open records that already hold an approval (review G-15). An open work file can carry a plan or item approval hash before it merges, so migrating it fails `verify`. (a) any record with a recorded approval keeps its codes until it completes, and work keys apply to records created or approved after P2-11; (b) only text outside the approved material is migrated; (c) the owner re-approves each migrated open record. Recommended and default: (a), since no approved text changes and the map resolves the old codes | 2026-12-16: none of the options; every existing record keeps its codes, keys apply from P2-11, and the migration is backlog technical debt: verbatim in `kanon/sources.md` section 24. This supersedes Q-7's "migrate open only" and its old-to-new map |
| 2026-12-16 | Q-9 Package structure (P2-01, under Q-1). (a) layered: `core`, `model`, `interfaces`, `enforce`, `builtin`, `services` and `cli`, with imports pointing one way; (b) feature slices over a shared core; (c) a `kanon-core` distribution plus separately published plugin packages. Trade-offs: (a) one package and explicit interfaces, with more packages to move between and an import-direction test to keep; (b) code sits beside its command, but interfaces stay implicit and slices can each grow their own helpers, the duplication Phase 2 removes; (c) closest to the Pantheon and other ecosystems, but several packages to version and publish from Phase 2. Recommended and default: (a), since its boundaries allow a later split into (c). Trade-offs transcribed from the question dialog after the answer, 2026-12-16 | 2026-12-16: (a), "Layered" |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Delete the `guard-bypass-fixes` branch on GitHub | Bwalker01 | | no |

### A-1: Delete the Guard Bypass Fixes Branch

1. In a terminal on your computer, in a clone of `Bwalker01/Kanon`, run `git push origin --delete guard-bypass-fixes`. Alternatively, delete it from the repository's Branches page on GitHub.
2. Confirm: `git ls-remote --heads origin` does not list `guard-bypass-fixes`, then reply `done phase-2-core-model-and-refactor A-1`.

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (b540a27) | Kritos (`kritos-reviewer` agent) | correct | G-1 to G-4 | G-1: group B items moved to their own work files (section 1.4); P2-14's exit shown on its own work file. G-2: approved records under migration put to the owner as Q-7; Git history and commit messages out of scope. G-3: the roadmap update given to P2-07 with its rows and acceptance. G-4: each record event given a Phase 2 source or a deferral in P2-06. Non-blocking G-5 (P2-11 before P2-12; state records migrated), G-6 and G-7 (open-branch and plugin risks), G-8 (standards profile interface), G-9 (source search test; evidence widened), G-10 (baseline gate), G-11 (test count and `init.py` files corrected), G-12 (guard findings named by file), G-13 (ADR amendments per item) and G-14 (npm name check; host settings as owner actions) applied |
| P2 | P1 fixes and Q-7 (14ba5a5) | Kritos (`kritos-reviewer` agent) | escalate | G-15, G-16 | G-1, G-3 and G-4 closed; G-2 partly. G-15 (open records with an approval hash) put to the owner as Q-8. G-16: P2-11 acceptance now fails a script that migrates nothing. Non-blocking G-17 (code types from a scan), G-18 (model meets the roadmap row; write path in Phase 4), G-19 (P2-14 after P2-13; post-merge check recorded in the Phase 3 plan; status lines out of scope), G-20 (evidence), G-21 (open guard limits) and G-22 (open branches keep their names) applied. These fixes were not independently reviewed: round limit reached, owner decides. Owner reviewed 2026-12-16 |
| R1 | Group A result (8dc8181) | Kritos (`kritos-reviewer` agent) | correct | H-1 to H-6 | H-1: ADR-019 states its scope and places every enforcement finding by the file holding its fix, K-401 under host, uncited findings listed for P2-13. H-2: the host guarantee labelled untested, with P2-13's live ruleset check. H-3: ADR-023 states the completion rule (Result row, or every item approved) and restates the trial: 8 of 10 complete; #4 and #15 not, and see round R2 (H-18). H-4: the merge-review check, guard hook and deny rules are enforcement whatever plugin is chosen. H-5: each structure's trade-offs recorded in Q-9, as shown to the owner in the question's options. H-6: ADR-023 states approval identity and how a local-only merge is treated. Non-blocking H-7 to H-17 applied |
| R2 | R1 fixes (5cdc99f) | Kritos (`kritos-reviewer` agent) | correct | H-18, H-19 | H-1 to H-17 closed (H-1 and H-3 partly). H-18: ADR-023 states that #4 and #15 were closed by later commits the rule would still need, and adds the partly merged items case with its P2-12 remedy. H-19: K-33 and the `verify` known limits K-51, K-53 and K-54 placed. Non-blocking H-20 (uncited findings listed), H-21 (host row partly tested), H-22 (`schema.py` and templates placed), H-23 (harnesses without hooks) and H-24 (Q-9 trade-offs marked as transcribed after the answer) applied. Not independently reviewed: round limit reached, owner decides |

- After round P2, the owner answered Q-8 (2026-12-16): P2-05, P2-06, P2-07, P2-11, P2-12 and section 1.6 were revised to keep every existing record's codes and record the migration as backlog technical debt. Not independently reviewed; the owner decides at plan approval.

## 5. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-12-16 | Owner in chat: "Approve plan". Transcribed by the assistant for Bwalker01; commit `bea371e`; material: plan; sha256:82bc07de75f5d60efb6c102077693aa7bad6077a908a33a062d5dbfc2d118cd6 |
| Result | Approved on merge of pull request #24 | 2026-12-16 | https://github.com/Bwalker01/Kanon/pull/24; a code owner's review is required to merge |

## 6. Cost

Recorded when work starts.

| Step | Output (main) | Output (subagents) | Cache writes | Cache reads | Estimated cost |
|---|---|---|---|---|---|
| Phase 2 plan and group A (P1, P2, R1, R2) | 93,400 | 82,737 | 539,590 | 22,889,182 | incomplete: $6.97 so far |
