---
type: doc
status: current
updated: 2026-12-07
---

# Roadmap

> **Summary:** Current: Kanon's phases to release 1.0 and after, re-evaluated against the owner's direction of 2026-12-07 (`kanon/sources.md`, sections 21 and 22).
> Changed only when the plan changes. Basis: `kanon/work/2026-12-07-inter-phase-roadmap.md`. Progress: `kanon/local/STATUS.md`.

## 1. Release 1.0

| Area | In 1.0 |
|---|---|
| Scope | One project per repository |
| Version control and hosts | Git; GitHub with Kanon's App and a CLI fallback; GitHub Projects |
| Assistants | Claude Code and a generic `AGENTS.md` adapter |
| Work flow | The default lifecycle, its stage branches and reviews |
| Visibility | Status across branches and people; the lifecycle view; marking work done, resolved or approved with no further commit or merge |
| Extension | The Pantheon, seeded with Kanon's own defaults |
| Adoption | Setup for new and existing repositories; published as `kanon-engine` on PyPI |

Branches carry the work key, for example core `KAN-12-metrics-page` and stage `implementation/info-card/KAN-12-metrics-page`, `implementation/usage-call/v2/KAN-12-metrics-page`. Details are decided in Phases 2 and 3.

## 2. Phases

| Phase | Name | Delivers | Exit |
|---|---|---|---|
| 0 | Foundation | Decisions, conduct standard, layout | Complete (`kanon/work/2026-11-13-phase-0-foundation.md`) |
| 1 | Core Engine | `kanon` command, review loop, approvals, verification, agent files, the Desk, branches and pull requests | Complete, approved 2026-12-07 (`kanon/work/2026-11-16-phase-1-plan.md`) |
| Inter | Direction | This roadmap; ADR-017 (purpose); ADR consequence notes | Owner merges `kanon/work/2026-12-07-inter-phase-roadmap.md` |
| 2 | Core Model and Refactor | Core model and module interfaces in one plugin format; enforcement layers; project footprint, with engine material moved out of what `kanon init` writes; engineering standards and CI gates; work keys replacing the current short codes, with existing records migrated; a record state model in which completing, resolving, merging or approving needs no further commit or merge; the engine refactored into the new structure; guard reassessed, including `guard-bypass-fixes` | Phase 1 tests pass, except those rewritten for the intended changes; footprint and coverage targets met; a merged work file shows as complete with no further commit |
| 3 | Lifecycle and Work Flow | Six default stages (planning, analysis, design, implementation, testing, deployment and maintenance) with roles, artefacts and exit checks; core and stage branches; review rounds (two per stage branch, three on the core work branch); pull request per stage branch, then to `main`; approvers per work type; parallel work and handoffs; conduct extension | One Kanon feature built end to end, with cost recorded; first outside trial as a 0.x pre-release |
| 4 | Status and Visibility | Status read across branches without checkout; actions assigned to named people on their own Desk; an interactive lifecycle view as generated static HTML linking to work and artefacts, showing completed and planned work; an onboarding summary; interactive marking of work and actions as done, resolved or approved, approvals only by an approver (ADR-003) | A second person sees an action assigned to them on another branch; the view shows dependencies, blockers and planned work; work marked complete from the view or by its merge shows as complete with no further commit |
| 5 | Integrations | Host interface with GitHub (App and `gh` fallback); tracker interface with GitHub Projects (import ticket context, create tickets from stages and required actions); cloud session parity; review and action records from GitHub; merges and approvals read back as completion | Host and tracker pass interface tests written for any implementation; the CLI fallback completes a full work flow without the App |
| 6 | Pantheon | The `pantheon` repository; entries for agents, tools, integrations, stages, lifecycles and branch strategies; preset lifecycles; submission checks, independent review and maintainer approval; adoption at pinned versions in `kanon.lock`; Kanon's own defaults published as the first entries | A built-in replaced by a Pantheon entry with no engine change |
| 7 | Setup and Adoption | `kanon init` analysis of new and existing repositories; lifecycle, branch strategy and agents proposed from the Pantheon; coexistence with existing agent files; scan for lint, format, test and coverage tools with reasons; adapters for Claude Code and `AGENTS.md` harnesses | Second outside trial on an existing repository with its own agent files: setup changes none of them and a work item completes |
| 8 | Release 1.0 | Stable command set; configuration migration from format 2; supported platforms and Python versions; version numbering and changelog; publishing pipeline to PyPI; user documentation outside the project footprint; security review | The trial projects complete a work item on 1.0 |

## 3. After 1.0

| Item | Basis |
|---|---|
| GitLab and Jira | Owner (inter-phase work file, section 2, Q-1) |
| Nested and organisation lifecycles with context across levels; status across several projects; multi-project and monorepo version control | Owner direction, `kanon/sources.md` section 21 |
| A central Kanon App that teams install | Owner (inter-phase work file, section 2, Q-5); ADR-014 |
| AutoBuild, within approved plans | Owner (inter-phase work file, section 2, Q-4); ADR-017 |
| Further hosts, trackers and harnesses | Owner direction, section 21 |
