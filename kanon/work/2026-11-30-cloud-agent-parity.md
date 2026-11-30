---
type: work
status: planning
updated: 2026-11-30
---

# Cloud Agent Parity

> **Summary:** Cloud sessions get Kanon's full agent setup through `kanon sync` in the cloud setup script, and the Kanon App acts from
> repository workflows started by two branch signals (plan created, ready), so no session holds the App key and ordinary pushes start no run.
> **Decision needed:** None until review round P3 of the P2 fixes ends; then approve the plan (`kanon approve cloud-agent-parity --plan` or a reply).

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
| Worker workflow | `kanon-worker.yml` runs `on: workflow_run` of the request workflow. GitHub runs `workflow_run` workflows from the default branch (assessment from GitHub's documentation), so the worker's definition comes from `main`, which changes only through the owner's reviewed merge. Because `workflow_run` matches the triggering workflow by name and a branch or fork pull request could reuse that name, the worker trusts nothing from its trigger (P2, G-17): its job runs only when `workflow_run.event` is `create`, the conclusion is `success`, `head_repository.full_name` equals `github.repository` and `head_branch` starts with `kanon/`; event values reach scripts only through `env:`, never `${{ }}` inside `run:`; `kanon github worker` checks the branch against `^kanon/[a-z0-9-]+/(plan|ready)$` and the SHA against `^[0-9a-f]{40}$`. The job uses the Environment `kanon-app`, restricted to `main`, which holds `KANON_APP_KEY` (A-1), with `GITHUB_TOKEN` permissions `contents: read` only. It checks out `main` with `persist-credentials: false` (P1, G-5) and installs Kanon from that checkout. Every setting (`app_id`, `app_slug`, `bot_user_id`, `mode`) is read from the `main` checkout; the signalled branch supplies only the work file's text, read with `git show <sha>:<path>`, and no code, test, build or configuration from it is run or read (P1, G-6; P2, G-17, G-24). One global `concurrency` group without cancelling runs one worker at a time; GitHub still replaces an older pending run with a newer one (assessment; P2, G-22), so each run handles every existing `ready` branch, not only its own. |
| Worker: plan created | `kanon github worker create <branch> <sha>` exits successfully, doing nothing, unless `main`'s `kanon.toml` has `mode = "workflow"` (P2, G-19). Otherwise it signs in as the App (Actions has no agent proxy) and opens a draft pull request from the plan branch if none is open. It makes no commit. |
| Worker: ready | `kanon github worker ready` applies the same mode gate, then handles each `kanon/*/ready` branch: if the plan branch head is not the `ready` branch's SHA (a stale signal; P1, G-4), it logs that and goes on; otherwise it opens the pull request if none is open (P2, G-30), builds the "Approved on merge of pull request #N" record commit with Git plumbing (`hash-object`, a temporary index, `commit-tree`) on top of that SHA, authored and committed as the App with the identity from `main`'s settings, and pushes it as the App; updates the description (`describe`, against `origin/main`; P1, G-5); posts the latest Review rounds of the work file as a comment-only review (the notes, ADR-007); and marks the pull request ready. Every `ready` branch it handled is deleted in every outcome, success, stale or failure, with the reason logged (P2, G-18). On the first ready, the record commit is the pull request's last commit, authored and pushed by the App; after a change request the record row already exists, so the last commit is the session's (P2, G-23), which is harmless while `require_last_push_approval` is false. |
| CI | Events made with the App's token start other workflows, unlike `GITHUB_TOKEN` (assessment from GitHub's documentation), so marking ready starts `check.yml` once, on the record commit's SHA, with its existing matrix and check names; lifecycle A-1 (required checks) then applies unchanged (P1, G-1). |
| Sessions after finalising | A session resuming after a change request runs `git pull --ff-only` on the plan branch first, to take the record commit (rule 14 and Metis wording; P1, G-4). In workflow mode the plan branch may be pushed at any time, which opens the draft early; ADR-017 amends ADR-015's "push nothing before reviews pass" for that mode (P2, G-30). |
| Identity | Commit author and committer come from the committing session (`kanon-agent[bot]` through the synced `env`), so commits never pass through a workflow. Cloud pushes go through the harness with the owner's connection, so GitHub shows the owner as pusher of intermediate commits (P1, G-15); the ruleset's `require_last_push_approval` is false, and the last commit is pushed by the App. |
| Workflow files | The App has no `workflows` permission (`PERMISSIONS` in `github.py`), so it cannot push workflow changes; GitHub refuses them (assessment). Workflow files change only through the owner: the owner pushes this plan branch (A-3), and later changes go through the owner's push. Agents are refused edits to `.github/workflows/` by deny rules for `Edit` and `Write` and by a guard rule for `Bash` (a speed bump: the guard reads command text only; P1, G-6). These rules are added last (CA-2), after the workflow files are final. |
| Mode | `[github] mode = "workflow"` in `kanon.toml`, set by the owner (A-4), turns the worker on and makes `kanon github pr`, `notes` and `ready` print that the workflows do this. App mode stays the default and is unchanged; in App mode the worker does nothing, so it never races `kanon github pr` (P2, G-19). `kanon init` writes the workflows only when asked (`kanon init --workflows`), and README states that A-1 comes before the workflows reach `main`, since a reference to a missing Environment creates it without the branch restriction (assessment), and that private repositories on GitHub Free cannot use Environment secrets (assessment; P2, G-29). |
| Decision record | ADR-017 amends ADR-007 (workflows act in workflow mode; notes from the Review section), ADR-014 and ADR-016 ("Where it runs": the App acts from the worker workflow; its key lives in the `kanon-app` Environment) and ADR-015 (ready is set by the ready signal; the worker marks ready) (P1, G-3). The owner accepts it with the result. |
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
| `worker ready` skips a stale signal; otherwise opens the pull request if missing, writes the record commit with plumbing as the App, pushes it, updates the description against `origin/main`, posts the Review notes and marks ready; deletes every handled `ready` branch in every outcome | Tests in a temporary repository with `call` and `push` patched, including the stale and failure paths |
| The worker never runs code from the signalled branch, reads settings only from `main`, rejects a branch or SHA that fails its pattern, and passes event values only through `env:` | Workflow files read by Kritos; tests of `worker` with a hostile branch name and a branch carrying its own `kanon.toml` |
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
| CA-1 | Worker command | `kanon github worker create` and `ready`, stale-signal check, record commit in a temporary worktree, notes from the Review section, `mode` setting and refusals, tests |
| CA-2 | Workflows and setup | Both workflows and templates, `kanon init` writes them, deny rules and guard rule for `.github/workflows/`, README sections for A-1 to A-4 |
| CA-3 | Decision | ADR-017; rule 14 and Metis wording (signals, `git pull --ff-only` after a change request) |

### 1.5 Later Scope

Candidates, each planned separately once this work is in use:

- The worker records change requests and merges into the work file, so cloud sessions can see them (P1, G-9).
- Removing `KANON_APP_KEY` from the local `.env` and the cloud environment once workflow mode is in use.
- A push ruleset protecting `.github/workflows/**` on `kanon/**` branches, if GitHub offers it here.
- A tag as the ready signal, if cloud sessions may push tags.
- A change to Anthropic's cloud proxy that lets the App sign in (cloud-session-parity A-1, reported); App mode would then work in cloud sessions unchanged.
- Ways around the proxy refusal: each planned as its own work for the owner's decision and checked against Anthropic's terms for cloud sessions first, since no refusal is worked around ad hoc (CP-1 rules).
- Initial setup that creates the needed tokens without the `GET /app` call.
- The universal Kanon App with a hosted token service (the route weighed in section 2).
- Further workflow capabilities.
- Owner actions G-11 listed in P1: the push ruleset and key removal above; lifecycle A-1 (required checks) applies unchanged (CI row); the harness's `workflow` scope is avoided by A-3 (P2, G-21).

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

1. After the merge, in a terminal outside Claude Code in the Kanon folder: `git switch main`, `git pull --ff-only`, add `mode = "workflow"` under `[github]` in `kanon/kanon.toml`, commit it with a message starting `MODIFIED:`, and run `git push origin main`, which uses your administrator bypass of the `main` ruleset.
2. Confirm: reply `done cloud-agent-parity A-4`; the assistant checks `git show origin/main:kanon/kanon.toml` (P2, G-20).

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (cd77086, `GITHUB_TOKEN` design) | Kritos (`kritos-reviewer` agent) | correct | G-1 to G-4 | The owner then redirected the design: the App acts from a `main`-only worker started by two branch signals. G-1 (checks not tied to the merged head) resolved by App-token events starting `check.yml`; G-2 (workflow files) by A-3 and owner-only workflow changes; G-3 by ADR-017 amending ADR-007, 014, 015 and 016; G-4 by the concurrency group, the stale-signal check and the pull after a change request. Non-blocking G-5 to G-16 applied or recorded in 1.1, 1.3 and 1.5 (G-8, G-10 and G-16 no longer apply: no frontmatter field, no Actions pull request setting). |
| P2 | Plan rewrite (1042352) | Kritos (`kritos-reviewer` agent) | correct | G-17 to G-20 | G-17: the worker checks event, conclusion, repository and branch, validates branch and SHA, passes event values through `env:` and reads every setting from `main`. G-18: every handled `ready` branch is deleted in every outcome. G-19: the worker does nothing outside workflow mode; `kanon init` writes workflows only on request. G-20: A-4 gives the route and the check. Non-blocking G-21 to G-30 applied; the owner's later-scope items added to 1.5. |

## 5. Decision

Pending.

## 6. Cost

Recorded when work starts.
