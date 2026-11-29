---
type: work
status: planning
updated: 2026-11-29
---

# Verify Merge History

> **Summary:** `kanon verify` reads a work file's history from `HEAD` only, so during an unfinished merge a work file new on the
> other branch looks as if its plan was never committed alone, and the pre-commit hook refuses the merge commit. The fix reads `MERGE_HEAD` too.
> **Decision needed:** None until Kritos passes the plan; then approve it (`kanon approve verify-merge-history --plan` or a reply).

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`history_of`), tests in `tests/test_verify.py` |
| Inputs | The blocked merge of `origin/main` (be20c4c) into `kanon/cloud-session-parity/plan` on 2026-11-29; the owner's choice "fix the check first" (section 2) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Observed | Merging be20c4c into `kanon/cloud-session-parity/plan` stopped on a conflict in `tests/test_github.py`. After it was resolved, `git commit` ran the pre-commit hook (`kanon verify`), which reported `[loop] the filled Plan was not committed on its own before the build and review` for `2026-11-25-agent-commit-identity.md` and `2026-11-25-desk-dark-theme.md`. Both files pass on `main`. |
| Cause | `history_of` (`src/kanon/verify.py`) runs `git log --follow -- <file>` from `HEAD`. Before the merge commit exists, `HEAD` does not contain the commits that created those two files, so the history is empty and `_plan_committed_alone` returns False. |
| Evidence | In a temporary clone, the same merge committed with `--no-verify` makes `_plan_committed_alone` return True for both files (probe run on 2026-11-29; the clone was removed). |
| Fix | When `git rev-parse -q --verify MERGE_HEAD` succeeds, `history_of` logs `HEAD` and `MERGE_HEAD` together (`git log --follow ... HEAD MERGE_HEAD -- <file>`), so the history matches what it will be once the merge is committed. Without a merge in progress, the command is unchanged. |
| Not changed | The rule itself (`_plan_committed_alone`); the hooks; other in-progress states (cherry-pick, rebase), which are not used in the Kanon workflow (assessment). |
| Risk | A work file that broke the rule on the other branch now fails during the merge as well, which is the intended result. |
| Branches | Plan branch `kanon/verify-merge-history/plan`, cut from `main` at be20c4c. One item, `VM-1`, on `kanon/verify-merge-history/VM-1`. |
| Identity | This session started before `kanon sync` wrote the App identity, so it sets the four `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables for `kanon-agent[bot]` on each commit, and every commit on the pull request is the App's. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VM-1 built, reviewed by Kritos and merged into the plan branch. 4. `kanon github pr`, `notes` and `ready`. 5. The owner merges, which approves the result. 6. The merge into `kanon/cloud-session-parity/plan` is retried and must commit with the hook in place. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| During an unfinished merge that brings in a work file whose plan was committed alone on the other branch, `kanon verify` reports no loop finding for it | Test in a temporary repository, failing on the current code |
| During the same kind of merge, a work file whose plan was not committed alone on the other branch is still reported | Test in a temporary repository |
| Without a merge in progress, the history is the same as before | Existing tests pass unchanged |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |
| The merge of `main` into `kanon/cloud-session-parity/plan` commits with the pre-commit hook running | Recorded in section 3 after step 6 |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| VM-1 | Merge-aware history | `history_of` change and tests |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-29 | Commit the blocked merge with `--no-verify` once, or fix the check first? | Owner: "fix the check first." |

## 3. Review

Not yet reviewed.

## 4. Decision

Pending.

## 5. Cost

Recorded when work starts.
