---
type: work
status: planning
updated: 2026-12-04
---

# Verify Skipped Exceptions

> **Summary:** Since verify-shallow-clone, a branch that edits an older work file skips its plan-alone check, so an accepted exception for that check is reported as unused and `kanon verify` fails (O-1). The fix stops reporting it.
> **Decision needed:** Approve the plan (`kanon approve verify-skipped-exceptions --plan` or a reply).

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`_verify` records the work files whose plan-alone check was skipped; `verify_with_exceptions` and `_exception_checked` use that set); tests in `tests/test_verify_scope.py` |
| Inputs | Observed failure on branch `kanon/merged-work-cleanup`, 2026-12-04: editing `kanon/work/2026-11-16-phase-1-plan.md` gave `exception for kanon/work/2026-11-16-phase-1-plan.md (loop) matches nothing; remove it`; `kanon verify --all` passed. Report "State of Kanon", O-1. |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Cause | `_verify` passes `history=None` when the work file's Plan was filled at a base on `origin/main` (verify-shallow-clone, H-14), so `check_work_file` never produces the plan-alone finding. An accepted exception that covers that finding then matches nothing, and `_exception_checked` reports it because the file is in scope. |
| Change | `_verify` returns, with the scope, the set of work files whose plan-alone check was skipped. An unused exception is not reported when its path is in that set, its rule is `loop`, and its `contains` text occurs in the plan-alone message. The message becomes a module constant so the match cannot drift. |
| Unchanged | Every other unused exception is still reported, including other `loop` exceptions for the same file (round limits, Creator and Reviewer) and exceptions whose path no longer exists. `kanon verify --all` reads full history and still uses the exception. No rule changes. |
| Not covered | The cited-merges shortcut (`known=`) can also suppress an approval finding; no accepted exception covers one today, so it is recorded as a limit only. |
| Branches | Plan branch `kanon/verify-skipped-exceptions/plan` from `main` at b934a18. One item, `VE-1`. The cloud session may push this branch only with the owner's permission, and the App cannot sign in here (L-005), so the owner opens the pull request. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VE-1 built and reviewed by Kritos. 4. Branch pushed; the owner opens and merges the pull request. 5. The held group C record (stash on `kanon/phase-1-group-c`) is committed on a branch from the new `main`. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| On a branch from `origin/main` that edits an older work file with an accepted plan-alone exception, `kanon verify` reports nothing for that exception | Test that fails on the current code |
| On the same branch, an unused `loop` exception for that file whose text does not match the plan-alone message is still reported | Test |
| `kanon verify --all` on that branch still applies the exception (listed as covered) | Test |
| The held group C record commits on a branch from `main` with the fix | `kanon verify` output at commit |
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

Not yet reviewed.

## 4. Decision

Pending.

## 5. Cost

Recorded when work starts.
