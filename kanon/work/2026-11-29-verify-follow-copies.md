---
type: work
status: complete
updated: 2026-12-04
---

# Verify Follow Copies

> **Summary:** Two `kanon verify` fixes. `history_of` stops following a work file at a copy entry, so it is judged on its own
> history (M-5); the instruction-file scan skips paths Git ignores under `.claude/`, such as worktrees (added by the owner).
> **Decision needed:** None. The owner merged pull request #14, which approves the result; closed 2026-12-04.

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (`history_of`, the instruction-file scan in `_verify`), tests in `tests/test_verify_merge.py` and `tests/test_verify.py` |
| Inputs | Known limit M-5 in `kanon/work/2026-11-29-verify-merge-history.md`, section 3 (Kritos probe, R1: `C087 a.md b.md`); the refused merge commit on `kanon/cloud-session-parity/plan` on 2026-11-29 (section 2) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design: Copies (VF-1)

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
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VF-1 and VF-2 built and reviewed by Kritos. 4. `kanon github pr`, `notes` and `ready`. 5. The owner merges, which approves the result. 6. The parent session retries the merge into `kanon/cloud-session-parity/plan`. |

### 1.2 Design: Ignored Instruction Files (VF-2)

| Part | Choice |
|---|---|
| Observed | In the main checkout, `kanon verify` reported 51 `[writing]` findings from `.claude/worktrees/clever-taussig-f5b779/`, a full copy of the repository ignored through `.git/info/exclude`; its two copies of `conduct-and-writing.md` list the banned phrases. The pre-commit hook then refused a merge commit on `kanon/cloud-session-parity/plan` (parent session, 2026-11-29). |
| Cause | `_verify` checks `sorted((root / ".claude").rglob("*.md"))`, every Markdown file under `.claude/`, whether Git tracks it or not. |
| Prune | The walk over `.claude/` skips every folder that holds its own `.git` file or folder (a worktree or nested clone), before any file is read. This covers worktrees that no ignore file lists and avoids walking their `.venv` folders (C-8, C-11; subject to the owner's answer in section 2). |
| Fix | The remaining `.claude/` candidates, as `root`-relative POSIX paths, are passed to `git check-ignore --stdin -z` with `encoding="utf-8"`; the output is split on NUL and compared as strings (C-6). The paths it reports are dropped, unless the path is in `GENERATED` (`src/kanon/sync.py`), which keeps today's handling: checked unless it carries the generated marker. `git check-ignore` reports `.claude/worktrees/<name>/...` through the `.claude/worktrees/` exclude line (probe in the main checkout, 2026-11-29). The two root instruction files are unchanged. |
| No Git | If `git check-ignore` fails (exit status above 1, for example 128 outside a repository), nothing is dropped, so the scan is as today. A missing `git` binary raises `FileNotFoundError`, as `git ls-files` at line 477 already does; unchanged behaviour (C-7). |
| Risk | A hand-written `.claude/` file ignored through `.gitignore`, `.git/info/exclude` or the person's global `core.excludesFile` is no longer checked; a global ignore of `.claude/` would stop every untracked hand-written agent and skill file being checked (C-9). This is the intended result: an ignored file is not part of the project's record. Tracked files are never reported by `git check-ignore`, so they stay checked (Kritos probe, P2). |

### 1.3 Acceptance

| Check | Confirmed by |
|---|---|
| A short, template-like work file added next to a similar work file whose plan was committed alone, with its own plan and review then committed together, is reported by the loop check | Test in a temporary repository, failing on the current code; it first asserts that raw `git log --follow --name-status` shows a `C` entry for the file (C-3) |
| `history_of` for that file returns only its own versions, the first one being the commit that created it | Same test |
| During an unfinished merge, a work file copied on the other branch has only its own versions in `history_of` | Test in a temporary repository (C-2) |
| A work file renamed with `git mv` still has its versions before the rename | New test in a temporary repository; no rename test exists today (`grep` of `tests/`, 2026-11-29) |
| An ignored `.claude/worktrees/<name>/` folder holding a Markdown file with a banned phrase produces no `[writing]` finding, and a tracked `.claude/` file with one still does | Test in a temporary repository, failing on the current code (VF-2) |
| A file in `GENERATED` without the generated marker is still checked when Git ignores it | Test in a temporary repository (VF-2) |
| A Markdown file ignored through `.git/info/exclude` produces no finding; a tracked file inside an ignored folder still does | Test in a temporary repository (C-10) |
| In a folder without Git, a `.claude/` file with a banned phrase is still reported | Test in `tmp_path` (C-10) |
| A folder under `.claude/` holding a `.git` file, not listed in any ignore file, produces no finding | Test in a temporary repository (C-8) |
| The existing tests pass, and `uv run kanon verify` passes | Output of `uv run pytest -q` and `uv run kanon verify` (C-4) |

### 1.4 Work Items

| ID | Item | Delivers |
|---|---|---|
| VF-1 | Stop at copies | `history_of` change and tests |
| VF-2 | Skip ignored instruction files | Scan change in `_verify` and tests |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-29 | The pre-commit hook refused a merge commit on `kanon/cloud-session-parity/plan` because `kanon verify` scans ignored worktrees under `.claude/`. Where should the fix go? (asked in the parent session) | Owner: "Add to the copy-detection work". Relayed by the parent session; added as VF-2. |
| 2026-11-29 | Kritos (P2, C-8): ignore rules alone miss a worktree that no ignore file lists. Should the scan also skip any folder under `.claude/` holding its own `.git` entry? Options: prune (recommended), or record as a known limit. Default: prune. | Owner: "approved." for the plan as written, which includes pruning; the default (prune) applies. |

## 3. Review

| Round | Material | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (e6fb337) | Kritos (`kritos-reviewer` agent) | pass | None | Cause and fix confirmed by probes, including copy then rename and an unfinished merge. Non-blocking C-1 (a rename leaving a copy at the old path reads as `C100`; recorded as a known limit), C-2 (merge test), C-3 (assert the `C` entry in the test), C-4 (merged acceptance rows) and C-5 (`UNIQUE` padding and the raw-log test noted) applied to the plan. |
| P2 | Plan revision (3d86d38) | Kritos (`kritos-reviewer` agent) | pass | None | VF-2 cause and fix confirmed by probes (`check-ignore` exit codes, nested repository, tracked files in ignored folders). Non-blocking C-6 (`-z`, UTF-8), C-7 (missing `git` unchanged), C-9 (global excludes named), C-10 (more tests) applied; C-8 and C-11 (prune nested checkouts) applied subject to the owner's answer (section 2). |
| R1 | VF-1 and VF-2 (9ae9330) | Kritos (`kritos-reviewer` agent) | pass | None | Acceptance rows met; with the old `verify.py` four new tests fail. Non-blocking D-1 (the merge copy test also passed on the old code; the copy source moved onto the side branch), D-2 (`.MD` files), D-3 (a path deleted and later recreated as a copy loses its earlier history; recorded as a known limit in the `history_of` docstring and here, outside the approved plan) and D-4 (type hint) applied in cf9ece4. |
| R2 | R1 fixes (cf9ece4) | Kritos (`kritos-reviewer` agent) | pass | None | D-1 to D-4 confirmed; the revised merge test fails on the old code. Non-blocking D-5 (comment wording) and D-6 (record R1, R2 and D-3 here) applied. |

## 4. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-11-29 | Owner in chat: "approved.". Transcribed by the assistant for Bwalker01; commit `1d964df` plus uncommitted changes; material: plan; sha256:99cd76e3b423752cf10480bf0dd228f18c7c54f16c9f7b3818c36bb75d6ad427 |
| Result | Approved on merge of pull request #14 | 2026-11-29 | https://github.com/Bwalker01/Kanon/pull/14; a code owner's review is required to merge |

## 5. Cost

Window: `kanon usage --since e6fb337` (the plan commit), read 2026-11-29.

| Step | Output (main) | Output (subagents) | Cache writes | Cache reads | Estimated cost |
|---|---|---|---|---|---|
| Plan, P1, P2, VF-1, VF-2, R1 and R2 | 29,102 | 34,543 | 290,991 | 5,329,533 | $2.56 so far (Claude Code estimate, incomplete) |
