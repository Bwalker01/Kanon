---
type: work
status: awaiting-approval
updated: 2026-12-07
---

# Verify Keeps Exceptions for Skipped Checks

> **Summary:** On a branch, `kanon verify` skips the plan-alone check for a work file whose Plan was filled at the base, then reports that check's exception as unused (O-1). It is changed to report an exception only when its check ran.
> **Decision needed:** Approve the plan and VE-1, which Kritos passed in round 1; then restore the Phase 1 exception (A-1).

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (unused-exception report), tests in `tests/test_verify_scope.py` |
| Inputs | O-1 in the State of Kanon report (2026-12-07); `verify.py:583-584` (VS-1 shortcut); A-6 of `2026-11-16-phase-1-plan.md` |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Observed | On branch `ccr-78fbf00e-4ripg4`, `kanon verify` reported the Phase 1 `loop` exception as "matches nothing"; after the owner removed it (2f162b0), `kanon verify --all` fails on `2026-11-16-phase-1-plan.md` with "the filled Plan was not committed on its own" (this session). |
| Cause | `_verify` passes `history=None` when the Plan was filled at the base, so `check_work_file` never runs the plan-alone check; `verify_with_exceptions` then reports every unused exception for an in-scope path, including one whose check did not run. |
| Change | `_verify` records, per work file, the messages of checks it skipped. An unused exception is not reported when its rule is `loop` and its `contains` text occurs in a skipped check's message for that path. Every other unused exception is reported as now. Only the VS-1 shortcut is recorded as a skip; an exception for a check that did not run because the Review is still a placeholder is still reported (E-1). |
| Existing test | `test_an_unused_exception_for_an_in_scope_work_file_is_reported` uses the plan-alone text on a file whose Plan was filled at the base, so after the change its exception would no longer be reported (E-1: that file's Review is a placeholder, so the check would not have run there in any case). Its exception changes to the text of a `loop` check that still runs ("Creator and Reviewer must be different"), so it keeps testing that genuinely unused exceptions are reported. |
| Unchanged | `--all`, the scope rules, the checks themselves and the report for an exception whose path is gone. |
| Restoring | Once merged, the owner restores the Phase 1 exception in `kanon/kanon.toml` (A-1), since the assistant may not edit that file. |
| Branch | `ccr-78fbf00e-4ripg4`, the session's branch, alongside the Phase 1 records. One item, VE-1. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| On a branch that edits a work file whose Plan was filled at the base, an exception for its plan-alone check is not reported as unused | New test; fails on the current code |
| With `--all`, the same exception covers the plan-alone finding and nothing is reported | New test |
| An unused exception for a check that ran on an in-scope file is still reported | Revised existing test |
| `uv run --frozen pytest -q` and `uv run kanon verify` pass; after A-1, `uv run kanon verify --all` passes | Command output |

### 1.3 Work Items

| ID | Item | Acceptance |
|---|---|---|
| VE-1 | Skipped checks keep their exceptions | 1.2 |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-07 | Fix O-1 before the Phase 1 sign-off, or after? | "fix O1 now so that Kanon is in a good working state as we round out phase 1" (owner) |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Restore the Phase 1 `loop` exception in `kanon/kanon.toml` once VE-1 is in | Bwalker01 | | no |

### A-1: Restore the Phase 1 Exception

1. In `kanon/kanon.toml` on `ccr-78fbf00e-4ripg4`, add back the block removed in 2f162b0, after the Phase 0 block: `[[verify.exceptions]]`, `path = "kanon/work/2026-11-16-phase-1-plan.md"`, `rule = "loop"`, `contains = "not committed on its own"` and its original `reason` line.
2. Commit and push it, then tell the assistant.
3. Confirm: `uv run kanon verify` and `uv run kanon verify --all` both print `all checks passed`.

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| 1 | Plan (ed47154) and VE-1 (2639499) | Kritos (`kritos-reviewer` agent) | pass | None | The new test fails on the code before VE-1; 736 tests pass. Non-blocking E-1 (only the VS-1 skip is recorded; wording corrected), E-2 (a shared `contains` text is held back; noted in the docstring) and E-3 (`--frozen` in 1.2) applied after the round |

## 5. Decision

Pending.

## 6. Cost

Recorded when work starts.

| Step | Output (main) | Output (subagents) | Cache writes | Cache reads | Estimated cost |
|---|---|---|---|---|---|
| Plan, VE-1 and review round 1 | 7,490 | 5,311 | 45,804 | 3,562,029 | not yet calculated (Claude Code has not updated its estimate) |
