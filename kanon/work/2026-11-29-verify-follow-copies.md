---
type: work
status: awaiting-approval
updated: 2026-11-29
---

# Verify Follow Copies

> **Summary:** `history_of` follows a new work file through Git's copy detection into an older, similar work file, so the
> plan-committed-alone rule can judge the new file on another file's history (M-5). The fix stops following at a copy entry.
> **Decision needed:** Bwalker01 approves or rejects this plan (Kritos passed it in round P1).

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`history_of`), tests in `tests/test_verify_merge.py` |
| Inputs | Known limit M-5 in `kanon/work/2026-11-29-verify-merge-history.md`, section 3 (Kritos probe, R1: `C087 a.md b.md`) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Observed | In a temporary repository (2026-11-29, Git 2.56.0), `b.md` copied from `a.md` with one line added gives `git log --follow --name-status -- b.md` entries `C099 a.md b.md`, then `a.md`'s own `M` and `A` commits. `-c diff.renames=true` gives the same output, and `git log` refuses `--no-find-copies`, so copy detection cannot be switched off by an option (probe; the repository was removed). |
| Cause | `history_of` reads `--name-only`, which hides the status letter, and keeps every commit `--follow` lists, including those of the copy source. |
| Fix | `history_of` reads `--name-status` and walks the log newest first. Each entry's path is the last tab-separated field of its status line, as now. At an entry whose status starts with `C`, it keeps that commit (the file's own first version, under its own path) and stops; older entries belong to the source file. Entries with `R` (rename), `A`, `M` and others are kept as now, so renames Git reports as `R` are still followed (C-1). |
| Merge reading | The `HEAD` plus `MERGE_HEAD` revisions added by verify-merge-history are kept unchanged. `--follow` tracks a single path at a time, so the entries after a copy entry belong to the source on every head (assessment). |
| Not changed | `_plan_committed_alone` and the rules (K-400); `merged_pull_requests`; the hooks. The `UNIQUE` padding in `tests/test_verify_merge.py` stays; the test of `history_of` against raw `git log --follow` (lines 99 to 100) assumes a history without a copy entry, which its fixture has (C-5). |
| Risk | A work file truly created by copying another work file is now judged on its own versions only. This is the intended result: its first filled-plan version must be committed alone like any other. No work file in `kanon/work/` has a `C` or `R` entry today, so `kanon verify` results here do not change (Kritos, P1). |
| Known limit | A rename that leaves a similar file at the old path in the same commit is reported by Git as `C100`, so the history before that rename is cut off; today's code follows it (Kritos probe, P1; C-1). Assessment: rare, since work files are not duplicated in place. |
| Branches | Plan branch `kanon/verify-follow-copies/plan`, cut from `kanon/verify-merge-history/plan` at d9471bf, since pull request #13 changes the same lines of `history_of` and is not yet merged. Once #13 merges, the pull request for this work shows only its own change. One item, `VF-1`, built on the plan branch. |
| Identity | Commits are made as `kanon-agent[bot]` through the environment in `.claude/settings.local.json`. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VF-1 built and reviewed by Kritos. 4. `kanon github pr`, `notes` and `ready`. 5. The owner merges, which approves the result. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| A short, template-like work file added next to a similar work file whose plan was committed alone, with its own plan and review then committed together, is reported by the loop check | Test in a temporary repository, failing on the current code; it first asserts that raw `git log --follow --name-status` shows a `C` entry for the file (C-3) |
| `history_of` for that file returns only its own versions, the first one being the commit that created it | Same test |
| During an unfinished merge, a work file copied on the other branch has only its own versions in `history_of` | Test in a temporary repository (C-2) |
| A work file renamed with `git mv` still has its versions before the rename | New test in a temporary repository; no rename test exists today (`grep` of `tests/`, 2026-11-29) |
| The existing tests pass, and `uv run kanon verify` passes | Output of `uv run pytest -q` and `uv run kanon verify` (C-4) |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| VF-1 | Stop at copies | `history_of` change and tests |

## 2. Questions

| Date | Question | Answer |
|---|---|---|

## 3. Review

| Round | Material | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (e6fb337) | Kritos (`kritos-reviewer` agent) | pass | None | Cause and fix confirmed by probes, including copy then rename and an unfinished merge. Non-blocking C-1 (a rename leaving a copy at the old path reads as `C100`; recorded as a known limit), C-2 (merge test), C-3 (assert the `C` entry in the test), C-4 (merged acceptance rows) and C-5 (`UNIQUE` padding and the raw-log test noted) applied to the plan. |

## 4. Decision

Pending.

## 5. Cost

Recorded when work starts.
