---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-021: Engineering Standards

> **Decision:** Kanon's own code is gated by Ruff, mypy and 85 percent branch coverage in CI. Projects get a standards profile per ecosystem that adopts the tools they already use; Phase 2 builds the Python profile and describes the Node.js one.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-007.

## Context

- `pyproject.toml` lists only `pytest`; CI runs tests and `kanon verify` with no lint, type or coverage gate (Phase 2 work file, section 1.1).
- 56 source lines exceed 120 characters and the longest is 188 (`awk` over `src/kanon/*.py`, 2026-12-16).
- The owner wants these standards for Kanon and configurable, swappable ones for projects in any ecosystem (Q-3; `kanon/sources.md`, section 23).

## Decision

| Rule (Kanon itself) | Tool and setting | Enforced in CI |
|---|---|---|
| Lint | Ruff, rules `E`, `W`, `F`, `I`, `B`, `UP`, `SIM`, `C90` (complexity 12), `PL`, `RUF` | `lint` job: `ruff check` |
| Format | Ruff formatter, line length 120 | `lint` job: `ruff format --check` |
| Types | mypy `strict` for `core`, `model`, `interfaces`, `enforce` and every new module; `check_untyped_defs` elsewhere until refactored | `lint` job: `mypy` |
| Coverage | `pytest-cov`, line and branch, `--cov-fail-under` at the P2-08 baseline, rising to 85 by P2-14 | check job, Ubuntu |
| Duplication | one Git adapter and one document model (source-search test, P2-09); import direction (ADR-018) | check job: tests |
| Size | modules at most 400 lines and functions at most 60 lines (a structure test); statements per function at most 50 (Ruff `PLR0915`, `max-statements`) | check job: tests; `lint` job: `ruff check` |

- **Standards profile (projects):** a data plugin (ADR-018) holding detection markers, the commands for lint, format check, type check, test and coverage, and thresholds. A tool the project already configures is adopted; a profile default is proposed and never imposed.
- **Use:** the review policy runs the profile's commands as free checks before a model review (ADR-007 cost rules); setup's scan of a repository is Phase 7.
- **Python profile (built in Phase 2):** markers `pyproject.toml`, `setup.cfg`; adopts Ruff, Black, Flake8 or Pylint; mypy or Pyright; pytest or unittest; coverage.py.
- **Node.js profile (described):** marker `package.json`; package manager from the lockfile (npm, pnpm, Yarn, Bun); adopts the `lint`, `test` and `typecheck` scripts; ESLint, Biome or Prettier; `tsc --noEmit` when `tsconfig.json` exists; Vitest or Jest coverage. It needs only a new data plugin, provided the format supports markers of the forms "file present" and "JSON or TOML key present" (assessment; P2-10 builds the format).

## Basis

- Owner answer Q-3 and its words (`kanon/sources.md`, section 23); inter-phase decision D-5.
- ADR-015: the check runs when a pull request is marked ready, so the new jobs add no runs on pushes.

## Consequences

- P2-08 adds the tools, records baselines and fixes or lists existing violations; each gate is shown to fail on a deliberate violation.
- The `lint` job joins the required checks on `main` (owner action, ADR-019).
- Java and other ecosystem profiles are further data plugins after 1.0, with ADR-024's distribution.
