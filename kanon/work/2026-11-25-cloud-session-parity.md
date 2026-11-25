---
type: work
status: planning
updated: 2026-11-25
---

# Cloud Session Parity

> **Summary:** Part of Phase 1 completion: move cloud sessions towards everything a local session can do, through the
> Kanon App where possible. Probe the cloud limits again, let the App sign in without `GET /app`, report stale installs.
> **Decision needed:** None until Kritos passes the plan; then approve it (`kanon approve cloud-session-parity --plan` or a reply).

## 1. Plan

| Field | Value |
|---|---|
| Output | A probe report in section 1.4; App sign-in fallback in `src/kanon/github.py` with tests; a stale-install note in `kanon verify`; updated findings in `kanon/work/2026-11-23-remote-session-limits.md` |
| Inputs | Findings F-1, F-3, F-5 and F-6 and action A-2 of `kanon/work/2026-11-23-remote-session-limits.md`; ADR-014; `github.sign_in` (`src/kanon/github.py:149`); `sync.stale_install` (`src/kanon/sync.py:103`); the owner's goal in chat on 2026-11-25 (section 2) |
| Acceptance | See 1.2 |
| Creator | Claude (assistant) |
| Reviewer | Kritos (independent) |

### 1.1 Design

| Part | Choice |
|---|---|
| Goal | Cloud sessions can do what local ones do, using the Kanon App rather than the owner's login. The owner's profile is not used to grant permissions. |
| A-2 | Withdrawn. Push policy is already project policy (rule 14: push to the work's branch once every review has passed); a profile preference only restated it. Whether the cloud harness still restricts pushes is tested in CP-1. |
| CP-1 probe | A cloud session on the "Kanon" environment (`create_session`, default branch `main`, no repository edits) runs, and returns as its final message: (a) `kanon --version` against `pyproject.toml` and its own setup script, read with `get_environment`; (b) `kanon github check`; (c) with a JWT from `kanon.github.make_jwt`, the status of `GET /app`, `GET /repos/Bwalker01/Kanon/installation` and `POST /app/installations/<id>/access_tokens`; (d) with a token from (c), `GET` of open pull requests and of check runs on `main`; (e) a push of an empty commit on `kanon/cloud-session-parity/probe`, whether the harness asked first, then deletion of that remote branch by the probe session. Key values and tokens are never printed; only HTTP status codes and proxy messages are reported. |
| CP-2 sign-in | `sign_in` no longer needs `GET /app`: on a refusal it builds the App record from `[github] app_id` and `app_slug` in `kanon/kanon.toml`. If CP-1 shows `GET /repos/.../installation` refused and the token call allowed, an optional `installation_id` in `[github]` (written by the owner, never by an agent) skips that call too. If CP-1 shows the token call refused, CP-2 is limited to the `GET /app` fallback and F-1 stays with Anthropic (A-1 of `2026-11-23-remote-session-limits.md`, reported). |
| CP-3 stale install | `kanon verify`, in Kanon's own repository only, prints a note (not a failure) when `sync.stale_install` finds the installed `kanon` older than the checkout, naming the refresh command. Closes the last open part of F-6. If CP-1 (a) shows the setup script does not install `kanon` from the checkout, the assistant in the cloud session proposes the change with `update_environment`, which the owner approves in the app's prompt. |
| CP-4 records | `2026-11-23-remote-session-limits.md`: A-2 removed with a note that it moved here; F-1, F-3, F-5 and F-6 updated with CP-1 results and dated. |
| Branches | Plan branch `kanon/cloud-session-parity/plan`, cut from `kanon/phase-1-records` (5f1dc7b), so the Phase 1 records travel with it. Items `CP-2`, `CP-3`, `CP-4` on `kanon/cloud-session-parity/<item>`, merged after review. CP-1 produces no code. |
| Sequence | 1. Kritos passes the plan. 2. The owner approves it. 3. CP-1 runs; its report goes into 1.4 and may narrow CP-2 as stated. 4. CP-2 and CP-3 built, reviewed by Kritos, merged. 5. CP-4 recorded. 6. Once every review has passed, the plan branch is pushed (rule 14) and a second cloud session, on that branch, reruns CP-1 (b) and (c). 7. The App opens the pull request (`kanon github pr`), notes and ready; the owner merges. |
| Out of scope | Changing Anthropic's proxy policy; the GitHub connector (stays denied, Q-1); connecting the owner's computer (Q-2). |

### 1.2 Acceptance

| Check | Confirmed by |
|---|---|
| CP-1 report holds results (a) to (e), each with a status code or observed output, and no secret values | Section 1.4; Kritos reads it against the cloud session's transcript |
| A refused `GET /app` no longer stops sign-in when `app_id` and `app_slug` are set; other errors still raise | Tests with `call` patched |
| `installation_id`, if added, is read only from `kanon.toml` and an invalid value fails with a message | Tests (only if CP-1 calls for it) |
| `kanon verify` prints the stale-install note in Kanon's repository and nothing elsewhere; exit code unchanged | Tests |
| After step 6, `kanon github check` in a cloud session either signs in, or fails at a call recorded in 1.4 as refused by the proxy | The second session's output in 1.4 |
| `2026-11-23-remote-session-limits.md` no longer lists A-2 and its findings carry the CP-1 dates | `kanon verify`; Kritos |
| `uv run pytest -q` and `uv run kanon verify` pass | Command output |

### 1.3 Work Items

| ID | Item | Delivers |
|---|---|---|
| CP-1 | Cloud probe | Report in 1.4 |
| CP-2 | App sign-in fallback | `github.sign_in` change, tests |
| CP-3 | Stale-install note | `verify` note, tests, setup-script proposal if needed |
| CP-4 | Records | Updated remote-session-limits file |

### 1.4 Probe Report

Filled by CP-1.

## 2. Questions

| Date | Question | Answer |
|---|---|---|
| 2026-11-25 | Why is pushing from cloud sessions left to the owner's preference (A-2)? | Owner: "i want to work toward cloud sessions having all of the permissions and abilities that local ones do, just via the app as much as possible." Withdraw A-2; plan this work |
| 2026-11-25 | Own branch, as part of Phase 1? | Owner: "begin a new branch and workflow to carry out those recommendations. this should be part of phase 1 completion." |

## 3. Review

Not yet reviewed.

## 4. Decision

Pending.

## 5. Cost

Recorded when work starts.
