---
type: decision
status: proposed
updated: 2026-12-07
---

# ADR-017: Kanon as a Co-Worker

> **Decision:** Kanon guides people through their work, does routine work for them and explains it at their level; it never decides for them. Amends ADR-001.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-07-inter-phase-roadmap.md`.

## Context

- ADR-001 describes a pipeline from intake to release run through specialist agents, and the previous roadmap listed "Engine mode, AutoBuild" as Phase 3 (`kanon/docs/roadmap.md` before 2026-12-07).
- The owner's direction of 2026-12-07 sets Kanon's role as a co-worker for one person or a team (`kanon/sources.md`, section 21, paragraphs 8 and 15).

## Decision

- **Role:** Kanon is a co-worker. It is neither a build-everything tool nor a team member in its own right.
- **Decisions:** people decide. Agents recommend with evidence, challenge weak ideas, ask when information is missing and infer nothing from incomplete evidence.
- **Work:** agents take on routine work and speed delivery. People can do any part themselves, with the context they need to do it.
- **Explanation:** information is concise and given at the person's technical level, so people learn as they work.
- **Pipeline:** ADR-001's pipeline is replaced by a replaceable lifecycle, decided in Phase 3.
- **Unattended building:** AutoBuild, if built after 1.0, stays inside an approved plan and its reviews.

## Basis

- Owner direction, `kanon/sources.md` section 21.
- Owner answers Q-1 to Q-11, `kanon/work/2026-12-07-inter-phase-roadmap.md` section 2.

## Consequences

- ADR-001's Decision and Consequences are read through this record.
- The conduct standard is extended in Phase 3 (ADR-008), carrying these points into it, and role prompts follow it.
- Roadmap: `kanon/docs/roadmap.md`.
