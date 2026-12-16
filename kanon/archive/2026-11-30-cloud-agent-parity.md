---
type: archive
status: superseded
updated: 2026-12-07
---

# Cloud Agent Parity

> **Summary:** Cloud sessions get Kanon's full agent setup through `kanon sync` in the cloud setup script, and the Kanon App acts from
> repository workflows started by two branch signals (plan created, ready), so no session holds the App key and ordinary pushes start no run.
> **Decision needed:** None. Plan approved by Bwalker01 on 2026-11-30.
> **Archived 2026-12-07.** Superseded by `kanon/work/2026-12-07-inter-phase-roadmap.md` (owner, Q-9, 2026-12-07); input to Phase 5. Copied from `kanon/cloud-agent-parity/CA-1` at `d462a7d`, which holds CA-1 code built but never reviewed (see Hand-off), kept by the tag `archive/cloud-agent-parity-CA-1` (A-1 of that work file). The ADR-017 named below was never written; the number now belongs to `017-co-worker-purpose.md`.

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/github.py`, `src/kanon/cli.py`, `src/kanon/sync.py` and `src/kanon/guard.py` changes; `.github/workflows/kanon-request.yml` and `kanon-worker.yml` with templates; `kanon init` changes; ADR-017; rule 14 and Metis wording; README; tests |
| Inputs | The owner's requests (section 2); CP-1 and the step 6 result of `2026-11-25-cloud-session-parity.md` (the cloud proxy refuses the App's sign-in); the `.gitignore` Kanon block; `.github/workflows/check.yml` and `review-to-draft.yml`; ADR-007, ADR-014, ADR-015 and ADR-016 (pull request #15); Kritos round P1 (section 4) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Gap: generated files | Every file `kanon sync` writes is git-ignored (`.gitignore` Kanon block): the Kanon and person rules, the four skills, the Kritos agent, the guard hook and `.claude/settings.local.json` (guard hook, deny rules, commit identity). A cloud checkout has none of them (Kritos P1: none is tracked). |
| Gap: GitHub mode | The cloud proxy refuses the App's sign-in (`2026-11-25-cloud-session-parity.md`, step 6 result), so cloud sessions cannot open, update or ready pull requests. |
| Cloud setup | The "Kanon" environment's setup script runs `kanon sync` in the checkout after the editable install, and the environment sets `KANON_PROFILE` (level and GitHub name; nothing secret), which `profile.load` reads first (A-2). Commits are then authored `kanon-agent[bot]` through the synced `env`, as locally. |
| Signals | Agents start GitHub work only by creating branches, which cloud sessions may push without asking (CP-1 (e)). Creating `kanon/<work>/plan` asks for a draft pull request. Creating `kanon/<work>/ready`, at the plan branch's head, asks for finalising. Ordinary pushes match no trigger, so they start no run. |
| Request workflow | `kanon-request.yml` runs `on: create`, which has no branch filter, with `permissions: {}`. Its only job runs when the ref matches one of the two signals and the repository is not a fork (P1, G-7), and otherwise is skipped, which uses no runner time (assessment from GitHub's documentation). It holds no secrets, checks nothing out and runs no repository code. Its filters reduce noise only; they are not a security boundary, since a branch can carry an edited copy (P2, G-17). |
| Worker: trigger gate | `kanon-worker.yml` runs `on: workflow_run` of the request workflow. GitHub runs `workflow_run` workflows from the default branch (assessment from GitHub's documentation), so the worker's definition comes from `main`. Because `workflow_run` matches the triggering workflow by name and a branch or fork pull request could reuse that name, the worker trusts nothing from its trigger (P2, G-17): its job runs only when `workflow_run.event` is `create`, the conclusion is `success`, `head_repository.full_name` equals `github.repository` and `head_branch` starts with `kanon/`. |
| Worker: input checks | Event values reach scripts only through `env:`, never `${{ }}` inside `run:`. Every branch name the worker uses, from the trigger or from its own listing, must match `^kanon/[a-z0-9-]+/(plan|ready)$`, and every SHA `^[0-9a-f]{40}$`; anything else is logged and skipped (P3, G-36). |
| Worker: secrets and permissions | The job uses the Environment `kanon-app`, restricted to `main`, which holds `KANON_APP_KEY` (A-1), and `GITHUB_TOKEN` permissions `contents: read` only. |
| Worker: data from the branch | The worker checks out `main` with full history and `persist-credentials: false` (P1, G-5; P3, G-32) and installs Kanon from that checkout. Every setting (`app_id`, `app_slug`, `bot_user_id`, `mode`) is read from the `main` checkout. It fetches the signalled branches with the App token's header, as `push` does, and reads only the work file's text with `git show <sha>:<path>`; no code, test, build or configuration from a branch is run or read (P1, G-6; P2, G-17, G-24). |
| Worker: concurrency | One global `concurrency` group without cancelling runs one worker at a time. GitHub replaces an older pending run with a newer one (assessment; P2, G-22), so every worker run, whatever triggered it, ends with the `ready` sweep below, and a dropped run's signal is handled by the next run (P3, G-31). Plan branches are not swept, so pull requests the owner closed are not reopened. |
| Worker: plan created | `kanon github worker create <branch> <sha>` exits successfully, doing nothing, unless `main`'s `kanon.toml` has `mode = "workflow"` (P2, G-19). Otherwise it signs in as the App (Actions has no agent proxy), opens a draft pull request from the plan branch if none is open, and then runs the `ready` sweep. It makes no commit itself. |
| Worker: ready sweep | `kanon github worker ready` applies the same mode gate, lists every `kanon/*/ready` branch and handles each: if the plan branch head is not the `ready` branch's SHA (a stale signal; P1, G-4), it logs that and goes on; otherwise it opens the pull request if none is open (P2, G-30) and finalises it. |
| Worker: record commit | When the work file has no "Approved on merge of pull request #N" row yet, the worker builds that record commit with Git plumbing in the `main` checkout: a temporary `GIT_INDEX_FILE` outside the checkout, `hash-object`, `commit-tree` on top of the signalled SHA with the author and committer from `commit_identity(root)` of `main`, then `git update-ref refs/heads/kanon/<work>/plan <new> <sha>`, so that `github.push` can push the local branch as the App. A non-forced push rejected because a session pushed meanwhile is the failure path. When the row exists (after a change request or a partial earlier run), no commit is made (P3, G-32, G-34). |
| Worker: finalise | The worker updates the description (`describe`, against `origin/main`; P1, G-5), posts the latest Review rounds of the work file as a comment-only review (the notes, ADR-007) and marks the pull request ready. On the first ready, the record commit is the pull request's last commit, authored and pushed by the App; after a change request the record row already exists, so the last commit is the session's (P2, G-23), which is harmless while `require_last_push_approval` is false. |
| Worker: cleanup | Every handled `ready` branch is deleted in every outcome, success, stale or failure, with the reason logged (P2, G-18). The exception is a failed sign-in, when the worker has no token that can delete; the L-2 outcome row covers it (P3, G-35). |
| CI | Events made with the App's token start other workflows, unlike `GITHUB_TOKEN` (assessment from GitHub's documentation), so marking ready starts `check.yml` once, on the record commit's SHA, with its existing matrix and check names; lifecycle A-1 (required checks) then applies unchanged (P1, G-1). |
| Sessions before signalling | A session runs `git pull --ff-only` on the plan branch before every ready signal, to take any record commit (rule 14 and Metis wording; P1, G-4; P3, G-35). In workflow mode the plan branch may be pushed at any time, which opens the draft early (P2, G-30). |
| Identity | Commit author and committer come from the committing session (`kanon-agent[bot]` through the synced `env`), so commits never pass through a workflow. Cloud pushes go through the harness with the owner's connection, so GitHub shows the owner as pusher of intermediate commits (P1, G-15); the ruleset's `require_last_push_approval` is false. On the first ready the last commit is the App's; after a change request it is the session's (P3, G-38). |
| Workflow files | The App has no `workflows` permission (`PERMISSIONS` in `github.py`), so it cannot push workflow changes; GitHub refuses them (assessment). Workflow files change only through the owner: the owner pushes this plan branch (A-3), and later changes go through the owner's push. Agents are refused edits to `.github/workflows/` by deny rules for `Edit` and `Write` and by a guard rule for `Bash` (a speed bump: the guard reads command text only; P1, G-6). These rules are added last (CA-2), after the workflow files are final. |
| Mode | `[github] mode = "workflow"` in `kanon.toml`, set by the owner (A-4), turns the worker on and makes `kanon github pr`, `notes` and `ready` print that the workflows do this. App mode stays the default and is unchanged; in App mode the worker does nothing, so it never races `kanon github pr` (P2, G-19). `kanon github pr`, `notes` and `ready` read `mode` from `origin/main` after a fetch, so a plan branch cut before the switch also sees workflow mode (P3, G-37). README states that the worker needs `app_id`, `app_slug` and `bot_user_id` under `[github]` on `main`. `kanon init` writes the workflows only when asked (`kanon init --workflows`), and README states that A-1 comes before the workflows reach `main`, since a reference to a missing Environment creates it without the branch restriction (assessment), and that private repositories on GitHub Free cannot use Environment secrets (assessment; P2, G-29). |
| Decision record | ADR-017 amends ADR-007 (workflows act in workflow mode; notes from the Review section), ADR-014 and ADR-016 ("Where it runs": the App acts from the worker workflow; its key lives in the `kanon-app` Environment) and ADR-015 (ready is set by the ready signal; the worker marks ready; in workflow mode the plan branch may be pushed before reviews pass) (P1, G-3; P3, G-38). The owner accepts it with the result. |
| Runs per work | One request and one worker run when the plan branch is created; one of each per ready signal; one `check.yml` run per ready; `review-to-draft.yml` per human review. Ordinary pushes start none; other branch creations start a request run and a worker run whose jobs are skipped, using no runner time (assessment; P2, G-28). Standard runners are free for public repositories (assessment; P1, G-13). |
| Options weighed | Every push triggering (P1 design): rejected for runs and for G-1. Waiting for Anthropic's proxy fix (cloud-session-parity A-1): unknown timeline. The session writing the record row: it cannot learn the pull request number. A tag as the ready signal: one ref fewer to delete, but tag pushes from cloud sessions are untested (P1, G-14). |
| Limits | Cloud sessions still cannot read reviews or merge state (P1, G-9; Later Scope). The Desk is a local page; cloud sessions read `kanon/local/DESK.md`. |
| Order | Built after pull request #15 merges, since ADR-017 amends ADR-016. |
| Branches | Plan branch `kanon/cloud-agent-parity/plan`, cut from `main` at e9c221c. Items on `kanon/cloud-agent-parity/<ID>`. This session commits with the `kanon-agent[bot]` variables set. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. CA-1 to CA-3 built, reviewed and merged into the plan branch. 4. A-1; the owner pushes the plan branch (A-3); the assistant runs `kanon github pr`, `notes` and `ready` in App mode. 5. The owner merges, which approves the result and ADR-017 with L-1 to L-3 still pending; a failed live check opens a revised plan (P2, G-26). 6. A-2, then L-1 in a new cloud session. 7. A-4. 8. L-2 and L-3 on the next piece of work, recorded in its work file and in this file's Review by that pull request. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| `worker create` and `ready` do nothing unless `main`'s `kanon.toml` has `mode = "workflow"`; `create` opens a draft pull request as the App and makes no commit | Tests with `call` patched |
| `worker ready` skips a stale signal; otherwise opens the pull request if missing, writes the record commit with plumbing as the App only when the row is missing, pushes it, updates the description against `origin/main` (with item merges listed from a checkout that starts shallow), posts the Review notes and marks ready; with the row present, makes no commit and still marks ready; deletes every handled `ready` branch in every outcome except a failed sign-in; a `create` run also handles a waiting `ready` branch | Tests in a temporary repository with `call` and `push` patched, including the stale, failure and repeat paths (P3, G-31, G-32, G-34) |
| The worker never runs code from a branch, reads settings only from `main`, rejects any branch or SHA, from the trigger or its own listing, that fails its pattern, and passes event values only through `env:` | Workflow files read by Kritos; tests of `worker` with a hostile branch name as an argument and as a listed branch, and a branch carrying its own `kanon.toml` |
| The request workflow has `permissions: {}` and runs its job only for the two signals and not in forks; the worker's job checks event, conclusion, repository and branch prefix, uses `kanon-app`, `contents: read`, `persist-credentials: false`, one global `concurrency` group and pinned actions | Workflow files read by Kritos |
| With `mode = "workflow"`, `kanon github pr`, `notes` and `ready` refuse with a pointer to the workflows | Tests |
| Agents are refused edits to `.github/workflows/` (deny rules and guard) | Tests |
| `kanon init --workflows` writes both workflows; plain `kanon init` does not; README documents A-1 to A-4, the Environment order and the GitHub Free limit | Tests; README |
| ADR-017 follows the decision record layout; rule 14 and Metis hold the signal and pull wording | `kanon verify`; Kritos |
| L-1 to L-3 pass (1.3) | Section 4 |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |

### 1.3 Live Checks

| ID | Who | Check | Pass |
|---|---|---|---|
| L-1 | A new cloud session, after A-2 | Quotes the first sentence of rule 14 from its loaded rules; lists the Kritos agent among its agent types; reports whether a `kanon approve` command is refused; `git var GIT_AUTHOR_IDENT`; whether the person rules name the owner; whether `KANON_PROFILE` was visible to the setup script | Loaded, listed, refused, `kanon-agent[bot]`, owner named, visible |
| L-2 | The next piece of work, from a cloud session | Creating the plan branch opens a draft pull request by the App; later ordinary pushes start no run (the owner checks the Actions tab); the ready signal yields the App's record commit, notes, ready state, one `check.yml` run on the record commit's SHA, and a deleted `ready` branch; read through the App where it can, otherwise by the owner | As stated |
| L-3 | The owner, on that pull request | Approves without the bypass; the approval and merge are read through the App; how GitHub shows cloud-signed commits authored by the bot is recorded | The approval counts |

| Result | Next step |
|---|---|
| L-1: settings, hooks or deny rules not loaded in the cloud | Stop; the owner decides between a committed `.claude/settings.json`, which would also change local sessions, and accepting the gap (P1, G-12) |
| L-2: no worker run, or `workflow_run` does not name the signalled branch | Stop; record the run's event data; the trigger is redesigned in a revised plan |
| L-2: the App's token is refused for a step | Stop; record the call and status |
| L-2: `check.yml` does not start on the App's ready event, or starts twice | Stop; record the events; the owner decides between dispatching `check.yml` from the worker and a revised plan (P2, G-25) |
| L-2: a `ready` branch is left behind | Record the run's log; fix in a revised plan |
| L-2: the request run succeeds but the worker job is skipped | Record the `workflow_run` event fields; the conditions are revised |
| L-3: approval does not count | Record the merge box's text; the owner decides |

### 1.4 Work Items

| ID | Item | Delivers |
|---|---|---|
| CA-1 | Worker command | `kanon github worker create` and `ready`, the `ready` sweep, stale-signal check, record commit with plumbing, notes from the Review section, `mode` setting read from `origin/main` and refusals, tests |
| CA-2 | Workflows and setup | Both workflows and templates, `kanon init` writes them, deny rules and guard rule for `.github/workflows/`, README sections for A-1 to A-4 |
| CA-3 | Decision | ADR-017; rule 14 and Metis wording (signals, `git pull --ff-only` after a change request) |

### 1.5 Later Scope

Candidates, each planned separately once this work is in use:

- The worker records change requests and merges into the work file, so cloud sessions can see them (P1, G-9).
- Removing `KANON_APP_KEY` from the local `.env` and the cloud environment once workflow mode is in use.
- A push ruleset protecting `.github/workflows/**` on `kanon/**` branches, if GitHub offers it here.
- A tag as the ready signal, if cloud sessions may push tags.
- A change to Anthropic's cloud proxy that lets the App sign in (cloud-session-parity A-1, reported); App mode would then work in cloud sessions unchanged.
- Network settings Anthropic documents for cloud environments, if any would allow the App's calls. Tunnels, other endpoints and header changes made to get past the proxy are excluded, since the proxy is a deliberate control and changing Anthropic's proxy policy is out of scope (`2026-11-25-cloud-session-parity.md`; P3, G-39).
- Initial setup that creates the needed tokens without the `GET /app` call.
- The universal Kanon App with a hosted token service (the route weighed in section 2).
- Further workflow capabilities.

The owner actions found in P1 (G-11) are covered as follows: the push ruleset and key removal are listed above; lifecycle A-1 (required checks) applies unchanged (CI row); the harness's `workflow` scope is avoided by A-3 (P2, G-21; P3, G-40).


## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-30 | Can Kanon run through an integrated App installed on repositories, safely, so cloud sessions can use it without the owner's identity? | Owner asked; the assistant recommended a repository workflow over a hosted public App, which would hold every installation's key on a server. |
| 2026-11-30 | Can cloud sessions run as close to local as possible? | Owner: "plan it." |
| 2026-11-30 | Could workflows act as the App, started by the agent with the details needed? | Owner proposed it; adopted, with the key only in a `main`-only worker. |
| 2026-11-30 | Can runs be limited to branch creation and finalising, and must commits pass through workflows? | Owner proposed the two-signal flow; commits keep the session's bot identity. Owner: "rewrite the plan to this for now, with room to expand scope with further findings later on after this has been implemented." |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Create the `kanon-app` Environment with the App key | Bwalker01 | | no |
| A-2 | Add `kanon sync` and `KANON_PROFILE` to the cloud environment | Bwalker01 | | no |
| A-3 | Push the plan branch from your own terminal | Bwalker01 | | no |
| A-4 | Switch `kanon.toml` to workflow mode | Bwalker01 | | no |

### A-1: Environment and Secret

Sequence step 4 waits for this action.

This must be done before the merge in step 5, since the worker refers to the Environment (P2, G-27).

1. On GitHub, open the repository's Settings, then Environments, and create `kanon-app`.
2. Under "Deployment branches and tags", choose "Selected branches and tags" and add `main` only.
3. Add the environment secret `KANON_APP_KEY` with the App's private key, as PEM text or its base64 form (both accepted by `load_key`); the value in your `.env` is the PEM.
4. Under Settings, Secrets and variables, Actions, confirm there are no repository secrets. Confirm that no cloud provider account you use trusts this repository's OIDC tokens; that trust is set at the provider, not on GitHub.
5. Confirm: reply `done cloud-agent-parity A-1`.

### A-2: Cloud Environment

Sequence step 6 waits for this action. The assistant gives the full setup script and the `KANON_PROFILE` value when the pull request merges.

1. In the Claude app, open the "Kanon" cloud environment's settings and replace the setup script with the one given.
2. Add the environment variable `KANON_PROFILE` with the value given.
3. Confirm: reply `done cloud-agent-parity A-2`.

### A-3: Push the Plan Branch

Sequence step 4 waits for this action. The App cannot push workflow files.

1. When the assistant says the items are merged, in a terminal outside Claude Code in the Kanon folder, run `git push origin kanon/cloud-agent-parity/plan`.
2. Confirm: reply `done cloud-agent-parity A-3`.

### A-4: Workflow Mode

Sequence step 7 waits for this action.

1. After the merge, on GitHub open `kanon/kanon.toml` on `main`, choose Edit, add `mode = "workflow"` under `[github]`, and choose "Create a new branch for this commit and start a pull request" with a message starting `MODIFIED:`.
2. Merge that pull request with the administrator bypass, as for pull request #6: its only commit is yours, so your own review cannot count. A direct push to `main` is not used, since the ruleset's bypass mode for pushes was never read (P3, G-33).
3. Confirm: reply `done cloud-agent-parity A-4`; the assistant checks `git show origin/main:kanon/kanon.toml`.

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (cd77086, `GITHUB_TOKEN` design) | Kritos (`kritos-reviewer` agent) | correct | G-1 to G-4 | The owner then redirected the design: the App acts from a `main`-only worker started by two branch signals. G-1 (checks not tied to the merged head) resolved by App-token events starting `check.yml`; G-2 (workflow files) by A-3 and owner-only workflow changes; G-3 by ADR-017 amending ADR-007, 014, 015 and 016; G-4 by the concurrency group, the stale-signal check and the pull after a change request. Non-blocking G-5 to G-16 applied or recorded in 1.1, 1.3 and 1.5 (G-8, G-10 and G-16 no longer apply: no frontmatter field, no Actions pull request setting). |
| P2 | Plan rewrite (1042352) | Kritos (`kritos-reviewer` agent) | correct | G-17 to G-20 | G-17: the worker checks event, conclusion, repository and branch, validates branch and SHA, passes event values through `env:` and reads every setting from `main`. G-18: every handled `ready` branch is deleted in every outcome. G-19: the worker does nothing outside workflow mode; `kanon init` writes workflows only on request. G-20: A-4 gives the route and the check. Non-blocking G-21 to G-30 applied; the owner's later-scope items added to 1.5. |
| P3 | P2 fixes (2fd5e95) | Kritos (`kritos-reviewer` agent) | correct | G-31 | Round limit reached. G-31: every worker run ends with the `ready` sweep, so a dropped pending run loses no signal. Non-blocking G-32 (plumbing push set-up, full history, CA-1 wording), G-33 (A-4 by pull request and bypass merge), G-34 (no duplicate record row), G-35 (sign-in exception; pull before every signal), G-36 (patterns for listed branches), G-37 (`mode` from `origin/main`), G-38 (identity and ADR-015 wording), G-39 (proxy item limited to documented settings), G-40 (status note moved out of the list) and G-41 (long rows split) applied. These fixes were not independently reviewed: owner decides between approving the plan and a round P4.. Owner reviewed 2026-11-30 |

### Hand-off (Remove When Resumed)

Paused at the owner's request on 2026-11-30.

- CA-1 is built on `kanon/cloud-agent-parity/CA-1`: `kanon github worker create` and `ready`, the `ready` sweep, record commit with plumbing, review notes, `mode` and `published_mode`, refusals of `pr`, `notes` and `ready` in workflow mode, `github.mode` validation, and `tests/test_worker.py` (22 tests). Full suite: 722 passed, 2 skipped; `kanon verify` passed.
- CA-1 is not yet reviewed. Next: Kritos review of CA-1 against 1.2, record the row, `kanon branch merge cloud-agent-parity CA-1`.
- Interpretation to confirm in review: the notes are the whole Review table, posted once per distinct content (repeat runs skip an identical body).
- Then CA-2 (workflows, templates, `kanon init --workflows`, deny and guard rules for `.github/workflows/`, README) and CA-3 (ADR-017, rule 14 and Metis wording), each on its own item branch.
- Both branches were pushed as the App at the owner's request before review; no pull request is open. Rule 14's push condition is waived for this pause only.

## 5. Decision

| Item | Decision | Date | Basis |
|---|---|---|---|
| Plan | Approved | 2026-11-30 | Owner in chat: "approved". Transcribed by the assistant for Bwalker01; commit `0760be3`; material: plan; sha256:1384b753ba7842ae3404f542f939780763e219408b9dbf6bce1ea9aca434d924 |

## 6. Cost

Recorded when work starts.
