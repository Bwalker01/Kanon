---
type: decision
status: accepted
updated: 2026-12-16
---

# ADR-007: GitHub Mode and Cost Control

> **Decision:** GitHub Projects, branches and pull requests form an optional layer over the repository. Tokens and Actions minutes are spent only where they add value.
> **Status:** Accepted by the owner, 2026-11-16 (R-1).

## Context

- The owner asked for optional GitHub support: tickets and tool progress on a Project board, branches merged into reviewable pull requests with a breakdown and reviewer notes, minimal Actions usage and a token-conscious loop.
- GitHub does not allow a pull request's author to approve it.

## Decision

- **Source of truth:** the repository. GitHub mirrors it; only approvals, change requests and owner-edited fields are read back.
- **Branches:** one per ticket, merged into one pull request per approved plan. The description is generated from Kanon's files without a model call; reviewer notes are posted beneath.
- **Identity:** in GitHub mode Kanon acts through its own GitHub App or bot account, so the owner can approve under their own account.
- **Actions:** none by default; all GitHub operations run locally through `gh`. One optional check runs once per pull request, without model calls.
- **Cost rules:** free checks before model calls; summaries before full files; files instead of transcripts; only the next slice planned in full; three review rounds; a model chosen per role; per-ticket token budgets; cost shown on every work file.

## Basis

- Owner request (`kanon/sources.md`, section 4).
- `gh` 2.89 Project commands verified locally.
- Claude Code session logs record per-message token usage (verified 2026-11-13).

## Consequences

- Branches, pull requests and Kanon's identity (a GitHub App) in Phase 1; the Project board in Phase 2 (owner, 2026-11-17).
- Roadmap of 2026-12-07: the Project board moves to Phase 5; per-stage pull requests, review rounds and budgets are decided in Phase 3; enforcement and CI gates in Phase 2; the "Source of truth" bullet widens to tracker keys, imported ticket context and merges read back as completion in Phases 2 and 5; hosts beyond GitHub after 1.0 (`kanon/docs/roadmap.md`, `kanon/work/2026-12-07-inter-phase-roadmap.md` section 1.2).
- Amended by ADR-019, ADR-021 and ADR-023 (proposed, 2026-12-16): the check and `lint` jobs, with `kanon verify` and the standards gates, are required checks; a merge is read back from Git as completion.
