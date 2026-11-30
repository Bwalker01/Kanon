---
type: work
status: planning
updated: 2026-11-30
---

# Cloud Agent Parity

> **Summary:** Cloud sessions get Kanon's full agent setup through `kanon sync` in the cloud setup script, and the Kanon App acts from
> repository workflows started by two branch signals (plan created, ready), so no session holds the App key and ordinary pushes start no run.
> **Decision needed:** None until Kritos passes the plan; then approve it (`kanon approve cloud-agent-parity --plan` or a reply).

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
| Request workflow | `kanon-request.yml` runs `on: create`, which has no branch filter; its only job runs when the ref matches one of the two signals and the repository is not a fork (P1, G-7), and otherwise is skipped, which uses no runner time (assessment from GitHub's documentation). It holds no secrets, checks nothing out and runs no repository code. |
| Worker workflow | `kanon-worker.yml` runs `on: workflow_run` of the request workflow. GitHub runs `workflow_run` workflows from the default branch (assessment from GitHub's documentation), so the worker's definition comes from `main`, which changes only through the owner's reviewed merge. Its job uses the Environment `kanon-app`, restricted to `main`, which holds the secret `KANON_APP_KEY` (A-1). It checks out `main` with `persist-credentials: false` (P1, G-5), installs Kanon from that checkout, and reads the signalled branch only as data (`git fetch`, `git show <sha>:<path>`); it never runs code, tests or builds from that branch (P1, G-6). A `concurrency` group per work, without cancelling, serialises runs (P1, G-4). |
| Worker: plan created | `kanon github worker create <branch> <sha>` signs in as the App (Actions has no agent proxy) and opens a draft pull request from the plan branch. It makes no commit. |
| Worker: ready | `kanon github worker ready <branch> <sha>`: stops with a log line when the plan branch head is not `<sha>` (a stale signal; P1, G-4); in a temporary worktree of the plan branch, writes the "Approved on merge of pull request #N" record commit authored and committed as the App, and pushes it as the App; updates the description (`describe`, against `origin/main`; P1, G-5); posts the latest Review rounds of the work file as a comment-only review (the notes, ADR-007); marks the pull request ready; deletes the `ready` branch. The record commit is then the pull request's last commit, authored and pushed by the App, and nothing is pushed after it. |
| CI | Events made with the App's token start other workflows, unlike `GITHUB_TOKEN` (assessment from GitHub's documentation), so marking ready starts `check.yml` once, on the record commit's SHA, with its existing matrix and check names; lifecycle A-1 (required checks) then applies unchanged (P1, G-1). |
| Sessions after finalising | A session resuming after a change request runs `git pull --ff-only` on the plan branch first, to take the record commit (rule 14 and Metis wording; P1, G-4). |
| Identity | Commit author and committer come from the committing session (`kanon-agent[bot]` through the synced `env`), so commits never pass through a workflow. Cloud pushes go through the harness with the owner's connection, so GitHub shows the owner as pusher of intermediate commits (P1, G-15); the ruleset's `require_last_push_approval` is false, and the last commit is pushed by the App. |
| Workflow files | The App has no `workflows` permission (`PERMISSIONS` in `github.py`), so it cannot push workflow changes; GitHub refuses them (assessment). Workflow files change only through the owner: the owner pushes this plan branch (A-3), and later changes go through the owner's push. Agents are refused edits to `.github/workflows/` by deny rules for `Edit` and `Write` and by a guard rule for `Bash` (a speed bump: the guard reads command text only; P1, G-6). These rules are added last (CA-2), after the workflow files are final. |
| Mode | `[github] mode = "workflow"` in `kanon.toml`, set by the owner (A-4), makes `kanon github pr`, `notes` and `ready` print that the workflows do this. App mode stays the default and is unchanged. |
| Decision record | ADR-017 amends ADR-007 (workflows act in workflow mode; notes from the Review section), ADR-014 and ADR-016 ("Where it runs": the App acts from the worker workflow; its key lives in the `kanon-app` Environment) and ADR-015 (ready is set by the ready signal; the worker marks ready) (P1, G-3). The owner accepts it with the result. |
| Runs per work | One request and one worker run when the plan branch is created; one of each per ready signal; one `check.yml` run per ready; `review-to-draft.yml` per human review. Ordinary pushes start none. Standard runners are free for public repositories (assessment; P1, G-13). |
| Options weighed | Every push triggering (P1 design): rejected for runs and for G-1. Waiting for Anthropic's proxy fix (cloud-session-parity A-1): unknown timeline. The session writing the record row: it cannot learn the pull request number. A tag as the ready signal: cleaner, but tag pushes from cloud sessions are untested (P1, G-14). |
| Limits | Cloud sessions still cannot read reviews or merge state (P1, G-9; Later Scope). The Desk is a local page; cloud sessions read `kanon/local/DESK.md`. |
| Order | Built after pull request #15 merges, since ADR-017 amends ADR-016. |
| Branches | Plan branch `kanon/cloud-agent-parity/plan`, cut from `main` at e9c221c. Items on `kanon/cloud-agent-parity/<ID>`. This session commits with the `kanon-agent[bot]` variables set. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. CA-1 to CA-3 built, reviewed and merged into the plan branch. 4. A-1; the owner pushes the plan branch (A-3); the assistant runs `kanon github pr`, `notes` and `ready` in App mode. 5. The owner merges, which approves the result and ADR-017. 6. A-2, then L-1 in a new cloud session. 7. A-4. 8. L-2 and L-3 on the next piece of work, recorded in its work file and in this file's Review by that pull request. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| `worker create` opens a draft pull request as the App and makes no commit | Tests with `call` patched |
| `worker ready` stops on a stale signal; otherwise writes the record commit as the App in a temporary worktree, pushes it, updates the description against `origin/main`, posts the Review notes, marks ready and deletes the `ready` branch | Tests in a temporary repository with `call` and `push` patched |
| The worker never runs code from the signalled branch | Workflow files read by Kritos; test that `worker` reads the branch only through `git show` |
| The request workflow's job runs only for the two signals and not in forks; the worker uses `kanon-app`, `persist-credentials: false`, a per-work `concurrency` group and pinned actions | Workflow files read by Kritos |
| With `mode = "workflow"`, `kanon github pr`, `notes` and `ready` refuse with a pointer to the workflows | Tests |
| Agents are refused edits to `.github/workflows/` (deny rules and guard) | Tests |
| `kanon init` writes both workflows and README documents A-1 to A-4 | Tests; README |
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

1. On GitHub, open the repository's Settings, then Environments, and create `kanon-app`.
2. Under "Deployment branches and tags", choose "Selected branches and tags" and add `main` only.
3. Add the environment secret `KANON_APP_KEY` with the App's private key (the value in your `.env`).
4. Under Settings, Secrets and variables, Actions, confirm there are no repository secrets; under Settings, confirm no cloud provider trusts this repository's OIDC tokens.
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

1. After the merge, add `mode = "workflow"` under `[github]` in `kanon/kanon.toml` and commit it.
2. Confirm: reply `done cloud-agent-parity A-4`.

## 4. Review

| Round | Items | Reviewer | Verdict | Blocking | Outcome |
|---|---|---|---|---|---|
| P1 | Plan (cd77086, `GITHUB_TOKEN` design) | Kritos (`kritos-reviewer` agent) | correct | G-1 to G-4 | The owner then redirected the design: the App acts from a `main`-only worker started by two branch signals. G-1 (checks not tied to the merged head) resolved by App-token events starting `check.yml`; G-2 (workflow files) by A-3 and owner-only workflow changes; G-3 by ADR-017 amending ADR-007, 014, 015 and 016; G-4 by the concurrency group, the stale-signal check and the pull after a change request. Non-blocking G-5 to G-16 applied or recorded in 1.1, 1.3 and 1.5 (G-8, G-10 and G-16 no longer apply: no frontmatter field, no Actions pull request setting). |

## 5. Decision

Pending.

## 6. Cost

Recorded when work starts.
