---
type: work
status: complete
updated: 2026-12-04
---

# Verify Merge History

> **Summary:** `kanon verify` reads a work file's history from `HEAD` only, so during an unfinished merge a work file new on the
> other branch looks as if its plan was never committed alone, and the pre-commit hook refuses the merge commit. The fix reads `MERGE_HEAD` too.
> **Decision needed:** None. The owner merged pull request #13, which approves the result; closed 2026-12-04.

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`history_of`, a shared `merge_heads`), `src/kanon/approve.py` (`merged_pull_requests`), tests in `tests/test_verify.py` |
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
| Fix | A new `merge_heads(root)` in `src/kanon/verify.py` returns every hash in `MERGE_HEAD`, found through `git rev-parse --git-path MERGE_HEAD` and read line by line as `check_merge` does in `src/kanon/branch.py`, so an octopus merge is covered (M-3); it returns an empty list when no merge is in progress. `history_of` logs `HEAD` and those heads together (`git log --follow ... HEAD <heads> -- <file>`). For a file added on one side, or renamed in a straight line, this gives the versions and order the history will have once the merge is committed (Kritos probe, P1). With a rename on one side and edits to the old name on the other, `--follow` drops the edits made under the old name, so the list can differ from the committed one (M-2; a known limit, assessment). Without a merge in progress, the command is unchanged. |
| Not changed | The rules themselves (`_plan_committed_alone`, K-400); the hooks; other in-progress states (cherry-pick, rebase), which are not used in the Kanon workflow (assessment). |
| Risk | A work file that broke the rule on the other branch now fails during the merge as well, which is the intended result. |
| Approval check | `merged_pull_requests` in `src/kanon/approve.py` also reads only `HEAD`'s merge commits. During a merge it misses pull requests merged only on the other side, so a work file brought in as `complete` after "Approved on merge of pull request #N" would be reported as not merged (K-400). It gains the same `HEAD` plus `merge_heads` revisions (M-1). |
| Branches | Plan branch `kanon/verify-merge-history/plan`, cut from `main` at be20c4c. One item, `VM-1`, on `kanon/verify-merge-history/VM-1`. |
| Identity | This session started before `kanon sync` wrote the App identity, so it sets the four `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables for `kanon-agent[bot]` on each commit, and every commit on the pull request is the App's. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VM-1 built, reviewed by Kritos and merged into the plan branch. 4. `kanon github pr`, `notes` and `ready`. 5. The owner merges, which approves the result. 6. The merge into `kanon/cloud-session-parity/plan` is retried and must commit with the hook in place. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| During an unfinished merge that brings in a work file whose plan was committed alone on the other branch, `kanon verify` reports no loop finding for it | Test in a temporary repository, failing on the current code |
| During the same kind of merge, a work file whose plan was not committed alone on the other branch is still reported | Test in a temporary repository |
| During a merge, a work file changed on both sides, with its first filled-plan version on the `HEAD` side, is not reported | Test in a temporary repository (M-4) |
| During a merge, a work file completed on the other side by the merge of pull request #N is not reported as not merged | Test in a temporary repository (M-1) |
| An octopus merge's second head is read | Test of `merge_heads` (M-3) |
| Without a merge in progress, `history_of` returns the same versions as `git log --follow -- <file>` from `HEAD`, and `merge_heads` returns nothing | Direct test (M-4) |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |
| The merge of `main` into `kanon/cloud-session-parity/plan` commits with the pre-commit hook running | Recorded in section 3 after step 6 |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| VM-1 | Merge-aware history | `merge_heads`, `history_of` and `merged_pull_requests` changes and tests |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-29 | Commit the blocked merge with `--no-verify` once, or fix the check first? | Owner: "fix the check first." |

## 3. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (a9f5839) | Kritos (`kritos-reviewer` agent) | pass | None | Cause confirmed by reproducing the blocked merge; `HEAD MERGE_HEAD` clears it. Non-blocking M-1 (`merged_pull_requests` has the same defect), M-2 (rename limit stated as an assessment), M-3 (every head of `MERGE_HEAD` read) and M-4 (more tests) applied to the plan. |
| R1 | VM-1 (7c1f8ea) | Kritos (`kritos-reviewer` agent) | pass | None | Acceptance rows 1 to 7 met; mutation runs confirm rows 1, 3, 4 and 5 fail without the change. Non-blocking: M-5 recorded below as a known limit; M-6 (tests are in `tests/test_verify_merge.py`, not `tests/test_verify.py` as the Output row says), M-7 (row 4 is tested through `merged_pull_requests`, one level below `kanon verify`) and M-8 (the revision list is built in two places) recorded, no change. |

### Acceptance Row 5 (Sequence Step 6)

- 2026-11-30: the merge of `origin/main` (e9c221c) into `kanon/cloud-session-parity/plan` committed as fd3934a with the pre-commit hook running; `kanon verify` reported all checks passed.
- A first retry on 2026-11-29 was refused for an unrelated reason (51 writing findings from a session worktree under `.claude/worktrees/`), fixed by VF-2 of `2026-11-29-verify-follow-copies.md` (pull request #14).

### Known Limit (M-5)

- `git log --follow` applies copy detection, so a new work file that is mostly template text can be followed into an older, similar work file, and `history_of` then includes that file's versions (Kritos probe, R1: `C087 a.md b.md`).
- `_plan_committed_alone` can then judge the new file on the other file's first filled-plan version; this predates VM-1, since the `HEAD`-only command did the same.
- Assessment: low risk in practice, since a work file's first commit normally holds a filled, distinctive Plan. A follow-up is proposed: stop following at a copy (`C`) entry.

## 4. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-11-29 | Owner in chat: "plan approved". Transcribed by the assistant for Bwalker01; commit `f2015bc`; material: plan; sha256:2a7dcb358ab0db15660f69117ebd72bc5f00bfa6dbc6fc458b9f8eb4f7f07f9a |
| VM-1 | Approved on merge of pull request #13 | 2026-11-29 | https://github.com/Bwalker01/Kanon/pull/13; a code owner's review is required to merge |

## 5. Cost

Window: `kanon usage --since a9f5839` (the plan commit), read 2026-11-29.

| Step | Output (main) | Output (subagents) | Cache writes | Cache reads | Estimated cost |
|---|---|---|---|---|---|
| Plan, P1, VM-1 build and R1 | 14,856 | 21,655 | 104,000 | 5,122,670 | not yet calculated (Claude Code has not updated its estimate) |
