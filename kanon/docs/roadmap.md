---
type: doc
status: current
updated: 2026-12-07
---

# Roadmap

> **Summary:** Kanon's phases to release 1.0 and after, re-evaluated against the owner's direction of 2026-12-07.
> Basis and traceability: `kanon/work/2026-12-07-inter-phase-roadmap.md`. Current progress: `kanon/local/STATUS.md`.

## 1. Release 1.0

| Area | In 1.0 |
|---|---|
| Scope | One project per repository |
| Version control and hosts | Git; GitHub with Kanon's App and a CLI fallback; GitHub Projects |
| Assistants | Claude Code and a generic `AGENTS.md` adapter |
| Work flow | The default lifecycle, its stage branches and reviews |
| Visibility | Status across branches and people; the lifecycle view |
| Extension | The Pantheon, seeded with Kanon's own defaults |
| Adoption | Setup for new and existing repositories; published as `kanon-engine` on PyPI |

Branches carry the work key, for example `KAN-12-metrics-page` and `implementation/info-card/KAN-12-metrics-page`.

## 2. Phases

| Phase | Name | Delivers | Exit |
|---|---|---|---|
| 0 | Foundation | Decisions, conduct standard, layout | Complete (`kanon/work/2026-11-13-phase-0-foundation.md`) |
| 1 | Core Engine | `kanon` command, review loop, approvals, verification, agent files, the Desk, branches and pull requests | Complete, approved 2026-12-07 (`kanon/work/2026-11-16-phase-1-plan.md`) |
| Inter | Direction | This roadmap; ADR-017 (purpose) | Owner merges `kanon/work/2026-12-07-inter-phase-roadmap.md` |
| 2 | Core Model and Refactor | Core model and module interfaces in one plugin format; enforcement layers; project footprint; engineering standards and CI gates; work keys replacing the current short codes, with existing records migrated; the engine refactored into the new structure; guard reassessed, including `guard-bypass-fixes` | Phase 1 tests pass, except those rewritten for the intended changes; footprint and coverage targets met |
| 3 | Lifecycle and Work Flow | Six default stages (planning, analysis, design, implementation, testing, deployment and maintenance) with roles, artefacts and exit checks; core and stage branches; review rounds (two per stage branch, three on the core work branch); pull request per stage branch, then to `main`; approvers per work type; parallel work and handoffs; conduct extension | One Kanon feature built end to end, with cost recorded; first outside trial as a 0.x pre-release |
| 4 | Status and Visibility | Status read across branches without checkout; actions assigned to named people; an interactive lifecycle view as generated static HTML, showing completed and planned work; an onboarding summary | A second person sees an action assigned to them on another branch; the view shows dependencies, blockers and planned work |
| 5 | Integrations | Host interface with GitHub (App and `gh` fallback); tracker interface with GitHub Projects; cloud session parity; review and action records from GitHub | Host and tracker pass interface tests written for any implementation; the CLI fallback completes a full work flow |
| 6 | Pantheon | The `pantheon` repository; entries for agents, tools, integrations, stages, lifecycles and branch strategies; preset lifecycles; submission checks and review; adoption at pinned versions | A built-in replaced by a Pantheon entry with no engine change |
| 7 | Setup and Adoption | Analysis of new and existing repositories; variants proposed from the Pantheon; coexistence with existing agent files; scan for lint, format, test and coverage tools with reasons; harness adapters | Second outside trial on an existing repository with its own agent files |
| 8 | Release 1.0 | Stable command set; configuration migration; supported platforms and Python versions; version numbering and changelog; publishing pipeline; user documentation; security review | The trial projects complete a work item on 1.0 |

## 3. After 1.0

| Item | Basis |
|---|---|
| GitLab and Jira | Owner, Q-1 (2026-12-07) |
| Nested and organisation lifecycles; status across several projects; multi-project and monorepo version control | Owner direction, `kanon/sources.md` section 21 |
| A central Kanon App that teams install | Owner, Q-5 (2026-12-07); ADR-014 |
| AutoBuild, within approved plans | Owner, Q-4 (2026-12-07); ADR-017 |
| Further hosts, trackers and harnesses | Owner direction, section 21 |
