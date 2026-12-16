---
type: decision
status: proposed
updated: 2026-12-16
---

# ADR-022: Work Keys

> **Decision:** Each piece of work gets a key such as `KAN-12`, its parts are addressed under it (`KAN-12/2`, `KAN-12/Q3`), and branches carry the key. Keys apply to work created after P2-11 lands; existing records keep their codes.
> **Status:** Proposed; accepted by the owner's merge of `kanon/work/2026-12-16-phase-2-core-model-and-refactor.md`. Amends ADR-001 and ADR-009.

## Context

- Phase 1 codes (P1-05, A-1, K-139, C-5, G-15, round letters) mix global and per-file counters, and the owner found them confusing (inter-phase Q-2; `kanon/sources.md`, section 21).
- Branches use `kanon/<work>/plan`; the owner asked that they look like ordinary branches (inter-phase Q-2).

## Decision

- **Key:** `<PREFIX>-<n>`. The prefix is set at setup in `[kanon] key_prefix` (this repository: `KAN`); `n` counts up per project. With a tracker connected (Phase 5), the tracker's key is used.
- **Allocation:** `kanon new` takes the highest key on `main` and on every fetched branch, plus one, and writes it to the work file's frontmatter as `key`. `kanon verify` fails when two work files share a key; the branch whose pull request opens later renumbers before it opens (ADR-015).
- **Parts**, numbered within the work file and written without the key inside it:

  | Part | Form | Example |
  |---|---|---|
  | Item | `<KEY>/<n>` | `KAN-12/2` |
  | Question | `<KEY>/Q<n>` | `KAN-12/Q3` |
  | Action | `<KEY>/A<n>` | `KAN-12/A1` |
  | Review finding | `<KEY>/F<n>` | `KAN-12/F7` |
  | Review round | `R<n>` in the work file | `R2` |

- **Branches:** the work branch is `<KEY>-<slug>` (`KAN-12-metrics-page`); an item branch is `item/<n>/<KEY>-<slug>` until Phase 3 replaces `item` with the stage name; versions are written `v<n>`. An optional `[kanon] branch_prefix` adds a project's own prefix.
- **When keys start:** with work created after P2-11 lands. Every existing record keeps its codes, open or complete, and no existing file is changed (Q-8). Decision records keep `ADR-<n>`.
- **Technical debt:** the migration of old codes in work files, decisions and documents is a roadmap backlog item, to be placed in a phase when useful or needed. Git history, commit messages and source comments stay out of any migration.

## Basis

- Owner answers: inter-phase Q-2 and Q-10 (prefixed keys); Phase 2 Q-7 and Q-8, verbatim in `kanon/sources.md` section 24.
- Git refuses a branch `a` beside `a/b`, so item branches put the part before the key.

## Consequences

- Old and new codes appear side by side after P2-11; readers resolve old codes from the file that defines them.
- `kanon branch`, `kanon github pr` and the merge hook read branch names through the branch strategy (ADR-018).
- The agent rule and memory that branches start with `kanon/` change when P2-11 lands.
- ADR-001: "create tickets" becomes work keys. ADR-009: frontmatter gains `key` for new work files.
