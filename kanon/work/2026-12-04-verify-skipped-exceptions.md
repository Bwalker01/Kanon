---
type: work
status: complete
updated: 2026-12-07
---

# Verify Skipped Exceptions

> **Summary:** Since verify-shallow-clone, a branch that edits an older work file skips its plan-alone check, so an accepted exception for that check is reported as unused and `kanon verify` fails. The fix stops reporting it.
> **Decision needed:** None. The owner merged pull request #18 on 2026-12-07, which approves the result.

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`_verify` records the work files whose plan-alone check was skipped; `verify_with_exceptions` and `_exception_checked` use that set); tests in `tests/test_verify_scope.py` |
| Inputs | Observed failure on branch `kanon/merged-work-cleanup`, 2026-12-04: editing `kanon/work/2026-11-16-phase-1-plan.md` gave `exception for kanon/work/2026-11-16-phase-1-plan.md (loop) matches nothing; remove it`; `kanon verify --all` passed. |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Cause | `_verify` passes `history=None` when the work file's Plan was filled at a base on `origin/main` (verify-shallow-clone, H-14), so `check_work_file` never produces the plan-alone finding. An accepted exception that covers that finding then matches nothing, and `_exception_checked` reports it because the file is in scope. |
| Change | `_verify` returns, with the scope, the set of work files whose plan-alone check was skipped: those where `history` is None because of the base shortcut and whose Review, in the current text, is not the placeholder (E-7), so the check would otherwise have run (P1, E-1). An unused exception is not reported when its path is in that set, its rule is `loop`, and its `contains` text occurs in the plan-alone message under the same case-insensitive rule as `AcceptedException.covers`, by building that finding and calling `covers` (E-2). The message becomes a module constant so the match cannot drift. |
| Alternatives | Rejected (E-3): not taking the shortcut when an exception names the file, or treating the skipped check as passed only when no exception covers it. Both read the full history again, which brings back the shallow-boundary cut that verify-shallow-clone removed and its cost. The chosen change is safe because the plan-alone result is fixed by history that already merged. |
| Unchanged | Every other unused exception is still reported, including other `loop` exceptions for the same file (round limits, Creator and Reviewer) and exceptions whose path no longer exists. `kanon verify --all` reads full history and still uses the exception. No rule changes. |
| Not covered | The cited-merges shortcut (`known=`) can also suppress an approval finding, and an approval exception would then be reported as "matches nothing" in the same way; no accepted exception covers an approval finding today (`kanon.toml` holds two `loop` exceptions), so it is recorded as a limit only (E-6). |
| Branches | Plan branch `kanon/verify-skipped-exceptions/plan` from `main` at b934a18. One item, `VE-1`. The cloud session may push this branch only with the owner's permission, and the App cannot sign in here (L-005), so the owner opens the pull request. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VE-1 built and reviewed by Kritos. 4. Branch pushed; the owner opens and merges the pull request. 5. After the merge, outside VE-1: the held group C record (stash on `kanon/phase-1-group-c`) is committed on a branch from the new `main`, confirmed by `kanon verify` at that commit (E-5). |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| On a branch from `origin/main` that edits an older reviewed work file (Review filled at the base, as `REVIEWED` in the tests) with an accepted plan-alone exception, `kanon verify` reports nothing for that exception | Test that fails on the current code |
| On the same branch, an unused `loop` exception for that file whose text does not match the plan-alone message is still reported | Test |
| An unused plan-alone exception for an in-scope file whose Review is still the placeholder is still reported | Existing `test_an_unused_exception_for_an_in_scope_work_file_is_reported` passes unchanged (E-1) |
| `kanon verify --all` on that branch still applies the exception (listed as covered) | Test |
| `uv run pytest -q`, `uv run kanon verify` and `uv run kanon verify --all` pass | Command output |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| VE-1 | Skipped-check exceptions | `_verify` and exception changes, constant, tests |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-04 | How should the blocked group C record be handled? | Owner: "fix the verify bug and then commit the group c approvals". |

## 3. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (04601eb) | Kritos (`kritos-reviewer` agent) | correct | E-1 | Cause reproduced in a probe worktree (removed afterwards by the assistant, since the guard blocks the reviewer's removals). E-1: the skipped set holds only files whose Review is filled, with an acceptance row for the existing in-scope test. Non-blocking E-2 (case-insensitive match through `covers`), E-3 (alternatives recorded), E-4 (uncommitted source dropped), E-5 (group C commit moved to the Sequence) and E-6 (limit symptom stated) applied. |
| P2 | P1 fixes (b9d0ffb) | Kritos (`kritos-reviewer` agent) | pass | None | E-1 closed; E-2 to E-6 applied accurately. Non-blocking E-7 (Review read from the current text) and E-8 (acceptance row 1 names a reviewed file) applied. |
| R1 | VE-1 (367ae6f) | Kritos (`kritos-reviewer` agent) | pass | None | 737 passed; every acceptance row met; both behavioural tests fail on 367ae6f^. Non-blocking E-9 and E-10 recorded as limits in 1.1; E-11 (type hint) fixed. The reviewer's probe clone and scratchpad folders were removed by the assistant. |

- Limits found in review R1: a stale plan-alone exception for a skipped file, including one added on the branch, is caught only by `kanon verify --all`, which CI does not run (E-9); a `loop` exception whose text also occurs in the plan-alone message, such as "and review", is hidden on a skipped file too (E-10).

## 4. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-12-04 | Owner in chat: "approve verify-skipped-exceptions". Transcribed by the assistant for Bwalker01; commit `94277fe`; material: plan; sha256:8817e760983954fea78f78e2e238286ae9ba88bcd0609bbd29b7d783b65bd47f |

## 5. Cost

Window: `kanon usage --since 04601eb` (the plan commit), read 2026-12-04: main session 12,240 output tokens and 5,910,141 cache reads; subagents 20,858 output tokens and 667,538 cache reads; Claude Code's estimate, incomplete, $1.63 (API-equivalent). The window also holds the cleanup and report work of the same session (assessment), so this is an upper bound.
