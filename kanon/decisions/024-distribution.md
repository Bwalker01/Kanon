---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-024: Distribution

> **Decision:** One Python engine, published to PyPI and, from 1.0, to npm as prebuilt platform binaries behind a small launcher; both use the name `kanon-engine`. Java build tools and other package managers follow after 1.0 with the same binaries.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-005 and ADR-006.

## Context

- The owner put npm in 1.0 and asked for reuse across ecosystems with as little duplication as possible (Q-6; `kanon/sources.md`, section 23).
- Kanon is Python 3.11+ with one native dependency, `cryptography` (`pyproject.toml`).

## Options

| Option | User needs | Build and CI cost | Duplicates |
|---|---|---|---|
| npm launcher that runs the PyPI package (`uvx` or `python -m kanon`) | Git, Node.js, Python 3.11+ or uv | One small package per release | Nothing |
| Prebuilt binaries per platform in npm packages, chosen by a launcher (chosen) | Git and Node.js only | One standalone build per platform per release (Linux and macOS on x64 and arm64, Windows x64) | A launcher of about 30 lines |
| Engine rewritten in a portable language | Git only | A second engine to build and test | The whole engine |

## Decision

- **PyPI:** `kanon-engine`, command `kanon`, as today.
- **npm:** `kanon-engine` holds the launcher and lists one optional package per platform; each holds a standalone executable built from the same source with PyInstaller. On a platform without a binary, the launcher runs the PyPI package through `uvx` and says so.
- **Shared:** the engine, record format, plugins and templates. **Per ecosystem:** the launcher, package metadata, the standards profile (ADR-021) and a publishing job.
- **Builds** run only on release tags, so pull requests add no build minutes.
- **After 1.0:** Java build tools (a Maven or Gradle plugin that fetches the same binary), Homebrew and others, each a launcher over the same builds.

## Basis

- Owner answers Q-6 and Q-3 (`kanon/sources.md`, section 23); inter-phase decision D-16 added in Phase 2.
- Name checks, 2026-12-16: npm `kanon-engine` returned 404 (free); `kanon` and `kanon-cli` are taken; PyPI `kanon-engine` returned 404 (free).
- The launcher and per-platform packages pattern is used by esbuild and Biome (assessment from their published packages; not tested for Kanon).

## Consequences

- Phase 8 adds the binary builds, the npm publishing job, and checks that each binary runs `kanon verify` on a sample project.
- Owner actions, Phase 8: register `kanon-engine` on PyPI and npm and create an npm scope for the platform packages; the scope name is chosen and checked in Phase 8.
- A binary bundles a fixed set of dependencies, so a local code plugin (ADR-018) that imports a package outside that set fails under the npm build; data plugins are unaffected (assessment, untested). Phase 6 decides how code plugins reach binary installs.
- Untested: binary size, start-up time and antivirus false positives on Windows; Phase 8 measures them, and the `uvx` fallback stays if a platform fails.
- ADR-005: Kanon is also distributed through npm. ADR-006: `kanon-engine` is the name in every ecosystem.
