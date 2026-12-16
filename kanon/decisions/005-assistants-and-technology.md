---
type: decision
status: accepted
updated: 2026-12-16
---

# ADR-005: Assistants and Technology

> **Decision:** Claude Code is supported first; the method stays assistant-neutral. Kanon is a Python 3.11+ package under the MIT licence.
> **Status:** Accepted by the owner, 2026-11-16 (R-1).

## Context

- The brief requires the engine to work with whichever AI assistant is connected.
- Pinax requires Python 3.10+ and AutoBuild 3.11+; all upstream projects are MIT-licensed.

## Decision

- **First assistant:** Claude Code. Others are added through thin adapters, never a second copy of the method.
- **Root instructions:** `AGENTS.md`, read by most coding agents; `CLAUDE.md` imports it.
- **Package:** `kanon-engine` on PyPI, command `kanon`, Python 3.11+, managed with `uv`.
- **Licence:** MIT.

## Basis

- Owner answers 5 and 6; `uv` by default (2026-11-14).
- Koine-OS adapter guidance: wrappers of at most 30 lines.
- AGENTS.md convention (`agentsmd/agents.md`).

## Consequences

- Kanon can import Pinax and AutoBuild directly.
- Support for other assistants is scheduled for Phase 5.
- Root instructions superseded by ADR-010: Kanon's instructions are generated into `.claude/rules/`.
- Roadmap of 2026-12-07: Pinax is dropped from the core (owner, Q-8); AutoBuild is after 1.0 (Q-4); other assistants are Phase 7, under a harness neutrality decision in that phase (`kanon/docs/roadmap.md`; owner answers in `kanon/work/2026-12-07-inter-phase-roadmap.md` section 2).
- Amended by ADR-024 (proposed, 2026-12-16): Kanon is also published to npm as platform binaries, from 1.0.
