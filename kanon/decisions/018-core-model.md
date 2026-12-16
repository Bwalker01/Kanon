---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-018: Core Model and Plugin Format

> **Decision:** Kanon is a layered package: a shared core, eight entities, seven replaceable module interfaces with built-in defaults in one plugin format, and an enforcement layer no plugin can replace.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-004.

## Context

- The engine is 15 flat modules (4,977 lines); Git access is spread over seven modules and work-file parsing over five (Phase 2 work file, section 1.1).
- The roadmap needs replaceable lifecycles, branch strategies, hosts, trackers and harnesses, and one format for built-ins and Pantheon entries (`kanon/docs/roadmap.md`, Phases 2 and 6).

## Decision

- **Entities:** project (`kanon.toml`, approvers), person (profile, outside the repository), lifecycle (ordered stages and allowed status changes), stage (Phase 3), work (one work file and its key), artefact (a file a work produces), decision (an ADR), action (a step only a person can take, in a work file).
- **Interfaces** (input to output; built-in default):

  | Interface | Input | Output | Default |
  |---|---|---|---|
  | Lifecycle | work | stages, allowed status changes, exit checks | Phase 1 flow: planning, in progress, awaiting approval, complete, parked |
  | Branch strategy | work, part | branch names, merge targets, merge order | Phase 1 plan and item branches, then ADR-022 |
  | Review policy | work, change | reviewer, round limit, free checks to run first | Kritos; limit from `kanon.toml` |
  | Host | branch, work | push, pull request state changes, merge events | GitHub through Kanon's App |
  | Tracker | work key | ticket context in, tickets out | none (work files are the tickets) |
  | Harness | project, person | agent files and the harness's own settings | Claude Code |
  | Standards profile | project files | lint, format, type, test and coverage commands; thresholds | Python (ADR-021) |

- **Commands mapped:** `new`, `status`, `questions` and `desk` read work through the lifecycle; `branch` uses the branch strategy; `github` is the host; `sync` drives the harness; `profile` edits the person; `usage`, `init` and `docs` (ADR-020) are services; `approve`, `request-changes`, `transcribe`, `verify`, the merge hook and the guard are enforcement.
- **Plugin format:** a folder holding `kanon-plugin.toml` (name, version, kind, `requires-kanon`, entry) plus data files. Data kinds (lifecycle, standards profile, agent) need no code; code kinds name a Python `module:object` that implements the interface. Built-ins ship in the package in the same format; a project selects one per interface under `[modules]` in `kanon.toml`.
- **Trust boundary (Phase 2):** plugins load only from the package's built-ins and from local paths listed under `[plugins]` in `kanon.toml`. Enforcement (document model, approvals, `verify`, the merge-review check, guard and Kanon's deny rules) is never a plugin and cannot be replaced; `kanon sync` installs the guard hook and deny rules whatever harness plugin is chosen, where the harness supports hooks and deny rules. Pinning, hashes and review of outside entries wait for Phase 6.
- **Structure (owner, Q-9):** layered, with imports pointing one way: `cli` to `services` to `interfaces` and `enforce` to `core`; `builtin` imports only `interfaces`, `model` and `core`.

  | Package | Holds |
  |---|---|
  | `core` | document model (from `schema.py` and the parsers), Git adapter, settings loader, templates |
  | `model` | the entities above |
  | `interfaces` | the seven interfaces and the plugin loader |
  | `enforce` | approvals (`approve`, `transcribe`, `request-changes`), `verify`, merge hook, guard, deny rules |
  | `builtin` | the defaults, each a plugin: GitHub host (from `github.py`), Claude Code harness, Phase 1 lifecycle and branch names (from `branch.py`), Kritos review, Python profile |
  | `services` | desk, status, questions, usage, new, sync, init, profile, docs |
  | `cli` | one module per command |

## Basis

- Owner answers Q-1 and Q-9 with each structure's trade-offs (`kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`, section 2, Q-9).
- Inter-phase decision D-2 and roadmap Phase 2.

## Consequences

- P2-09 builds `core`; P2-10 builds `interfaces`, `builtin` and the `cli` split, with a test that replaces a default by a stub plugin and a test that an enforcement module cannot be replaced.
- An import-direction test fails a build that breaks the layer order (assessment: a source search, as in P2-09).
- ADR-004: entries use this plugin format; Phase 6 widens the trust boundary.
- Plugins in other languages (a command speaking JSON) are an assessment for Phase 6, not built in Phase 2.
