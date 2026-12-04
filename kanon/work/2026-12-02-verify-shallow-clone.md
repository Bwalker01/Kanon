---
type: work
status: complete
updated: 2026-12-04
---

# Verify Scoped to the Branch

> **Summary:** `kanon verify` checks every work file's history on each run, which is slow and fails in shallow cloud clones. It is changed to check
> only the work files the current branch changes or is named for; older work files count as verified when they merged (owner, 2026-12-02).
> **Decision needed:** None. The owner merged pull request #16 on 2026-12-04, which approves the result.

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/verify.py` (branch scope for work-file checks; the pre-commit hook's comment), `src/kanon/approve.py` (`check` keyword for known merges), `src/kanon/cli.py` (`kanon verify --all` and its help text), tests in `tests/test_verify.py`; a scope line in `kanon/decisions/013-recorded-approvals.md`; one finding bullet in `kanon/work/2026-11-25-cloud-session-parity.md` section 4 (P3, H-21) |
| Inputs | Handover from the cloud session of 2026-11-30 to 2026-12-02 (section 2); the owner's redirection of 2026-12-02 (section 2); `history_of` and `merged_pull_requests` (verify-merge-history); `.github/workflows/check.yml` (`fetch-depth: 0`) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Observed | In the cloud checkout of `main` at c57359e (shallow, 229 commits), `kanon verify` reported `kanon/work/2026-11-18-desk-and-atlas.md:93: [loop] the filled Plan was not committed on its own`; after `git fetch --unshallow origin` it passed (cloud session handover). Locally, a full run over the 20 work files takes about 11 seconds, and the pre-commit hook runs it on every commit (timed 2026-12-02). |
| Cause | `_verify` checks every file in `kanon/work/`, and for each runs `history_of` (`git log --follow` and a `git show` per version) and the merge-based approval check. A shallow boundary cuts the history of older work files: Kritos confirmed in a `--depth 2` clone through a `file://` URL that the first visible version is the boundary commit, already reviewed, and that `git log --merges` misses a merge beyond it (P1, H-2). |
| Scope | Work-file checks (`check_work_file`, `check_decision_needed`, `check_actions`, `check_approvals` and `check_document` for `kanon/work/`) run only for in-scope work files: those changed between the branch base and `HEAD`, those with staged or unstaged changes, untracked work files, and the work file named by the current branch. A branch `kanon/<topic>` or `kanon/<topic>/<anything>` names `kanon/work/*-<topic>.md`; other branch names and a detached `HEAD` name none (P3, H-22). Older work files count as verified when they merged (owner, 2026-12-02). |
| Branch base | `git merge-base HEAD origin/main`, or `main` when `origin/main` does not exist, on every branch including `main`, so commits on a local `main` not yet pushed are in scope (P3, H-17). During a merge, each merge head adds `git diff --name-only <base>...<head>` (P3, H-18). |
| No base | When no base is found and the clone is not shallow (an unborn `HEAD`, or a default branch other than `main`), every work file is checked, as with `--all` (P3, H-15). When the clone is shallow and no base is found, the run fails with one finding: `.git`, rule `history`, "the branch base is not in this clone; run git fetch --unshallow origin main:refs/remotes/origin/main", a command that works in a single-branch clone too (P3, H-16). It is added after accepted exceptions are applied, so no exception can cover it. |
| Older files edited | A work file that already had a filled Plan at the base passed the plan-committed-alone check when it merged, so that check counts as passed and its history before the base is not read. A pull request number already cited in an "Approved on merge" row at the base counts as merged, through a new `approve.check` keyword (P3, H-14). |
| Unchanged | Settings, topic uniqueness, writing checks of every other document and of instruction files, the merge-in-progress check (K-381) and the privacy check still cover the whole repository; none reads history. The rules themselves are unchanged. |
| Tests | `verify_with_exceptions(root)` stays callable with one argument, and the scope is a keyword (`all_files=False`). Existing rule tests that check committed work files on their default branch pass `all_files=True`, so they keep their strength; new tests cover the scope (P3, H-19). |
| Exceptions | Accepted exceptions whose path is out of scope are not reported as matching nothing; for in-scope paths the report is unchanged. An exception whose path no longer exists is reported whatever the scope (P3, H-20). |
| Full run | `kanon verify --all` checks every work file as now, for an owner who wants a full audit. Neither the hook nor `check.yml` uses it. |
| CI | `check.yml` checks out the pull request's merge ref with full history; the base is then `origin/main`, so the pull request's own work files are checked. |
| Risk | A rule change no longer fails older work files; this is the owner's choice. Removing an approver, for example, no longer flags older approvals; ADR-013 gains a line stating that its checks apply to in-scope work files (P3, H-21). A branch that edits an older work file brings it into scope, so its current text is still checked. |
| Shallow clones | Owner action A-1 of the previous design (an unshallow step in the cloud setup script) is dropped. A cloud session clones `main` and cuts its branch there (cloud session handover), so its base is in the clone; with "Older files edited", an edited older work file reads no history before the base (P3, H-14, H-16). The "No base" finding covers a clone without its base. |
| Record | The cloud session found that commit identity works there: `.claude/settings.local.json` exists and the session's `env` sets `kanon-agent[bot]`. This supersedes the earlier bullet under "Cloud Sessions and the App Identity" in `2026-11-25-cloud-session-parity.md` section 4, which was an assessment from `.gitignore`; how the file came to exist was not recorded, and cloud-agent-parity L-1 checks it directly (P1, H-10). One bullet stating this is added there. |
| Branches | Plan branch `kanon/verify-shallow-clone/plan`, cut from `main` at c57359e; the topic name is kept so the branch and file stay as they are. One item, `VS-1`, on `kanon/verify-shallow-clone/VS-1`. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. VS-1 built, reviewed by Kritos and merged into the plan branch. 4. `kanon github pr`, `notes` and `ready`. 5. The owner merges, which approves the result. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| On a branch, a work file the branch does not change is not checked, even when its history would fail the loop check | Test in a temporary repository |
| A work file changed on the branch, staged, unstaged, untracked, or named by the branch is checked | Tests, one per case |
| On `main` level with `origin/main` and with no uncommitted changes, no work file is checked; an unpushed commit on `main` that changes a work file brings it into scope | Tests (P3, H-17) |
| During a merge, a work file changed only on the merge head's side is checked | Test |
| In a shallow clone (`--depth` through a `file://` URL) whose boundary cuts an older work file's history, verify on a new branch passes, including when the branch edits that file; with the base hidden, it reports the single `history` finding | Tests, failing on the current code (P3, H-14) |
| With no base in a clone that is not shallow (unborn `HEAD`; default branch `master`), every work file is checked | Tests (P3, H-15) |
| An exception whose path no longer exists is reported on any branch | Test (P3, H-20) |
| An accepted exception for an out-of-scope work file is not reported as matching nothing; an unused exception for an in-scope one still is | Test |
| `kanon verify --all` reports what verify reports today | Test |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| VS-1 | Branch-scoped verify | Scope and base functions, `_verify` changes, `--all`, tests, the record bullet |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-12-02 | How should a shallow clone be handled: a `kanon verify` change plus the setup script, the setup script only, or neither for now? | Raised by the cloud session with the first as recommendation and default; the owner passed the handover on with "use this handover summary from a remote session to continue its work". |
| 2026-12-02 | Should shallow clones be fixed, or should verify check less? | Owner: "instead of fixing the shallow clone, have the verify check only work files that pertain to or have been changed by the current branch. old work files can presume to be verified whenever it was they were made." |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Open the draft pull request. The plan branch `kanon/verify-shallow-clone/plan` is pushed (owner's permission, 2026-12-04), but `kanon github pr` could not sign in as the App from the cloud session (the proxy rejected the App's token). On GitHub, open a draft pull request from `kanon/verify-shallow-clone/plan` into `main`, or run `kanon github pr verify-shallow-clone` on your own computer with that branch checked out. Confirmed when the pull request exists. | Bwalker01 | | yes |

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (c65191a) | Kritos (`kritos-reviewer` agent) | correct | H-1 | H-1: the cloud-agent-parity script is stated as a requirement on that plan's A-2, with its path. Non-blocking H-2 (cause tested), H-3 (the `history` finding cannot be excepted), H-4 (no unused-exception findings in a shallow clone), H-5 (`merge_history` keyword; wording), H-6 (tests that nothing else is skipped), H-7 (`file://` clone), H-8 (limits), H-9 (setup line in the repository folder, non-fatal) and H-10 (record supersedes the earlier assessment) applied. |
| P2 | P1 fixes (edd3643) | Kritos (`kritos-reviewer` agent) | pass | None | Non-blocking H-11 (`is_shallow` called once and passed into `_verify`), H-12 (False outside Git) and H-13 (A-1 may be done once the plan is approved) applied. |
| P3 | Redirected plan (c1fa9a7) | Kritos (`kritos-reviewer` agent) | correct | H-14 to H-16 | Round limit reached. H-14: an edited older work file passes the plan-alone check if its Plan was filled at the base, and pull requests cited at the base count as merged. H-15: no base without a shallow clone checks every work file. H-16: the finding names `git fetch --unshallow origin main:refs/remotes/origin/main`. Non-blocking H-17 (merge-base on every branch), H-18 (merge range), H-19 (`all_files` keyword for rule tests), H-20 (missing-path exceptions), H-21 (hook text, help, ADR-013 line), H-22 (branch name mapping) and H-23 (Actions section kept) applied. These fixes were not independently reviewed: owner decides between approving the plan and a round P4.. Owner reviewed 2026-12-04 |
| R1 | VS-1 (ff221a6) | Kritos (`kritos-reviewer` agent) | correct | B-1 | 731 passed; every acceptance row met; mutation runs pin each part of the logic. B-1: with no `origin/main` the base is on local `main`, which has not merged (on `main` itself it is `HEAD`), so the base-text shortcuts (plan-alone skip, cited merges) applied to unmerged commits; they now apply only to a base on `origin/main`, with two tests that fail on ff221a6 (3260924). Non-blocking B-2 (redundant `--cached` diff removed) and B-4 (record bullet states what was observed) applied. B-3: a work file renamed on the branch reads its full history, so in a shallow clone that cuts it the H-14 protection does not apply; recorded as a limit. B-5: VS-1 was built on the cloud session's branch `ccr-238dbd3d-hn2b9p`, the only branch it may push, not on `kanon/verify-shallow-clone/VS-1`; scope is unaffected, since both changed work files changed since the base c57359e. B-6: most new tests fail on the old code first through the missing keyword; noted. |
| R2 | R1 fixes (3260924, f6c5354) | Kritos (`kritos-reviewer` agent) | pass | None | 733 passed; B-1 closed in every case probed (detached `HEAD`, unpushed commits on `main`, branches from a local `main`); the two new tests fail on ff221a6 on their assertions. Non-blocking B-7 (a local branch named `origin/main` stood in for the remote; `base_ref` now names `refs/remotes/origin/main`, with a test), B-8 (R1 row reworded), B-9 (rename limit stated beside `at_base` in `verify.py`) and B-10 (record bullet cites `src/kanon/sync.py`) applied in f543d98 and this record; 734 passed. The B-7 change was not independently reviewed. |

- Between rounds P2 and P3, the owner redirected the design (section 2): verify is scoped to the branch, A-1 is dropped, and H-1 and H-3 to H-9, H-11 and H-13 no longer apply; H-10 (record) and the `file://` method (H-7) carry over.

### Limits Found at the Pull Request (2026-12-04)

- Opened by hand: the App could not sign in from the cloud session, so the owner opened pull request #16 on GitHub. GitHub does not let a pull request's author approve it, so when the owner opens one by hand, the code-owner review cannot come from them (owner, 2026-12-04). Only a pull request the App opens leaves the owner free to approve it.
- Commit identity: the cloud session committed as `kanon-agent[bot]` without a signature, so GitHub shows those commits as Unverified, and the environment's stop hook asked for them to be re-authored as Claude and pushed. They were left as they were, since a rebase would change the commits that the plan and VS-1 approvals record (`70e6083`, `7aa72a4`) (owner, 2026-12-04).

## 5. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-12-04 | Owner in chat: "I approve.". Transcribed by the assistant for Bwalker01; commit `70e6083`; material: plan; sha256:e523d34ce4b4aea74a29e85f73e86866d52383f409e2ee3890709336f92c7860 |
| VS-1 | Approved | 2026-12-04 | Owner in chat: "1. accepted.". Transcribed by the assistant for Bwalker01; commit `7aa72a4`; material: item VS-1; sha256:e92df7a7318701a7129ed6c1788718578e585bcfc0172c1725249ee5d08e3ba9 |
| VS-1 | Approved on merge of pull request #16 | 2026-12-04 | https://github.com/Bwalker01/Kanon/pull/16; opened and merged by the owner on GitHub (A-1) |

## 6. Cost

Window: `kanon usage --since 269529b` (the restored plan commit), read 2026-12-04, covering the build and rounds R1 and R2 in the cloud session of 2026-12-04. Main session: 33,272 output tokens, 5,556,606 cache reads; subagents: 25,155 output tokens, 853,524 cache reads. No cost estimate was available in the logs. Rounds P1 to P3 ran in the earlier cloud session and were not measured.
