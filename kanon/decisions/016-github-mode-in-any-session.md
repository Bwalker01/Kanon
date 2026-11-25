---
type: decision
status: proposed
updated: 2026-11-25
---

# ADR-016: GitHub Mode in Any Session

> **Decision:** GitHub mode runs in any session where the Kanon App signs in, local or cloud. Replaces ADR-014's "Where it runs".
> **Status:** Proposed; accepted by the owner's merge of the cloud session parity pull request (`kanon/work/2026-11-25-cloud-session-parity.md`). Depends on ADR-014, still proposed.

## Context

- ADR-014 limits GitHub mode to the person's computer, because on 2026-11-20 a cloud session's agent proxy refused `GET /app`.
- The owner wants cloud sessions to have the abilities local ones have, through the App where possible (`kanon/work/2026-11-25-cloud-session-parity.md`, Questions, 2026-11-25).
- The CP-1 probe on 2026-11-25 found the proxy still refuses `GET /app` (403) and also rejects the App's JWT on the next call (401), so the App cannot sign in from a cloud session yet. Harness pushes of `kanon/*` branches are allowed without asking (same file, Review, Probe Report).

## Decision

- **Where it runs:** `kanon github pr`, `notes`, `ready`, `draft` and `check` run in any session where the App signs in, whether on the person's computer or in a cloud session. No session uses the person's login for them (ADR-014, "Owner's login").
- **Sign-in on a restricted network:** when a proxy refuses `GET /app` with its "not permitted through this proxy" message, Kanon takes the App record from `[github]` in `kanon/kanon.toml`. When the proxy also rejects the JWT, Kanon says the App cannot sign in there.
- **App pushes:** `kanon github pr` pushes with the App's token only, ignoring Git configuration inherited from the session that could send the push as the person.
- **Rule 14:** agents may run the App commands "from any session where the App signs in, local or cloud (ADR-016)".

## Basis

- Owner's goal and approval of the cloud session parity plan, 2026-11-25.
- CP-1 probe results and tests in `tests/test_github.py` (fallback, rejected JWT, inherited Git configuration).

## Consequences

- Every command in a session that holds `KANON_APP_KEY` can read the key and mint one-hour `contents: write` tokens for any branch the `main` ruleset does not protect. The ruleset (pull request with a code owner's review, required checks, no force push or deletion) limits what such a token can change on `main`.
- Until Anthropic changes the proxy (owner actions A-1 in `kanon/work/2026-11-23-remote-session-limits.md` and `kanon/work/2026-11-25-cloud-session-parity.md`), cloud sessions push their branch through the harness and the person, or a session on the person's computer, runs `kanon github pr`.
- Assessment, untested because no cloud sign-in has yet succeeded: no code change should be needed when the proxy allows the App, since the fallback and checks handle both cases.
