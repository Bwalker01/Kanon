---
type: work
status: planning
updated: 2026-11-30
---

# Cloud Agent Parity

> **Summary:** Cloud sessions get the same Kanon agent setup as local ones: the cloud setup script runs `kanon sync`, the profile comes from
> `KANON_PROFILE`, and a GitHub Actions workflow opens and updates pull requests, so no session holds a GitHub credential.
> **Decision needed:** None until Kritos passes the plan; then approve it (`kanon approve cloud-agent-parity --plan` or a reply).

## 1. Plan

| Field | Value |
|---|---|
| Output | `src/kanon/github.py` and `src/kanon/cli.py` (Actions mode), `.github/workflows/kanon.yml` and its template, `kanon init` changes, ADR-017, rule 14 template wording, README, tests |
| Inputs | The owner's requests (section 2); CP-1 and step 6 of `2026-11-25-cloud-session-parity.md` (the cloud proxy refuses the App's sign-in); `.gitignore` Kanon block; `.github/workflows/check.yml`; ADR-014, ADR-015, ADR-016 (pull request #15) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Gap: generated files | Every file `kanon sync` writes is git-ignored (`.gitignore` Kanon block): the Kanon and person rules, the four skills, the Kritos agent, the guard hook and `.claude/settings.local.json` (guard hook, deny rules, commit identity). A cloud checkout has none of them, so a cloud session works without Kanon's rules, reviewer and protections (assessment from `.gitignore`; confirmed or refuted by L-1). |
| Gap: GitHub mode | The cloud proxy refuses the App's sign-in (`2026-11-25-cloud-session-parity.md`, step 6 result), so cloud sessions cannot run `kanon github pr`, `notes` or `ready`. |
| Cloud setup | The "Kanon" environment's setup script runs `kanon sync` in the checkout after the editable install (owner action A-2). The environment sets `KANON_PROFILE` to the owner's profile (level and GitHub name; nothing secret), which `profile.load` already reads first. `kanon sync` then writes the same files as locally, including the App commit identity from `[github] bot_user_id`. |
| Actions mode | A workflow, `.github/workflows/kanon.yml`, runs on `push` to `kanon/**/plan` branches with `contents: write` and `pull-requests: write`. It runs a new `kanon github action` command, which: takes the work name from the branch; builds a `Session` from `GITHUB_TOKEN` instead of signing in as the App; opens or updates the pull request (`open_pull_request`, which describes items, review rounds and cost); and sets draft or ready from a new optional work-file frontmatter field `pull_request: draft | ready` (default `draft`). Agents set `ready` in place of running `kanon github ready`. No session holds a GitHub credential; sessions only `git push`, which cloud sessions already do for `kanon/*` branches (CP-1 (e)). |
| Record commit | In Actions mode the "approved when pull request #N merges" commit is authored and committed as `github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>`, GitHub's documented identity for that bot. Pushes made with `GITHUB_TOKEN` start no other workflow (GitHub documentation, "Triggering a workflow from a workflow"), so the record push does not loop. |
| CI | For the same reason, a pull request opened or marked ready with `GITHUB_TOKEN` does not start `check.yml`. The `kanon` workflow therefore runs the same tests and `kanon verify` before it marks a pull request ready, and returns it to draft if they fail. `check.yml` stays for pull requests opened by people. |
| Notes | Reviewer notes are no longer a separate comment in Actions mode: the pull request description already lists the review rounds from the work file (`describe`). `kanon github notes` stays for the App mode. |
| App mode | Unchanged and still available locally (`[github] mode = "app"`, the default until the owner switches). `[github] mode = "actions"` makes `kanon github pr`, `notes` and `ready` print that the workflow does this, so a local agent does not act twice. |
| Workflow tampering | `push` workflows run the workflow file from the pushed commit, so an agent could change `kanon.yml` on a `kanon/**` branch and run it with that branch's token. The token cannot merge (the ruleset requires a code owner's review; `github-actions[bot]` is not a code owner) and cannot push to `main` (ruleset). The guard hook refuses edits to `.github/workflows/` from agents, and Kritos checks every diff touching it. A push ruleset restricting `.github/workflows/**` on `kanon/**` branches is assessed in CA-1 and recommended to the owner if GitHub offers it for this public repository. |
| Repository setting | GitHub's "Allow GitHub Actions to create and approve pull requests" must be on (owner action A-1). An approval by `github-actions[bot]` does not count, since only a code owner's review satisfies the ruleset. |
| Decision record | ADR-017 replaces ADR-014's and ADR-016's "Where it runs": GitHub actions run in the repository's workflow with `GITHUB_TOKEN`; the per-person App becomes optional. Rule 14 in `src/kanon/templates/rules-kanon.md` names the workflow. The owner accepts ADR-017 with the result. |
| Order | Built after pull request #15 merges, since ADR-017 amends ADR-016. |
| Not changed | The Desk: cloud sessions cannot open the browser pane and read `kanon/local/DESK.md` instead (limit). The approval rules. |
| Branches | Plan branch `kanon/cloud-agent-parity/plan`, cut from `main` at e9c221c. Items on `kanon/cloud-agent-parity/<ID>`. |
| Identity | This session commits with the four `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables set for `kanon-agent[bot]`. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. CA-1 to CA-3 built, reviewed and merged into the plan branch. 4. Owner actions A-1 and A-2. 5. L-1 in a new cloud session. 6. The plan branch is pushed, which starts the workflow from that branch (L-2). 7. The owner approves and merges (L-3); the merge approves the result and ADR-017. |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| `kanon github action` builds its session from `GITHUB_TOKEN`, derives the work from `GITHUB_REF`, opens or updates the pull request, and follows `pull_request:` for draft or ready | Tests with `call` patched |
| It runs no record commit or push when nothing changed, and authors the record commit as `github-actions[bot]` | Tests in a temporary repository |
| It marks ready only after the tests and `kanon verify` pass in the workflow, and returns the pull request to draft on failure | Workflow file read by Kritos; L-2 |
| With `[github] mode = "actions"`, `kanon github pr`, `notes` and `ready` refuse with a pointer to the workflow | Tests |
| The guard hook refuses agent edits to `.github/workflows/` | Tests |
| `kanon init` writes `kanon.yml` and documents A-1 and A-2 | Tests; README |
| L-1 to L-3 pass (1.3) | Section 4 |
| ADR-017 follows the decision record layout; rule 14 holds the new wording | `kanon verify`; Kritos |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |

### 1.3 Live Checks

| ID | Who | Check | Pass |
|---|---|---|---|
| L-1 | A new cloud session, after A-2 | Reports whether `.claude/rules/kanon.md`, the Kritos agent and the guard hook exist; whether a `kanon approve` command is refused by the deny rules; `git var GIT_AUTHOR_IDENT`; whether the person rules name the owner | All present, refused, `kanon-agent[bot]`, owner named |
| L-2 | The workflow, on the push in step 6 | Read through the App or the Actions log: the pull request is opened by `github-actions[bot]`, its checks ran in the workflow, and it is marked ready when `pull_request: ready` is committed | As stated |
| L-3 | The owner, on GitHub | Approves without the bypass; the approval and merge are read through the App | The approval counts |

If L-1 shows that cloud Claude Code does not load `.claude/settings.local.json`, the identity moves to the environment's variables and the deny rules to a committed `.claude/settings.json` entry, which needs an owner decision; the work stops at that point.

### 1.4 Work Items

| ID | Item | Delivers |
|---|---|---|
| CA-1 | Actions mode | `kanon github action`, `mode` setting, refusal in App commands, guard rule, workflow file and template, tests |
| CA-2 | Setup | `kanon init` writes the workflow; README sections for A-1 and A-2 |
| CA-3 | Decision | ADR-017, rule 14 template wording |

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-30 | Can Kanon run through an integrated App installed on repositories, safely, so cloud sessions can use it without the owner's identity? | Owner asked; the assistant recommended Route B (repository workflow) over a hosted public App, which would hold every installation's key on a server. |
| 2026-11-30 | Can cloud sessions run as close to local as possible? | Owner: "plan it." (after the gap table: generated files, profile, GitHub mode, Desk) |

## 3. Actions

| ID | Action | Assignee | Blocks | Done |
|---|---|---|---|---|
| A-1 | Allow GitHub Actions to create pull requests | Bwalker01 | | no |
| A-2 | Add `kanon sync` and `KANON_PROFILE` to the cloud environment | Bwalker01 | | no |

### A-1: Actions May Create Pull Requests

Sequence step 6 waits for this action.

1. On GitHub, open the repository's Settings, then Actions, then General.
2. Under "Workflow permissions", tick "Allow GitHub Actions to create and approve pull requests" and save.
3. Confirm: reply `done cloud-agent-parity A-1`; the assistant reads the setting through the App.

### A-2: Cloud Environment

Sequence step 5 waits for this action. The assistant gives the full setup script and the `KANON_PROFILE` value when CA-1 to CA-3 are merged.

1. In the Claude app, open the "Kanon" cloud environment's settings and replace the setup script with the one given.
2. Add the environment variable `KANON_PROFILE` with the value given.
3. Confirm: reply `done cloud-agent-parity A-2`.

## 4. Review

Not yet reviewed.

## 5. Decision

Pending.

## 6. Cost

Recorded when work starts.
