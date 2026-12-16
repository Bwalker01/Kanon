---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-020: Project Footprint

> **Decision:** A project holds only its own record. Kanon's conduct standard, role prompts and templates stay in the installed package; `kanon init` writes two files and the `.gitignore` block for commit, and other folders appear on first use.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-009.

## Context

- `kanon init` writes 13 files for commit: the roadmap, conduct standard, learnings, sources, five role files, `kanon.toml` and three `.gitkeep` files (`src/kanon/init.py`, lines 96 to 106).
- Engine material copied into each project goes stale when Kanon is upgraded, and the owner asked for a minimal footprint (`kanon/sources.md`, section 21).

## Decision

| File | Written by | Committed |
|---|---|---|
| `kanon/kanon.toml` | `kanon init` | yes |
| `kanon/docs/roadmap.md` | `kanon init` | yes |
| Kanon block of `.gitignore` | `kanon init`, `kanon sync` | yes |
| `kanon/work/<date>-<topic>.md` | `kanon new` | yes, on first use |
| `kanon/decisions/<n>-<title>.md` | the first decision record | yes, on first use |
| `kanon/docs/learnings.md`, `kanon/sources.md`, `kanon/archive/` | the first learning, recorded instruction or archived file | yes, on first use |
| Agent files, Desk, hooks | `kanon sync`, `kanon desk`, `kanon init` | no (ADR-010, ADR-011) |

- **Engine material:** the conduct standard, role prompts and templates live in the package (`src/kanon/templates/`). `kanon sync` renders them into the generated, ignored agent files, and `kanon docs <name>` prints them.
- **Project additions:** a project may add `kanon/docs/conduct.md`, which the generated files append to the built-in standard. It is optional and created by no command.
- **Existing projects:** files that earlier versions wrote are left in place and not read; `kanon sync` names them once so the team can delete them (Q-8: no existing record changes).
- **This repository:** the package templates are the record of Kanon's own standard and roles; P2-13 removes the copies under `kanon/docs/` and updates the paths in the project rules.

## Basis

- Owner direction, `kanon/sources.md` section 21; inter-phase decision D-4.
- File list read from `src/kanon/init.py` on 2026-12-16.

## Consequences

- `kanon init` on an empty repository writes 2 files plus the `.gitignore` block, down from 13; P2-13 tests the exact list.
- Upgrading Kanon updates every project's standard and roles at the next `kanon sync`, with no commit in the project.
- ADR-008: the conduct standard's home becomes the package; it still changes only by decision record.
- ADR-009: `docs/`, `archive/` and `decisions/` stay in the layout but appear on first use.
- Skill and agent templates that point to `kanon/docs/roles/` are changed to the rendered copies (P2-13).
