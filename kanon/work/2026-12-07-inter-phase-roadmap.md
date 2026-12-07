---
type: work
status: planning
updated: 2026-12-07
---

# Inter-Phase Roadmap

> **Summary:** Between Phase 1 and Phase 2: re-evaluate the roadmap against the owner's direction of 2026-12-07
> (`kanon/sources.md`, section 21) and existing decisions, toward a releasable Kanon. Draft in section 1.5.
> **Decision needed:** Answer Q-1 to Q-9 in section 2 and give feedback on the draft roadmap in section 1.5.

## 1. Plan

| Field | Value |
|---|---|
| Output | A replacement `kanon/docs/roadmap.md`; a decision record for Kanon's purpose (D-1); the list of decisions each later phase takes (section 1.4); a disposition for paused and parked work (section 1.6) |
| Inputs | Owner direction, `kanon/sources.md` section 21 (points R-1 to R-15 below); ADR-001 to ADR-016; `kanon/docs/roadmap.md`; Phase 1 work file and its review record; the engine in `src/kanon/` |
| Acceptance | Every point R-1 to R-15 maps to a phase or to an explicit deferral (section 1.1); every ADR has a stated effect (section 1.2); Q-1 to Q-9 answered; Kritos passes the plan and the result; `kanon verify` passes; the owner merges the pull request |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Direction and Traceability

| ID | Owner point (section 21, paragraph) | Where it lands |
|---|---|---|
| R-1 | Deterministic engine; rules enforced in code and instruction (1) | Phase 2 (D-3) |
| R-2 | Any scale: one person, small mixed teams, large organisations (2) | Model in Phase 2; single project to 1.0; organisations after 1.0 |
| R-3 | Any model, harness, IDE; new and existing repositories; repositories with agents (3) | Phase 6 (D-11) |
| R-4 | Quick setup, immediate benefit, fast onboarding, team kept up to date (4) | Phase 4 (onboarding view), Phase 6 (setup) |
| R-5 | Minimal footprint; engine documentation kept apart, clear and navigable; no needless files (5) | Phase 2 (D-4) |
| R-6 | Integrations imported like agents and tools, contributed the same way (6) | Format in Phase 2; built-ins in Phase 5; Pantheon after 1.0 |
| R-7 | Core structure follows SDLC lifecycles, which may come from the Pantheon (7) | Phase 3 (D-6) |
| R-8 | A co-worker: guides, does grunt work, teaches; never decides or takes over (8) | Inter-phase (D-1); conduct in Phase 3 roles |
| R-9 | Lifecycle, version control and status built as replaceable defaults (9) | Phase 2 interfaces; Phase 3 and 4 defaults |
| R-10 | Default lifecycle: planning, analysis, design, implementation, testing, deployment and maintenance; nested lifecycles (10) | Phase 3 (one level); nesting after 1.0 |
| R-11 | Branches mirror the lifecycle; stage branches off a core work branch; review per branch; scales to parallel work and other reviewers (11) | Phase 3 (D-7, D-8) |
| R-12 | Status across branches and people; action handoff; interactive lifecycle view (12) | Phase 4 (D-9) |
| R-13 | Git hosts and trackers (GitHub, GitLab, Jira, Projects); a central App; CLI fallbacks (13) | Phase 5 (D-10); central App after 1.0 |
| R-14 | Full refactor to code standards; tool scan and advice at setup (14) | Phase 2 (D-5); setup scan in Phase 6 |
| R-15 | Modular, specialist parts; agents candid, inquisitive, token-conscious; users guided, never carried (15) | Phase 2 structure; Phase 3 role prompts and conduct standard |

### 1.2 Effect on Existing Decisions

| ADR | Proposed effect |
|---|---|
| 001 Scope and Purpose | Amended by D-1: Kanon is a co-worker; the "build, release through specialists" pipeline becomes the lifecycle (D-6) |
| 002 Koine Loop | Loop kept. Round limit amended by D-7: two per stage branch, three on the core work branch |
| 003 Human Approval | Principle kept. Approvers per work type and team added by D-8 |
| 004 Pantheon | Amended: entry types widened to integrations, stages, lifecycles and branch strategies; one plugin format fixed in Phase 2 |
| 005 Assistants and Technology | Amended by D-11: harness and model neutral; Claude Code is the first adapter |
| 006 Names | Kept |
| 007 GitHub Mode and Cost | Amended by D-7 (pull request per stage branch, then one to `main`) and D-10 (hosts beyond GitHub); Actions and cost rules kept |
| 008 Conduct and Writing | Kept; extended with R-8 and R-15 points not yet stated (no inference from incomplete evidence; explanation at the person's level) |
| 009 File Structure | Amended by D-4 (footprint) and D-6 (artefacts filed by stage) |
| 010 Agent Files and Profiles | Amended by D-11: generated files per harness |
| 011 Desk and Atlas | Amended by D-9: status across branches and people |
| 012 (proposed, parked) | Folded into D-9 and D-10 |
| 013 Recorded Approvals | Kept |
| 014, 015, 016 GitHub App and Pull Requests | Kept for GitHub; generalised by D-10; per-stage draft and ready by D-7 |

### 1.3 Concerns and Simpler Options

| ID | Concern | Evidence | Recommendation |
|---|---|---|---|
| C-1 | The direction describes an organisation-scale platform; without a cut line nothing is releasable | R-2, R-10 and R-13 each span single users to organisations | Fix a 1.0 scope (Q-1) and design the model so organisation features extend it without a rewrite |
| C-2 | The command guard cannot be fully deterministic: it reads command text, and other harnesses have no hooks | Phase 1 rounds C2 to C4 found repeated guard bypasses (K-360, K-361, K-380, K-407) | D-3: hard guarantees from identity separation, host branch protection and `verify` as a required check; the guard is an early warning |
| C-3 | A pull request and a review per stage branch multiplies review cost and owner load | Phase 1 exceeded its group round limit three times; group C cost is unknown | D-7 sets grouping rules and a token budget per stage; cost per work file is measured at the Phase 3 exit |
| C-4 | Refactoring before the new model exists would mean refactoring twice | Lifecycle, branch and integration interfaces (R-9) reshape `verify.py`, `branch.py`, `github.py` and `desk.py` (600 to 730 lines each) | Design the model first (D-2), then refactor into it (Q-3) |
| C-5 | A co-worker conflicts with ADR-001's build pipeline and the planned Phase 3 AutoBuild engine mode | ADR-001 Decision; roadmap Phase 3 | Retire autonomous building; keep a headless mode for checks only (Q-4) |
| C-6 | A central App is a hosted service holding a private key and issuing tokens: a security and running-cost commitment | Cloud sessions cannot sign in as the App (`kanon/work/2026-11-25-cloud-session-parity.md`, step 6) | Per-project App plus CLI fallback for 1.0; the central App after 1.0 (Q-5) |
| C-7 | The proposed branch scheme has two gaps: a bare core branch name can clash with a project's own branches, and optional segments are ambiguous (`implementation/v2/x`: part or version?) | Owner example `metrics-page`, `implementation/usage-call/v2/metrics-page` | Core branch `work/<id>`; version segment reserved as `v<n>`; stage-first order kept, since it avoids Git's file and folder ref clash (Q-2) |
| C-8 | Approval by merge on stage pull requests needs protection on core work branches, which differs per host | ADR-015; GitHub rulesets match branch patterns, other hosts differ | D-7 and D-10 define the protection each host needs; CLI fallback records approvals with `kanon approve` |
| C-9 | Engine material sits in every project | `kanon/docs/roles/` (5 files), the conduct standard and templates are copied into the project | D-4: role prompts and standards ship in the package; a project keeps configuration, decisions, work and stage artefacts |
| C-10 | Pinax tickets would be a second record beside work files | ADR-009 single source; R-14 single source of truth | Work files remain the tickets; trackers connect through D-10 (Q-8) |
| C-11 | Six phases before release is long; direction is only proven by outside use | ADR-001: proven in this repository first; Phase 1 took three weeks | A 0.x pre-release on an outside project after Phase 3 (Q-7) |

### 1.4 Decisions to Take

| ID | Decision | Phase |
|---|---|---|
| D-1 | Purpose: Kanon is a co-worker that guides people, does routine work and never decides for them | Inter-phase |
| D-2 | Core model: lifecycle, stage, work, artefact, person; module interfaces for lifecycle, branch strategy, review policy, host, tracker and harness; one plugin format for built-ins, local installs and the Pantheon | 2 |
| D-3 | Enforcement layers: what the guard, `verify`, identity and host protection each guarantee | 2 |
| D-4 | Project footprint: what a project holds and where engine documentation lives | 2 |
| D-5 | Engineering standards for Kanon and for projects built with it: lint, format, types, coverage, duplication | 2 |
| D-6 | Default lifecycle and stages: inputs, roles, artefacts and exit checks per stage; nesting in the model | 3 |
| D-7 | Branch and review strategy: naming, grouping, rounds, pull request per stage branch, merge to `main` | 3 |
| D-8 | People and approvals: roles, approvers per work type, assignment and handoff of parallel work | 3 |
| D-9 | Status and the lifecycle view: sources, cross-branch reading, actions per person | 4 |
| D-10 | Integrations: host and tracker interfaces; GitHub, GitLab, GitHub Projects, Jira; CLI fallback | 5 |
| D-11 | Harness and model neutrality: adapters, generated files, model choice per role | 6 |

### 1.5 Draft Roadmap

**Release 1.0 (proposed, Q-1):** one project per repository; Git with GitHub and a CLI fallback; Claude Code and a generic `AGENTS.md` adapter; the default lifecycle; status and lifecycle view; setup for new and existing repositories; published as `kanon-engine` on PyPI.

| Phase | Name | Delivers | Exit |
|---|---|---|---|
| Inter | Direction | This roadmap; D-1 | Owner merges this work |
| 2 | Core Model and Refactor | D-2 to D-5; interfaces with built-in defaults in the plugin format; the engine refactored into them with Phase 1 behaviour unchanged; lint, format, type and coverage gates in Kanon's CI; engine material moved out of the project footprint; guard reassessed (includes `guard-bypass-fixes`) | Phase 1 test suite passes on the new structure; footprint and coverage targets in D-4 and D-5 met |
| 3 | Lifecycle and Work Flow | D-6 to D-8; the six default stages with their roles, artefacts and exit checks; `work/<id>` and stage branches; review rounds per D-7; pull request per stage branch, then to `main`; approvers per work type; parallel items and handoffs | One Kanon feature built end to end through the new flow, with cost recorded; 0.x pre-release trial on an outside project (Q-7) |
| 4 | Status and Visibility | D-9; status read across branches without checkout; actions assigned to named people on their own Desk; an interactive lifecycle view as generated static HTML linking to work and artefacts; an onboarding summary for new members; a record of completed work | A second person sees an action assigned to them on another branch; the view shows dependencies and blockers |
| 5 | Integrations | D-10; host interface with GitHub (App and `gh` fallback) and GitLab; tracker interface with GitHub Projects and Jira (import ticket context, create tickets from stages); cloud session parity; review and action records from hosts | Each integration passes the same interface tests; the CLI fallback completes a full work flow without the App |
| 6 | Setup and Adoption | D-11; `kanon init` analysis of new and existing repositories; coexistence with existing agent files; scan for lint, format, test and coverage tools with reasoned suggestions; lifecycle and branch defaults chosen at setup; adapters for Claude Code and `AGENTS.md` harnesses | Setup on an existing outside repository with its own agent files changes none of them |
| 7 | Release 1.0 | Stable command set; configuration migration from format 2; user documentation outside the project footprint; security review; PyPI release | The outside project from Phase 3 completes a work item on 1.0 |
| After 1.0 | Growth | Pantheon marketplace (Q-6); nested and organisation lifecycles with context across levels; multi-project and monorepo version control; the central Kanon App (Q-5); further hosts, trackers and harnesses | Planned after release |

### 1.6 Disposition of Current Work

| Item | State | Proposed |
|---|---|---|
| Cloud agent parity (`kanon/cloud-agent-parity/plan`, `/CA-1`) | Plan approved, paused | Superseded; input to Phase 5; branches deleted by the owner (Q-9) |
| Review and action records | Parked; round D2 unreviewed | Superseded; input to Phases 4 and 5 (Q-9) |
| `guard-bypass-fixes` branch | Unreviewed | Input to the D-3 reassessment in Phase 2 |
| Phase 1 action A-8 | Open on the owner's Desk | Unchanged |
| This repository's own branches | `kanon/<work>/plan` and item branches (P1-09) | Kept until Phase 3 delivers the new scheme, then used for Kanon's own work |

### 1.7 Sequence

1. This plan is committed on its own on `kanon/inter-phase-roadmap/plan`.
2. The owner answers Q-1 to Q-9 and comments on section 1.5; the plan is revised in place, questions and answers recorded in section 2.
3. When the owner confirms the direction, Kritos reviews the plan (at most two rounds) and the owner approves it.
4. The assistant replaces `kanon/docs/roadmap.md` and writes D-1 as a decision record; ADR statuses change only when their amending decision is written in its phase.
5. Kritos reviews the result; `kanon verify` passes; status set to `awaiting-approval`; the Desk is rebuilt.
6. `kanon github pr inter-phase-roadmap` opens a draft as the App; `kanon github ready` when ready; the owner's merge is the approval.

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-07 | Q-1 Release 1.0 scope. (a) as in section 1.5; (b) (a) plus GitLab and Jira; (c) (b) plus the Pantheon. Recommended and default: (a) | open |
| 2026-12-07 | Q-2 Core work branch name. (a) `work/<id>`, prefix configurable; (b) bare `<id>` as proposed; (c) `kanon/<id>`. Recommended and default: (a) | open |
| 2026-12-07 | Q-3 Refactor order. (a) design the model (D-2 to D-5), then refactor into it; (b) refactor the current engine first. Recommended and default: (a) | open |
| 2026-12-07 | Q-4 AutoBuild and engine mode. (a) retire autonomous building; headless mode for checks only; (b) keep for after 1.0. Recommended and default: (a) | open |
| 2026-12-07 | Q-5 Central Kanon App. (a) after 1.0; per-project App and CLI fallback for 1.0; (b) before 1.0. Recommended and default: (a) | open |
| 2026-12-07 | Q-6 Pantheon timing. (a) after 1.0; plugin format and local installs before; (b) before 1.0. Recommended and default: (a) | open |
| 2026-12-07 | Q-7 Outside trial. (a) 0.x pre-release on an outside project at the Phase 3 exit; (b) only at Phase 7. Recommended and default: (a) | open |
| 2026-12-07 | Q-8 Pinax. (a) dropped from the core; work files are the tickets; trackers through D-10; (b) Pinax as the default tracker. Recommended and default: (a) | open |
| 2026-12-07 | Q-9 Paused and parked work. (a) cloud agent parity and review and action records superseded, archived and used as inputs; their branches deleted by the owner; (b) kept paused. Recommended and default: (a) | open |

## 3. Review

Not yet reviewed.

## 4. Decision

Pending.

## 5. Cost

Recorded when work starts.
