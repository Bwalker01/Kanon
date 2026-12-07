---
type: work
status: awaiting-approval
updated: 2026-12-07
---

# Inter-Phase Roadmap

> **Summary:** Between Phase 1 and Phase 2: re-evaluate the roadmap against the owner's direction of 2026-12-07
> (`kanon/sources.md`, sections 21 and 22) and existing decisions, toward a releasable Kanon. Draft in section 1.5.
> **Decision needed:** Review and merge pull request #23 on GitHub; the merge is the approval.

## 1. Plan

| Field | Value |
|---|---|
| Output | A replacement `kanon/docs/roadmap.md`; a decision record for Kanon's purpose (D-1); consequence notes on the ADRs listed in section 1.2; the list of decisions each later phase takes (section 1.4); a disposition for paused and parked work (section 1.6) |
| Inputs | Owner direction, `kanon/sources.md` sections 21 and 22 (points R-1 to R-16 below); owner answers in section 2; ADR-001 to ADR-016; `kanon/docs/roadmap.md`; Phase 1 work file and its review record; the engine in `src/kanon/` |
| Acceptance | Every point R-1 to R-16 maps to a phase or to an explicit deferral (section 1.1); every ADR has a stated effect (section 1.2); every question answered (section 2); Kritos passes the plan and the result; `kanon verify` passes; the owner merges the pull request |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

The short codes used in this file (R-, C-, D-, Q-, A-) follow the current convention; D-12 replaces them from Phase 2.

### 1.1 Direction and Traceability

| ID | Owner point (sections 21 and 22, paragraph) | Where it lands |
|---|---|---|
| R-1 | Deterministic engine; rules enforced in code and instruction (1) | Phase 2 (D-3) |
| R-2 | Any scale: one person, small mixed teams, large organisations (2) | Model in Phase 2; single project to 1.0; organisations after 1.0 |
| R-3 | Any model, harness, IDE; new and existing repositories; repositories with agents (3) | Phase 7 (D-11) |
| R-4 | Quick setup, immediate benefit, fast onboarding, team kept up to date (4) | Phase 4 (onboarding view), Phase 7 (setup) |
| R-5 | Minimal footprint; engine documentation kept apart, clear and navigable; no needless files (5) | Phase 2 (D-4) |
| R-6 | Integrations imported like agents and tools, contributed the same way (6) | Format in Phase 2; built-ins in Phase 5; Pantheon in Phase 6 |
| R-7 | Core structure follows SDLC lifecycles, which may come from the Pantheon and are identified as agents are (7) | Phase 3 (D-6); Pantheon entries in Phase 6; identified at setup in Phase 7 |
| R-8 | A co-worker: guides, does grunt work, teaches; never decides or takes over (8) | Inter-phase (D-1); conduct in Phase 3 (D-14) |
| R-9 | Lifecycle, version control and status built as replaceable defaults (9) | Phase 2 interfaces; Phase 3 and 4 defaults |
| R-10 | Default lifecycle: planning, analysis, design, implementation, testing, deployment and maintenance; feature-level design testing; nested lifecycles (10) | Phase 3 (D-6, one level); preset lifecycles in Phase 6; nesting after 1.0 |
| R-11 | Branches mirror the lifecycle; stage branches off a core work branch; review per branch; scales to parallel work and other reviewers (11) | Phase 3 (D-7, D-8); identifiers in Phase 2 (D-12) |
| R-12 | Status across branches and people; action handoff; roadmaps for further development; interactive lifecycle view (12) | Phase 4 (D-9); status across several projects after 1.0 |
| R-13 | Git hosts and trackers (GitHub, GitLab, Jira, Projects); tickets from stages and required actions; a central App; CLI fallbacks (13) | Phase 5 (D-10) for GitHub, GitHub Projects and the CLI fallback; GitLab, Jira and the central App after 1.0 (Q-1, Q-5) |
| R-14 | Full refactor to code standards; tool scan and advice at setup (14) | Phase 2 (D-5); setup scan in Phase 7 |
| R-15 | Modular, specialist parts; agents candid, inquisitive, token-conscious; users guided, never carried (15) | Phase 2 structure; Phase 3 role prompts and conduct (D-14) |
| R-16 | An easy, interactive way to mark work done, resolved, merged or approved, with no further merge to record it; investigated before 1.0 (section 22) | Phase 2 (D-15, investigation and record model); Phase 4 (interactive marking); Phase 5 (host read-back) |

### 1.2 Effect on Existing Decisions

| ADR | Proposed effect |
|---|---|
| 001 Scope and Purpose | Amended by D-1: Kanon is a co-worker. The pipeline "intake, refine requirement, plan, create tickets, assign specialists, build, review, document, release" becomes the lifecycle (D-6); "create tickets" becomes work keys (D-12, Pinax dropped by Q-8). "An outside project follows in Phase 5" changes to the trials at the Phase 3 and Phase 7 exits |
| 002 Koine Loop | Loop and the single-source discipline kept. Round limit amended by D-7: two per stage branch, three on the core work branch |
| 003 Human Approval | Principle kept. Approvers per work type and team added by D-8; D-15 keeps approver identity and the rule that the assistant never approves |
| 004 Pantheon | Amended by D-13 in Phase 6: entry types widened to integrations, stages, lifecycles and branch strategies; one plugin format fixed in Phase 2 (D-2). "Required by Phase 4" changes to Phase 6 |
| 005 Assistants and Technology | Amended by D-11: harness and model neutral; Claude Code is the first adapter. "Other assistants ... Phase 5" changes to Phase 7. "Import Pinax and AutoBuild directly": Pinax dropped (Q-8); AutoBuild after 1.0 (Q-4) |
| 006 Names | Kept |
| 007 GitHub Mode and Cost | Amended: pull request per stage branch, then one to `main` (D-7); "three review rounds" and "per-ticket token budgets" become D-7's rounds and per-stage budgets; the Actions bullet, already amended by ADR-015, changes again with `verify` as a required check (D-3) and Kanon's CI gates (D-5); the Project board moves from Phase 2 to Phase 5; the "Source of truth" bullet widens, since tracker keys, imported ticket context and merges as completion are read back (D-10, D-12, D-15); hosts beyond GitHub after 1.0 (D-10) |
| 008 Conduct and Writing | Kept; extended by D-14 with R-8 and R-15 points not yet stated (no inference from incomplete evidence; explanation at the person's level) |
| 009 File Structure | Amended by D-4 (footprint), D-6 (artefacts filed by stage), D-12 (identifiers) and D-15 (record state) |
| 010 Agent Files and Profiles | Amended by D-11: generated files per harness; its Phase 5 reference for `AGENTS.md` changes to Phase 7 |
| 011 Desk and Atlas | Amended by D-9 (status across branches and people) and D-15 (completion without a further merge) |
| 012 | Never written as a record; proposed only in the parked review and action records work file. Its content is an input to D-9 and D-10 |
| 013 Recorded Approvals | Still proposed. Settled with D-3 and D-15 in Phase 2: it records the guard's known limits and the approval check C-13 cites |
| 014 GitHub App, 016 GitHub Mode in Any Session | Still proposed. Settled with D-10 in Phase 5; ADR-014's standalone Kanon-managed App moves to after 1.0 (Q-5) |
| 015 Pull Request Lifecycle | Accepted; depends on ADR-014. Amended per stage by D-7 and D-10; the "Approved on merge of pull request #N" Decision row that `kanon github pr` writes (`src/kanon/github.py`) reconsidered by D-15 |

In step 4 of section 1.7, ADR-001, ADR-004, ADR-005, ADR-007 and ADR-010 each receive a consequence note pointing to the new roadmap and naming the decision that will amend them, so no accepted record contradicts the roadmap of record.

### 1.3 Concerns and Simpler Options

| ID | Concern | Evidence | Outcome |
|---|---|---|---|
| C-1 | The direction describes an organisation-scale platform; without a cut line nothing is releasable | R-2, R-10 and R-13 each span single users to organisations | 1.0 scope fixed (Q-1); the model is designed so organisation features extend it |
| C-2 | The command guard cannot be fully deterministic: it reads command text, and other harnesses have no hooks | Phase 1 review rounds C2 to C6 found command-guard bypasses: K-360 (`);` hid separators), K-407 (`gh` writes), K-420 and K-421 (fixes reopened bypasses), K-441 onward (open); ADR-013 known limits | D-3: hard guarantees from identity separation, host branch protection and `verify` as a required check; the guard is an early warning |
| C-3 | A pull request and a review per stage branch multiplies review cost and owner load | Phase 1 review table: rounds A3, C3, C4, C5 and C6 exceeded the group round limit; group C cost is unknown | D-7 sets grouping rules and a token budget per stage; cost per work file is measured at the Phase 3 exit |
| C-4 | Refactoring before the new model exists would mean refactoring twice | Lifecycle, branch and integration interfaces (R-9) reshape `verify.py`, `github.py` and `desk.py` (600 to 730 lines each) and `branch.py` (289 lines) | Model first, then one refactor (Q-3) |
| C-5 | Autonomous building conflicts with the co-worker purpose (R-8) | ADR-001 Decision; previous roadmap Phase 3 | Kept for after 1.0 (Q-4); D-1 states that any unattended building stays inside an approved plan and its reviews. Recorded once |
| C-6 | A central App is a hosted service holding a private key and issuing tokens: a security and running-cost commitment | Cloud sessions cannot sign in as the App (`kanon/work/2026-11-25-cloud-session-parity.md`, step 6) | After 1.0 (Q-5) |
| C-7 | Optional branch segments are ambiguous (`implementation/v2/x`: part or version?) | Owner example `implementation/usage-call/v2/metrics-page` | Version segment reserved as `v<n>`; stage-first order kept. Assessment: Git cannot hold a branch `x` beside `x/y`, and stage-first names never place one branch name inside another's path (Q-2, Q-10) |
| C-8 | Approval by merge on stage pull requests needs protection on core work branches, which differs per host | ADR-015 | D-7 and D-10 define the protection each host needs; CLI fallback records approvals with `kanon approve`. Assessment: GitHub rulesets can target branch name patterns; other hosts' rules are checked when they are added |
| C-9 | Engine material sits in every project | `kanon init` writes `conduct-and-writing.md` and the role files (`src/kanon/init.py`) | D-4: role prompts and standards ship in the package; a project keeps configuration, decisions, work and stage artefacts |
| C-10 | Pinax tickets would be a second record beside work files | ADR-002 single source of truth; R-14 | Dropped from the core (Q-8) |
| C-11 | Direction is only proven by outside use | ADR-001: proven in this repository first; Phase 1 took three weeks | Two outside trials, at the Phase 3 and Phase 7 exits (Q-7) |
| C-12 | A Pantheon before 1.0 has few entries and no outside contributors yet | No contributors outside this repository | Seeded with Kanon's own defaults, so every built-in passes the same submission checks (Q-6) |
| C-13 | Completion is recorded after the fact: the work file says "Approved on merge of pull request #N", and a later commit on `main` sets it complete, which needs another merge | Commits `294f449`, `0d07cee` and `ca4b39b` ("complete on the merge of pull request ...", the last for five work files at once); `verify` keeps checking a plan approval after a recorded change request, so a revised plan cannot be committed until it is approved again (`src/kanon/approve.py` `check()`, used by `verify.check_approvals`; found 2026-12-07 on this file) | D-15 in Phase 2, before the refactor, since where state lives shapes the core model, `verify` and the Desk; Phase 4 builds the interactive control on it |

### 1.4 Decisions to Take

| ID | Decision | Phase |
|---|---|---|
| D-1 | Purpose: Kanon is a co-worker that guides people, does routine work and never decides for them; unattended building, if added after 1.0, stays inside an approved plan | Inter-phase |
| D-2 | Core model: lifecycle, stage, work, artefact, person; module interfaces for lifecycle, branch strategy, review policy, host, tracker and harness; one plugin format for built-ins, local installs and the Pantheon | 2 |
| D-3 | Enforcement layers: what the guard, `verify`, identity and host protection each guarantee; settles ADR-013 | 2 |
| D-4 | Project footprint: what a project holds and where engine documentation lives | 2 |
| D-5 | Engineering standards for Kanon and for projects built with it: lint, format, types, coverage, duplication | 2 |
| D-12 | Identifiers: one key per piece of work (`<PREFIX>-<n>`, prefix chosen at setup; a connected tracker's key when present), used in branch names; parts of a work file addressed under it (`KAN-12/2`); replaces the current short codes; existing records migrated | 2 |
| D-15 | Record state and completion: investigate where work state lives (written in the work file, derived from Git and host events such as merges and approvals, or held beside the branch) and choose a method in which completing, resolving, merging or approving needs no further commit or merge; name the write path for marking from the Desk or view (a static page cannot write: options include a local command, a chat reply or a host action); approvals keep ADR-003 and ADR-013 approver identity, and the assistant never approves; build the chosen model in the Phase 2 refactor; amends ADR-007, ADR-009, ADR-011, ADR-013 and ADR-015 as needed | 2 |
| D-6 | Default lifecycle: six stages (planning, analysis, design, implementation, testing, deployment and maintenance) with inputs, roles, artefacts and exit checks; testing feeding back into implementation; testing inside implementation for test-driven work; feature-level design testing (system, integration and manual steps); stages reorderable; nesting in the model | 3 |
| D-7 | Branch and review strategy: naming, grouping, rounds, per-stage token budgets, pull request per stage branch, merge to `main` | 3 |
| D-8 | People and approvals: roles, approvers per work type, assignment and handoff of parallel work; specialist roles per stage | 3 |
| D-14 | Conduct extension (amends ADR-008 and the conduct standard): no inference from incomplete evidence; explanation at the person's level; guidance without taking over | 3 |
| D-9 | Status and the lifecycle view: sources, cross-branch reading, actions per person, planned work ahead; interactive marking of work and actions as done, resolved or approved on the D-15 model | 4 |
| D-10 | Integrations: host and tracker interfaces; GitHub and GitHub Projects (Q-11); CLI fallback; merges and approvals read back as completion (D-15); settles ADR-014 and ADR-016; amends ADR-015 per stage (with D-7) | 5 |
| D-13 | Pantheon: repository, entry types, submission checks, review, adoption at pinned versions (amends ADR-004) | 6 |
| D-11 | Harness and model neutrality: adapters, generated files, model choice per role | 7 |

### 1.5 Draft Roadmap

**Release 1.0 (Q-1, Q-6):** one project per repository; Git with GitHub, GitHub Projects and a CLI fallback; Claude Code and a generic `AGENTS.md` adapter; the default lifecycle; status and lifecycle view; the Pantheon; setup for new and existing repositories; published as `kanon-engine` on PyPI. GitHub Projects is in 1.0 (Q-11).

**Branches (Q-2, Q-10):** plain names carrying the work key, for example core `KAN-12-metrics-page` and stage `implementation/info-card/KAN-12-metrics-page`, `implementation/usage-call/v2/KAN-12-metrics-page`. Details in D-7 and D-12.

| Phase | Name | Delivers | Exit |
|---|---|---|---|
| 0 | Foundation | Decisions, conduct standard, layout | Complete (`kanon/work/2026-11-13-phase-0-foundation.md`) |
| 1 | Core Engine | `kanon` command, review loop, approvals, verification, agent files, the Desk, branches and pull requests | Complete, approved 2026-12-07 (`kanon/work/2026-11-16-phase-1-plan.md`) |
| Inter | Direction | This roadmap; D-1; ADR consequence notes | Owner merges this work |
| 2 | Core Model and Refactor | D-2 to D-5, D-12 and D-15; interfaces with built-in defaults in the plugin format; a record state model (D-15) in which completing, resolving, merging or approving needs no further commit or merge, built into the refactor; the engine refactored into the new structure; lint, format, type and coverage gates in Kanon's CI; guard reassessed (includes `guard-bypass-fixes`). Intended behaviour changes: work keys replace item IDs and branch names, existing records migrated; engine material moves out of what `kanon init` writes (D-4) | Phase 1 tests pass, except those for the intended changes, which are rewritten to the new behaviour and listed in the work file; footprint and coverage targets in D-4 and D-5 met; a merged work file shows as complete with no further commit (D-15) |
| 3 | Lifecycle and Work Flow | D-6 to D-8 and D-14; the six default stages with their roles, artefacts and exit checks; core and stage branches; review rounds per D-7; pull request per stage branch, then to `main`; approvers per work type; parallel items and handoffs | One Kanon feature built end to end through the new flow, with cost recorded; first outside trial as a 0.x pre-release (Q-7) |
| 4 | Status and Visibility | D-9; status read across branches without checkout; actions assigned to named people on their own Desk; an interactive lifecycle view as generated static HTML linking to work and artefacts, showing completed and planned work; an onboarding summary for new members; interactive marking of work and actions as done, resolved or approved (D-15) | A second person sees an action assigned to them on another branch; the view shows dependencies, blockers and planned work; work marked complete from the view or by its merge shows as complete with no further commit |
| 5 | Integrations | D-10; host interface with GitHub (App and `gh` fallback); tracker interface with GitHub Projects (import ticket context, create tickets from stages and required actions); cloud session parity; review and action records from GitHub; merges and approvals read back as completion (D-15) | The host and tracker pass interface tests written for any implementation; the CLI fallback completes a full work flow without the App |
| 6 | Pantheon | D-13; the `pantheon` repository; entry types for agents, tools, integrations, stages, lifecycles and branch strategies; preset lifecycles; submission checks, independent review and maintainer approval; adoption at pinned versions in `kanon.lock`; Kanon's own defaults published as the first entries | A built-in replaced by a Pantheon entry with no engine change |
| 7 | Setup and Adoption | D-11; `kanon init` analysis of new and existing repositories; lifecycle, branch strategy and agents proposed from the Pantheon; coexistence with existing agent files; scan for lint, format, test and coverage tools with reasoned suggestions; adapters for Claude Code and `AGENTS.md` harnesses | Second outside trial (Q-7) on an existing repository with its own agent files: setup changes none of them and a work item completes |
| 8 | Release 1.0 | Stable command set; configuration migration from format 2; supported platforms and Python versions; version numbering and changelog; publishing pipeline to PyPI; user documentation outside the project footprint; security review | The trial projects complete a work item on 1.0 |
| After 1.0 | Growth | GitLab and Jira (Q-1); nested and organisation lifecycles with context across levels; status across several projects; multi-project and monorepo version control; the central Kanon App (Q-5); AutoBuild within approved plans (Q-4); further hosts, trackers and harnesses | Planned after release |

### 1.6 Disposition of Current Work

| Item | State | Outcome |
|---|---|---|
| Cloud agent parity (`kanon/cloud-agent-parity/plan`, `/CA-1`) | Plan approved, paused; its work file exists only on those branches | Superseded; its work file copied to `kanon/archive/` in step 4; input to Phase 5; the owner then deletes its branches (A-1, Q-9) |
| Review and action records | Parked; fixes after round D2 unreviewed | Superseded and archived in step 4; input to Phases 4 and 5 (Q-9) |
| `guard-bypass-fixes` branch | Unreviewed | Input to the D-3 reassessment in Phase 2 |
| Phase 1 action A-8 | On the owner's Desk; on 2026-12-07 `origin` holds only `main`, `guard-bypass-fixes` and the two cloud agent parity branches | Marked done when the owner confirms; its "kept" list is superseded by A-1 below |
| This repository's own branches | `kanon/<work>/plan` and item branches (P1-09) | Kept until Phases 2 and 3 deliver work keys and the new scheme |

### 1.7 Sequence

1. This plan is committed on its own on `kanon/inter-phase-roadmap/plan`.
2. The owner answers the questions and comments on section 1.5; the plan is revised in place, questions and answers recorded in section 2.
3. When the owner confirms the direction, Kritos reviews the plan (at most two rounds) and the owner approves it.
4. The assistant replaces `kanon/docs/roadmap.md` (keeping Phases 0 and 1), writes D-1 as a decision record, adds the consequence notes in section 1.2, and archives the two superseded work files (Q-9).
5. Kritos reviews the result; `kanon verify` passes; status set to `awaiting-approval`; the Desk is rebuilt.
6. `kanon github pr inter-phase-roadmap` opens a draft as the App; `kanon github ready` when ready; the owner's merge is the approval.
7. After the merge, the owner carries out A-1.

Change request of 2026-12-07 (Q-12): after the owner re-approves the revised plan, `kanon/docs/roadmap.md` and the affected ADR notes are updated, The revised plan follows Q-12's default (a); choosing (b) moves D-15 to Phase 4 with D-9 and removes the Phase 2 exit check. Kritos reviews the result again (round E1; change-request plan rounds are C1 and C2), and pull request #23, returned to draft, carries the change before it is marked ready.

## 2. Questions

The questions were put to the owner in chat on 2026-12-07 with the options below.

| Date | Question | Answer |
|---|---|---|
| 2026-12-07 | Q-1 Release 1.0 scope. (a) one project per repository; Git with GitHub and a CLI fallback; Claude Code and a generic `AGENTS.md` adapter; default lifecycle; status view; setup; PyPI; (b) (a) plus GitLab and Jira; (c) (b) plus the Pantheon. Recommended and default: (a) | 2026-12-07: (a), core only. Amended by Q-6: the Pantheon is in 1.0 |
| 2026-12-07 | Q-2 Core work branch name. (a) `work/<id>`, prefix configurable; (b) bare `<id>` as proposed; (c) `kanon/<id>`. Recommended and default: (a) | 2026-12-07: "because kanon is designed to be a coworker tool, its branches need not be different from regular ones. but, as work will need to tracked anyway, the internal codes (i.e A-1, C-5, K-139, etc) need refactoring as they are confusing and overcomplicated. A similar code method could be implemented as part of this branch structure." Followed up in Q-10 |
| 2026-12-07 | Q-3 Refactor order. (a) design the model (D-2 to D-5), then refactor into it; (b) refactor the current engine first. Recommended and default: (a) | 2026-12-07: (a), design first |
| 2026-12-07 | Q-4 AutoBuild and engine mode. (a) retire autonomous building; headless mode for checks only; (b) keep for after 1.0. Recommended and default: (a) | 2026-12-07: (b), keep for after 1.0 |
| 2026-12-07 | Q-5 Central Kanon App. (a) after 1.0; per-project App and CLI fallback for 1.0; (b) before 1.0. Recommended and default: (a) | 2026-12-07: (a), after 1.0 |
| 2026-12-07 | Q-6 Pantheon timing. (a) after 1.0; plugin format and local installs before; (b) before 1.0. Recommended and default: (a) | 2026-12-07: (b), before 1.0 |
| 2026-12-07 | Q-7 Outside trial. (a) 0.x pre-release on an outside project at the Phase 3 exit; (b) only at release. Recommended and default: (a) | 2026-12-07: "after phase 3 and then identify another suitable phase to retry it to double check direction." Second trial placed at the Phase 7 exit |
| 2026-12-07 | Q-8 Pinax. (a) dropped from the core; work files are the tickets; trackers through D-10; (b) Pinax as the default tracker. Recommended and default: (a) | 2026-12-07: (a), dropped from the core |
| 2026-12-07 | Q-9 Paused and parked work. (a) cloud agent parity and review and action records superseded, archived and used as inputs; their branches deleted by the owner; (b) kept paused. Recommended and default: (a) | 2026-12-07: (a), superseded |
| 2026-12-07 | Q-10 Identifier scheme. (a) numbered work with parts named in words; (b) dotted codes (`12.2.7`); (c) prefixed keys (`KAN-12`, `KAN-12/2`). Recommended and default: (a) | 2026-12-07: (c), prefixed keys |
| 2026-12-07 | Q-11 GitHub Projects (raised by review F-19). (a) in 1.0, in Phase 5, since it uses the same host and App; (b) after 1.0 with GitLab and Jira. Recommended: (a). Default: (b), since Q-1(a) as answered did not name it | 2026-12-07: (a), in 1.0: "Approve, Projects in 1.0" |
| 2026-12-07 | Q-12 Completion records (owner request, `kanon/sources.md` section 22). Where is the better record method decided and built? (a) decided and built in Phase 2 (D-15), before the refactor, with interactive marking in Phase 4 and host read-back in Phase 5; (b) decided and built with the status work in Phase 4 (D-9). Recommended and default: (a), since the record model shapes `verify`, approvals and the Desk (C-13) and Q-3 puts design before the refactor; under (b), completion keeps needing a follow-up merge through Phase 3 and the first outside trial | 2026-12-07: (a), Phase 2: "Phase 2, approve plan" |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Tag the unreviewed CA-1 code, then delete the two cloud agent parity branches on GitHub | Bwalker01 | | no |

### A-1: Tag CA-1, Then Delete the Cloud Agent Parity Branches

Only after this work merges, since step 4 archives the cloud agent parity work file from those branches. `CA-1` holds code built but never reviewed (`d462a7d`: the workflow-mode worker command and 22 tests); the tag in step 1 keeps it for Phase 5, since deleting the branch alone would discard it.

1. In a terminal on your computer, in a clone of `Bwalker01/Kanon`, run `git fetch origin` then `git tag archive/cloud-agent-parity-CA-1 d462a7d` and `git push origin archive/cloud-agent-parity-CA-1`.
2. Run `git push origin --delete kanon/cloud-agent-parity/plan kanon/cloud-agent-parity/CA-1`. Alternatively, delete both from the repository's Branches page on GitHub.
3. Confirm: `git ls-remote origin` lists the tag and neither branch, and `kanon/archive/` on `main` holds `2026-11-30-cloud-agent-parity.md`.
4. Reply `done inter-phase-roadmap A-1`.

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (b726edd) | Kritos (`kritos-reviewer` agent) | correct | F-1 to F-3 | F-1: GitLab and Jira moved after 1.0 to match Q-1; GitHub Projects kept in 1.0 as a stated assessment. F-2: ADR-007 effect stated in full. F-3: phase references and Pinax effects stated for ADR-001, 004, 005, 007 and 010; step 4 adds consequence notes. Non-blocking F-4 (proposed ADRs settled in Phases 2 and 5; ADR-012 never written), F-5 (D-14), F-6 to F-9 (evidence and citations), F-10 (questions restored with defaults; Q-1(a) states the scope asked in chat), F-11 (intended Phase 2 changes named), F-12 (stages named; D-6 contents), F-13 (mappings), F-14 (A-1 after the archive), F-15 (A-8 state), F-16 (Phases 0 and 1 kept), F-17 (migration and release items; roster in D-8) and F-18 (assessments labelled) applied |
| P2 | P1 fixes (7a2ccb1) | Kritos (`kritos-reviewer` agent) | pass | None | F-1 to F-3 closed; F-4 to F-18 confirmed. Non-blocking F-19 (GitHub Projects inferred, now Q-11), F-20 (ADR-007 source of truth), F-21 (D2 state), F-22 (ADR-015 amended, not settled) and F-23 (standalone App after 1.0) applied; F-24 (confirmation and reply as separate steps) left as the repository convention used in Phase 1 A-8 |
| R1 | Result (8e51ed7) | Kritos (`kritos-reviewer` agent) | correct | F-25, F-27 | F-25: `CA-1` holds unreviewed code; the archive now copies the work file from `CA-1` (`d462a7d`) with its hand-off note, and A-1 tags that commit before the branches are deleted. Section 1.6 is left as approved so the plan approval holds; the change is recorded here and in A-1. F-27: Phase 5 ticket work and both exit conditions restored. Non-blocking F-26 (ADR-017 number in the archive), F-28 (roadmap details), F-29 and F-30 (ADR notes and sources), F-31 and F-32 (ADR-017 basis and consequence) and F-33 (roadmap status line) applied; the archive's four-line summary block is accepted as inherited text |
| R2 | R1 fixes (37cbf51) | Kritos (`kritos-reviewer` agent) | pass | None | F-25 and F-27 closed; the archive matches `CA-1` at `d462a7d` apart from frontmatter and the Archived line; A-1's commands checked. Non-blocking F-34 (A-1 heading) and F-35 (Phase 7 wording) applied; F-36: the pull request description names the `archive/cloud-agent-parity-CA-1` tag, so the merge approves it knowingly |
| C1 | Plan change for Q-12 (uncommitted on e89ce2b; `verify` blocks the commit until re-approval) | Kritos (`kritos-reviewer` agent) | correct | F-37, F-38 | F-37: C-13 cites `check()`. F-38: Q-12 rewritten with options, recommendation and default. Non-blocking F-39 (write path named in D-15), F-40 (ADR-003, 007 and 013 effects; D-10 read-back), F-41 (Phase 2 builds the model; exit added), F-42 (sections 21 and 22), F-44 (R3 loop in section 1.7) applied; F-43: C-13 moved after C-12, and the change-request row keeps the basis `kanon transcribe` wrote at the time |
| C2 | C1 fixes (uncommitted on e89ce2b) | Kritos (`kritos-reviewer` agent) | pass | None | F-37 and F-38 closed; F-39 to F-44 confirmed. Non-blocking F-45 (quotations match `github.py`), F-46 (Decision needed line) and F-47 (plan follows Q-12 default) applied |
| E1 | Result for Q-12 (9462363) | Kritos (`kritos-reviewer` agent) | pass | None | Roadmap Phases 2, 4 and 5 and the ADR-007 note match the re-approved plan; no accepted ADR contradicts the roadmap. Non-blocking F-50 ("no further commit or merge") and F-51 (approvals only by an approver) applied; F-48 (comma splice in section 1.7) left, since fixing it would need another plan approval; F-49 needs no change until D-15 chooses the write path |

## 5. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-12-07 | Owner in chat: "Approve, Projects in 1.0". Transcribed by the assistant for Bwalker01; commit `6ed9d49`; material: plan; sha256:8aec70fe3f868738b9a87860bd174682b9a1788c0d9ed278bc55f4dce010a1f6 |
| Result | Approved on merge of pull request #23 | 2026-12-07 | https://github.com/Bwalker01/Kanon/pull/23; a code owner's review is required to merge |
| Plan | Changes requested | 2026-12-07 | Owner in chat: "as part of refinement, the accurate status work will have to provide an easy and interactable way to mark work as done/resolved/merged/approved. work can't be completed and then require another random merge to mark it as such. fit into the roadmap before 1.0 at a suitable place where this can be investigated and a better method can be identified for records.". Transcribed by the assistant for Bwalker01; changes: Fit an investigation of completion records into the roadmap before 1.0 (Q-12); commit `e89ce2b` plus uncommitted changes |
| Plan | Approved | 2026-12-07 | Owner in chat: "Phase 2, approve plan". Transcribed by the assistant for Bwalker01; commit `e89ce2b` plus uncommitted changes; material: plan; sha256:40b56caf4b2901ab04f1572335cd5d388896e0203f8926091a0b62b359a8c4ea |
| Result | Approved on merge of pull request #23 | 2026-12-07 | https://github.com/Bwalker01/Kanon/pull/23; a code owner's review is required to merge |

## 6. Cost

| Step | Output (main) | Output (subagents) | Cache writes | Cache reads | Estimated cost |
|---|---|---|---|---|---|
| Inter-phase plan, reviews P1, P2, R1, R2 and result | 54,701 | 55,551 | 306,489 | 9,520,341 | not yet calculated (Claude Code has not updated its estimate) |
| Completion-records change, reviews C1, C2 and E1 | 26,217 | 30,295 | 204,551 | 10,614,968 | not yet calculated (Claude Code has not updated its estimate) |
