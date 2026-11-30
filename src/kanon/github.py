"""GitHub mode (P1-10): Kanon acts on GitHub only as its own GitHub App, never as a person.

The App's ID and slug live in `[github]` of `kanon/kanon.toml`. Its private key lives outside every
repository: `KANON_APP_KEY` (PEM, or base64 of the PEM) in cloud environments, or
`~/.config/kanon/github-app.pem` on a person's computer. A 10-minute JWT signed with the key buys
a 1-hour installation token limited to this repository; tokens are kept in memory only. In App
mode every call runs locally (ADR-007); in workflow mode the worker workflow on `main` makes them,
started by the plan and ready branch signals (ADR-017).
"""

from __future__ import annotations

import base64
import json
import os
import re
import ssl
import subprocess
import time
import tomllib
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

API = os.environ.get("KANON_GITHUB_API", "https://api.github.com")
PERMISSIONS = {"contents": "write", "pull_requests": "write", "metadata": "read"}
MARKER = "<!-- kanon:pull-request -->"
NOTES = "<!-- kanon:review-notes -->"
SIGNAL = re.compile(r"kanon/([a-z0-9-]+)/(plan|ready)")  # the two branch signals (CA-1)
SHA = re.compile(r"[0-9a-f]{40}")
MODES = ("app", "workflow")


PROXY_REFUSAL = "not permitted through this proxy"


class GitHubError(RuntimeError):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def proxy_refusal(error: GitHubError) -> bool:
    """A cloud session's agent proxy refused the path: a 403 carrying the proxy's message (CP-2)."""
    return error.status == 403 and PROXY_REFUSAL in str(error)


# ---------------------------------------------------------------- key, settings and identity

def key_path() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "kanon" / "github-app.pem"


def load_key() -> bytes:
    """The App's private key as PEM bytes. Never printed or written by Kanon outside key_path()."""
    inline = os.environ.get("KANON_APP_KEY", "").strip()
    if inline:
        if "BEGIN" in inline:
            return (inline.replace("\\n", "\n") + "\n").encode()
        try:
            decoded = base64.b64decode(inline, validate=True)
        except ValueError:
            raise GitHubError("KANON_APP_KEY is neither a PEM key nor base64 of one") from None
        if b"BEGIN" not in decoded:
            raise GitHubError("KANON_APP_KEY is neither a PEM key nor base64 of one")
        return decoded
    path = Path(os.environ.get("KANON_APP_KEY_FILE") or key_path())
    if path.is_file():
        return path.read_bytes()
    raise GitHubError("no App key: set KANON_APP_KEY in the environment, or run kanon github setup on your computer")


def settings(root: Path) -> dict:
    try:
        data = tomllib.loads((root / "kanon" / "kanon.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}
    section = data.get("github", {})
    return section if isinstance(section, dict) else {}


def app_id(root: Path) -> str:
    value = str(settings(root).get("app_id") or os.environ.get("KANON_APP_ID", "")).strip()
    if not value:
        raise GitHubError("no App ID: add app_id to [github] in kanon/kanon.toml (or KANON_APP_ID)")
    return value


def repository(root: Path) -> str:
    """owner/name of the repository's GitHub remote."""
    url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True, text=True).stdout.strip()
    match = re.search(r"github\.com[:/]+([^/]+)/([^/]+?)(?:\.git)?/?$", url) or \
        re.search(r"/git/([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if not match:
        raise GitHubError(f"the origin remote is not a GitHub repository ({url or 'none'})")
    return f"{match.group(1)}/{match.group(2)}"


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def make_jwt(issuer: str, key_pem: bytes, now: int | None = None) -> str:
    """An RS256 JWT for the App, valid for 9 minutes (GitHub allows 10)."""
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    now = int(time.time()) if now is None else now
    header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}, separators=(",", ":")).encode())
    claims = _b64(json.dumps({"iat": now - 60, "exp": now + 540, "iss": issuer}, separators=(",", ":")).encode())
    try:
        key = serialization.load_pem_private_key(key_pem, password=None)
    except (ValueError, TypeError):
        raise GitHubError("the App key is not a valid RSA private key") from None  # K-414
    signature = key.sign(f"{header}.{claims}".encode(), padding.PKCS1v15(), hashes.SHA256())
    return f"{header}.{claims}.{_b64(signature)}"


# ---------------------------------------------------------------- HTTP

def _context() -> ssl.SSLContext:
    bundle = next((os.environ[v] for v in ("SSL_CERT_FILE", "REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE")
                   if os.environ.get(v) and Path(os.environ[v]).is_file()), None)
    return ssl.create_default_context(cafile=bundle)


def call(method: str, path: str, token: str | None = None, body: dict | None = None, kind: str = "token"):
    """One GitHub API call. Returns the decoded JSON (or None). Raises GitHubError with GitHub's message."""
    request = urllib.request.Request(API + path, method=method,
                                     data=json.dumps(body).encode() if body is not None else None)
    request.add_header("Accept", "application/vnd.github+json")
    request.add_header("X-GitHub-Api-Version", "2022-11-28")
    request.add_header("User-Agent", "kanon-engine")
    if token:
        request.add_header("Authorization", f"{'Bearer' if kind == 'jwt' else 'token'} {token}")
    if body is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, context=_context(), timeout=30) as response:
            raw = response.read()
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")
        try:
            detail = json.loads(detail).get("message", detail)
        except (ValueError, AttributeError):
            pass
        raise GitHubError(f"GitHub {method} {path}: {error.code} {detail}", error.code) from None
    except urllib.error.URLError as error:
        raise GitHubError(f"GitHub could not be reached: {error.reason}") from None
    return json.loads(raw) if raw else None


@dataclass
class Session:
    """The App signed in for one repository."""
    repo: str
    token: str = field(repr=False)  # never shown (K-410)
    installation: dict = field(default_factory=dict)
    app: dict = field(default_factory=dict)
    granted: dict = field(default_factory=dict)


def sign_in(root: Path) -> Session:
    issuer, key = app_id(root), load_key()
    repo = repository(root)
    jwt = make_jwt(issuer, key)
    try:
        app = call("GET", "/app", jwt, kind="jwt")
    except GitHubError as error:
        if not proxy_refusal(error):
            raise
        app = _app_from_settings(root, error)
    try:
        installation = call("GET", f"/repos/{repo}/installation", jwt, kind="jwt")
    except GitHubError as error:
        if app.get("source") == "kanon.toml" and error.status == 401:  # CP-1: the proxy also breaks the JWT
            raise GitHubError(f"{error}; this network's proxy refused GET /app and then rejected the App's JWT, so the "
                              "App cannot sign in here; use a session on the person's computer", 401) from None
        raise
    wanted = {k: v for k, v in PERMISSIONS.items() if k in (installation.get("permissions") or {})}
    grant = call("POST", f"/app/installations/{installation['id']}/access_tokens", jwt,
                 {"repositories": [repo.split("/", 1)[1]], "permissions": wanted}, kind="jwt")
    return Session(repo, grant["token"], installation, app, grant.get("permissions") or {})


def _app_from_settings(root: Path, refusal: GitHubError) -> dict:
    """The App record from `[github]` in kanon.toml, used when the proxy refuses `GET /app` (CP-2)."""
    configured = settings(root)
    missing = [k for k in ("app_id", "app_slug") if not str(configured.get(k, "")).strip()]
    if missing:
        raise GitHubError(f"{refusal}; add {' and '.join(missing)} to [github] in kanon/kanon.toml so Kanon can sign in "
                          "without it", refusal.status)
    slug = str(configured["app_slug"])
    return {"id": configured["app_id"], "slug": slug, "name": slug, "source": "kanon.toml"}


def check(root: Path) -> list[str]:
    """Lines describing the App's set-up, for `kanon github check`. Raises GitHubError when it fails."""
    session = sign_in(root)
    lines = [f"App: {session.app.get('name')} ({session.app.get('slug')}), ID {session.app.get('id')}",
             f"Installed on: {session.repo} (installation {session.installation.get('id')}, "
             f"{session.installation.get('repository_selection')} repositories)",
             "Token permissions: " + ", ".join(f"{k}: {v}" for k, v in sorted(session.granted.items()))]
    if session.app.get("source") == "kanon.toml":
        lines.insert(1, "App record from kanon/kanon.toml: GitHub refused GET /app through this network's proxy")
    missing = [k for k, v in PERMISSIONS.items() if session.granted.get(k) not in (v, "write")]
    extra = sorted(set(session.installation.get("permissions") or {}) - set(PERMISSIONS))
    if missing:
        lines.append("Missing permissions: " + ", ".join(missing))
    if "administration" in (session.installation.get("permissions") or {}):
        lines.append("Warning: the App has the Administration permission; remove it so it cannot change branch protection")
    if extra:
        lines.append("Other permissions (not used by Kanon): " + ", ".join(extra))
    configured = settings(root)
    slug = session.app.get("slug")
    try:
        if not isinstance(slug, str):
            raise GitHubError("GitHub returned no App slug")  # D-5
        bot_id: int | None = bot_user_id(slug)
    except GitHubError as error:
        bot_id = None
        lines.append(f"Bot user ID: could not be read ({error}); agents keep this computer's Git identity until "
                     "bot_user_id is set under [github] in kanon/kanon.toml")
    app_differs = str(configured.get("app_id", "")) != str(session.app.get("id")) or \
        configured.get("app_slug") != session.app.get("slug")
    if app_differs:
        block = ["[github]", f"app_id = {session.app.get('id')}", f'app_slug = "{session.app.get("slug")}"']
        block += [f"bot_user_id = {bot_id}"] if bot_id is not None else []
        lead = "Replace the [github] table in kanon/kanon.toml with:" if _has_github_table(root) \
            else "Add these lines to kanon/kanon.toml:"
        lines += [lead, "", *block]  # K-411; a paste never adds a second table (C-12)
    elif bot_id is not None and configured.get("bot_user_id") != bot_id:
        lines += ["Add or change this line under [github] in kanon/kanon.toml, so agents commit as the App:", "",
                  f"bot_user_id = {bot_id}"]
    return lines


def bot_user_id(slug: str) -> int:
    """The GitHub user ID of the App's bot user (`<slug>[bot]`), read from the public users API."""
    data = call("GET", f"/users/{slug}%5Bbot%5D")
    user_id = (data or {}).get("id")
    if isinstance(user_id, bool) or not isinstance(user_id, int) or user_id <= 0:
        raise GitHubError(f"GitHub returned no user ID for {slug}[bot]")
    return user_id


def _has_github_table(root: Path) -> bool:
    """True when kanon.toml defines `github` in any form: table, inline table or dotted keys (D-1)."""
    try:
        return "github" in tomllib.loads((root / "kanon" / "kanon.toml").read_text(encoding="utf-8"))
    except OSError:
        return False
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        return True  # unknown layout: never suggest adding a second table


def commit_identity(root: Path) -> dict[str, str]:
    """Git environment variables that author and commit as the App, or {} when bot_user_id is not set."""
    from kanon import sync as sync_module
    wanted, _ = sync_module.identity_setting(root)
    if not wanted:
        return {}
    name, email = wanted
    return {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email, "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email}


# ---------------------------------------------------------------- push and pull requests

def _app_git(root: Path, session: Session) -> tuple[dict[str, str], str, str]:
    """(environment, URL, header) for Git calls made as the App.

    The person's own Git configuration is ignored, so an `insteadOf` rule cannot send the call over
    SSH as the person (K-406); the token travels in the environment, not the command line (K-410).
    """
    inherited = {k: v for k, v in os.environ.items()  # K-11, K-19: no command-line config but the App's own
                 if k not in ("GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT")
                 and not re.fullmatch(r"GIT_CONFIG_(KEY|VALUE)_\d+", k)}  # B-8, B-14
    isolated = {**inherited, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    found = subprocess.run(["git", "config", "--get-regexp", r"^url\."], cwd=root, capture_output=True,
                           text=True, env=isolated)  # K-23, B-2: local, worktree and included files
    if found.returncode not in (0, 1):  # 1 is "no match"; anything else fails closed (B-8)
        raise GitHubError(f"could not read this repository's Git configuration: {found.stderr.strip()}")
    if found.stdout.strip():
        raise GitHubError("this repository's Git configuration rewrites URLs (url.*.insteadOf); remove it so the push "
                          "goes as the App, not as you")
    header = base64.b64encode(f"x-access-token:{session.token}".encode()).decode()
    env = {**inherited, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraHeader",
           "GIT_CONFIG_VALUE_0": f"Authorization: Basic {header}", "GIT_CONFIG_KEY_1": "credential.helper",
           "GIT_CONFIG_VALUE_1": ""}
    url = f"https://github.com/{session.repo}.git"
    resolved = subprocess.run(["git", "ls-remote", "--get-url", url], cwd=root, capture_output=True, text=True,
                              env=env).stdout.strip()
    if resolved != url:  # B-14: whatever the source, Git must reach the App's URL unchanged
        raise GitHubError("Git would rewrite the App's push URL here; remove the url.* setting so the push goes as the "
                          "App, not as you")
    return env, url, header


def push(root: Path, session: Session, branch: str) -> None:
    """Push a branch with the App's token; never forces."""
    if not re.fullmatch(r"kanon/[A-Za-z0-9._/-]+", branch):
        raise GitHubError(f"Kanon pushes only kanon/* branches, not {branch}")
    env, url, header = _app_git(root, session)
    result = subprocess.run(["git", "push", url, f"refs/heads/{branch}:refs/heads/{branch}"],
                            cwd=root, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        message = result.stderr.replace(session.token, "***").replace(header, "***").strip()
        raise GitHubError(f"push of {branch} failed: {message}")


def fetch(root: Path, session: Session, branch: str) -> str:
    """Fetch a kanon/* branch as the App into the local branch of the same name; returns its SHA.

    Used by the worker, whose `main` checkout keeps no credentials (CA-1). The local branch is
    overwritten, since the remote branch is the record; nothing from it is run.
    """
    if not SIGNAL.fullmatch(branch):
        raise GitHubError(f"the worker fetches only signal branches, not {branch!r}")
    env, url, header = _app_git(root, session)
    result = subprocess.run(["git", "fetch", "-q", url, f"+refs/heads/{branch}:refs/heads/{branch}"],
                            cwd=root, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        message = result.stderr.replace(session.token, "***").replace(header, "***").strip()
        raise GitHubError(f"fetch of {branch} failed: {message}")
    return _git(root, "rev-parse", f"refs/heads/{branch}")


def _pull_for(session: Session, head: str, base: str | None) -> dict | None:
    owner = session.repo.split("/")[0]
    into = f"&base={base}" if base else ""  # None: the open pull request from head into any base
    found = call("GET", f"/repos/{session.repo}/pulls?state=open&head={owner}:{head}{into}", session.token)
    return found[0] if found else None


def open_or_update(session: Session, head: str, base: str, title: str, body: str) -> dict:
    existing = _pull_for(session, head, base)
    if existing:
        return call("PATCH", f"/repos/{session.repo}/pulls/{existing['number']}", session.token,
                    {"title": title, "body": body})
    # New pull requests open as drafts (ADR-015); an update changes only the title and description.
    return call("POST", f"/repos/{session.repo}/pulls", session.token,
                {"title": title, "head": head, "base": base, "body": body, "draft": True,
                 "maintainer_can_modify": False})


MUTATIONS = {True: "convertPullRequestToDraft", False: "markPullRequestReadyForReview"}


def graphql(session: Session, query: str, variables: dict) -> dict:
    """One GraphQL call with the App's token. GitHub reports failures as `errors` with status 200."""
    answer = call("POST", "/graphql", session.token, {"query": query, "variables": variables}) or {}
    if answer.get("errors"):
        raise GitHubError("GitHub GraphQL: " + "; ".join(str(e.get("message", e)) for e in answer["errors"]))
    return answer.get("data") or {}


def set_draft(session: Session, number: int, draft: bool) -> str:
    """Return the App's own open pull request to draft, or mark it ready for review (ADR-015)."""
    pull = call("GET", f"/repos/{session.repo}/pulls/{number}", session.token) or {}
    if pull.get("merged_at") or pull.get("state") != "open":
        raise GitHubError(f"pull request #{number} is not open")
    author, bot = (pull.get("user") or {}).get("login", ""), f"{session.app.get('slug')}[bot]"
    if not session.app.get("slug") or author.lower() != bot.lower():
        raise GitHubError(f"pull request #{number} was opened by {author or 'someone else'}, not by the App; "
                          "Kanon changes only its own pull requests")
    wanted = "a draft" if draft else "ready for review"
    if bool(pull.get("draft")) == draft:
        return f"pull request #{number} is already {wanted}"
    if not pull.get("node_id"):
        raise GitHubError(f"GitHub gave no node ID for pull request #{number}")
    mutation = MUTATIONS[draft]
    graphql(session, f"mutation($id: ID!) {{ {mutation}(input: {{pullRequestId: $id}}) "
                     "{ pullRequest { number isDraft } } }", {"id": pull["node_id"]})
    return f"pull request #{number} is now {wanted}"


def find_pull(root: Path, session: Session, work: str) -> int:
    """The number of the work's open pull request: the cached one while it is open, else the open one
    from its plan branch into any base (so `pr --base` is found too)."""
    from kanon import branch as branches
    entry = read_cache(root).get(work)
    if entry:
        cached = call("GET", f"/repos/{session.repo}/pulls/{entry['number']}", session.token) or {}
        if cached.get("state") == "open" and not cached.get("merged_at"):
            return int(entry["number"])
    pull = _pull_for(session, branches.plan_branch(work), None)
    if not pull:
        raise GitHubError(f"no open pull request for {branches.plan_branch(work)}; run kanon github pr {work} first")
    return int(pull["number"])


def comment_review(session: Session, number: int, body: str) -> dict:
    """Reviewer notes as a comment-only review. Kanon never submits APPROVE or REQUEST_CHANGES."""
    return call("POST", f"/repos/{session.repo}/pulls/{number}/reviews", session.token, {"event": "COMMENT", "body": body})


def reviews(session: Session, number: int) -> list[dict]:
    return call("GET", f"/repos/{session.repo}/pulls/{number}/reviews?per_page=100", session.token) or []


# ---------------------------------------------------------------- description, without a model

def _section(text: str, name: str) -> list[str]:
    lines, out, inside = text.split("\n"), [], False
    for line in lines:
        if line.startswith("## "):
            inside = re.sub(r"^## (?:\d+\.\s+)?", "", line).strip() == name
            continue
        if inside:
            out.append(line)
    return out


def describe(root: Path, work_rel: str, text: str, plan_branch: str, base: str = "main") -> str:
    """The pull request description: items with their merge commits, review rounds and cost."""
    from kanon import branch as branches
    title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), work_rel)
    summary = " ".join(l[2:].replace("**Summary:**", "").strip() for l in text.split("\n")
                       if l.startswith("> **Summary:**"))
    work = branches.re.sub(r"^\d{4}-\d{2}-\d{2}-", "", Path(work_rel).stem)
    merges = subprocess.run(["git", "log", "--merges", "--format=%h %s", f"{base}..{plan_branch}"], cwd=root,
                            capture_output=True, text=True).stdout.splitlines()
    out = [MARKER, f"## {title}", "", summary, "", f"Work file: `{work_rel}`", "", "### Items", "",
           "| Item | Merge commit | Review |", "|---|---|---|"]
    for item in branches.items(text):
        merge = next((m.split()[0] for m in merges if re.search(rf"merge {re.escape(item)} into", m)), "not merged")
        out.append(f"| {item} | {merge} | {branches.review_state(text, item)[1]} |")
    review = [l for l in _section(text, "Review") if l.startswith("|")]
    cost = [l for l in _section(text, "Cost") if l.startswith("|")]
    out += ["", "### Review Rounds", "", *(review or ["Not yet reviewed."]), "", "### Cost", "",
            *(cost or ["Not recorded."]), "",
            f"Generated by `kanon github pr {work}` from the work file, without a model call. "
            "Merging this pull request is the approval (a code owner's review is required)."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- approvals read back

def approvals(review_list: list[dict], approvers: list[str], head_sha: str) -> list[dict]:
    """Reviews that decide: the latest by each listed approver, on the pull request's head commit."""
    allowed = {a.lower() for a in approvers}
    latest: dict[str, dict] = {}
    for review in review_list:
        user = (review.get("user") or {}).get("login", "")
        if user.lower() in allowed and review.get("state") in ("APPROVED", "CHANGES_REQUESTED"):
            latest[user.lower()] = review
    return [r for r in latest.values() if r.get("commit_id") == head_sha]


# ---------------------------------------------------------------- commands

CACHE = "kanon/local/pull-requests.json"
ON_MERGE = "Approved on merge of pull request"


def _git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                            env={**os.environ, **env} if env else None)
    if result.returncode != 0:
        raise GitHubError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()


def read_cache(root: Path) -> dict:
    try:
        data = json.loads((root / CACHE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def write_cache(root: Path, data: dict) -> None:
    path = root / CACHE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def _mark_on_merge(text: str, number: int, url: str, today: str, merged_items: list[str]) -> str:
    """Record that the pull request's merge is the approval (owner, 2026-11-20).

    The work stays `awaiting-approval` until the merge: the Desk and `kanon verify` read the merge
    commit from Git history (K-400, K-402). A fresh row is added after a change request (K-403).
    """
    from kanon import approve
    rows_now = approve.decision_rows(text)
    if rows_now and f"{ON_MERGE} #{number}" in rows_now[-1].decision:
        return text
    rows = [f"| {item} | {ON_MERGE} #{number} | {today} | {url}; a code owner's review is required to merge |"
            for item in merged_items] or \
           [f"| Result | {ON_MERGE} #{number} | {today} | {url}; a code owner's review is required to merge |"]
    head, lines = approve._split(text)
    for row in rows:
        approve._append_row(lines, row)
    if not merged_items:  # a single-item work file: the merge of this pull request decides it
        head = re.sub(r"^status: .*$", "status: awaiting-approval", head, count=1, flags=re.M)
        _decision_needed(lines, f"Review and merge pull request #{number} on GitHub; the merge is the approval.")
    return head + "\n".join(lines)


def _decision_needed(lines: list[str], text: str) -> None:
    for index, line in enumerate(lines):
        if line.startswith("> **Decision needed:**") or line.startswith("> **Decision:**"):
            end = index + 1
            while end < len(lines) and lines[end].startswith(">") and not lines[end].startswith("> **"):
                end += 1
            lines[index:end] = [f"> **Decision needed:** {text}"]
            return


def _mark_closed(text: str, number: int, url: str, today: str) -> str:
    """A pull request closed without merging reopens the work (K-401)."""
    from kanon import approve
    if f"Pull request #{number} closed without merging" in text:
        return text
    head, lines = approve._split(text)
    approve._append_row(lines, f"| Result | Pull request #{number} closed without merging | {today} | {url} |")
    head = re.sub(r"^status: .*$", "status: in-progress", head, count=1, flags=re.M)
    _decision_needed(lines, f"None yet; pull request #{number} was closed without merging.")
    return head + "\n".join(lines)


def open_pull_request(root: Path, work: str, base: str = "main", session: Session | None = None,
                      today: str | None = None) -> dict:
    """Push the plan branch and open or update its pull request into base. Returns the pull request."""
    import datetime as dt
    from kanon import branch as branches
    plan = branches.plan_branch(work)
    if _git(root, "symbolic-ref", "--short", "HEAD") != plan:
        raise GitHubError(f"switch to {plan} first (kanon branch start {work})")
    if _git(root, "status", "--porcelain", "--untracked-files=no"):
        raise GitHubError("the working tree has uncommitted changes; commit them first")
    session = session or sign_in(root)
    rel, text = branches.work_file(root, work)
    title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), work)
    push(root, session, plan)
    pull = open_or_update(session, plan, base, title, describe(root, rel, text, plan, base))
    merged = [i for i in branches.items(text)
              if re.search(rf"merge {re.escape(i)} into", _git(root, "log", "--merges", "--format=%s", f"{base}..{plan}"))]
    marked = _mark_on_merge(text, pull["number"], pull["html_url"], today or dt.date.today().isoformat(), merged)
    if marked != text:
        (root / rel).write_text(marked, encoding="utf-8", newline="\n")
        _git(root, "add", rel)
        _git(root, "commit", "-q", "-m", f"MODIFIED: {work} approved when pull request #{pull['number']} merges",
             env=commit_identity(root))  # authored as the App, so it never counts as the owner's (AC-1)
        push(root, session, plan)
        pull = open_or_update(session, plan, base, title, describe(root, rel, marked, plan, base))
    cache = read_cache(root)
    cache[work] = {"number": pull["number"], "url": pull["html_url"], "state": "open", "work": rel}
    write_cache(root, cache)
    return pull


def sync(root: Path, work: str, session: Session | None = None) -> list[str]:
    """Read the pull request back: merged state, and change requests from listed approvers."""
    from kanon import approve, branch as branches
    entry = read_cache(root).get(work)
    session = session or sign_in(root)
    plan = branches.plan_branch(work)
    pull = call("GET", f"/repos/{session.repo}/pulls/{entry['number']}", session.token) if entry else \
        _pull_for(session, plan, "main")
    if not pull:
        return [f"no pull request for {plan}"]
    cache = read_cache(root)
    lines = []
    if pull.get("merged_at"):
        cache.pop(work, None)
        lines.append(f"pull request #{pull['number']} was merged: the work is approved")
    elif pull.get("state") == "closed":
        import datetime as dt
        cache.pop(work, None)
        rel, text = branches.work_file(root, work)
        marked = _mark_closed(text, pull["number"], pull.get("html_url", ""), dt.date.today().isoformat())
        if marked != text:
            (root / rel).write_text(marked, encoding="utf-8", newline="\n")
        lines.append(f"pull request #{pull['number']} was closed without merging: {rel} reopened; commit the change")
    else:
        rel, text = branches.work_file(root, work)
        approvers = branches._approvers(root)
        for review in approvals(reviews(session, pull["number"]), approvers, pull["head"]["sha"]):
            user = review["user"]["login"]
            if review["state"] == "CHANGES_REQUESTED" and review["html_url"] not in text:
                approve.record(root, rel, user, approvers, changes=review.get("body") or "see the review",
                               github_review=review["html_url"])
                text = (root / rel).read_text(encoding="utf-8")
                lines.append(f"{user} requested changes: recorded in {rel}")
            elif review["state"] == "APPROVED":
                lines.append(f"{user} approved; merge the pull request on GitHub to complete the decision")
        cache[work] = {"number": pull["number"], "url": pull["html_url"], "state": "open",
                       "work": branches.work_file(root, work)[0]}
    write_cache(root, cache)
    return lines


# ---------------------------------------------------------------- workflow mode (ADR-017)

def mode(root: Path) -> str:
    """`app` (the default) or `workflow`, from `[github]` in the working tree's kanon.toml."""
    value = str(settings(root).get("mode") or "app")
    return value if value in MODES else "app"


def _fetch_main(root: Path) -> None:
    """Bring origin/main up to date with the person's own Git; failure leaves it as it was."""
    subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=root, capture_output=True, text=True,
                   env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def published_mode(root: Path) -> str:
    """The mode on origin/main after a fetch, so a plan branch cut before the switch sees it (P3, G-37).

    Without origin/main, the working tree's setting is used.
    """
    _fetch_main(root)
    shown = subprocess.run(["git", "show", "origin/main:kanon/kanon.toml"], cwd=root, capture_output=True, text=True)
    if shown.returncode != 0:
        return mode(root)
    try:
        section = tomllib.loads(shown.stdout).get("github", {})
    except tomllib.TOMLDecodeError:
        return mode(root)
    value = str(section.get("mode") or "app") if isinstance(section, dict) else "app"
    return value if value in MODES else "app"


WORKFLOW_MODE = ("this repository is in workflow mode: the Kanon workflows act as the App. Create the branch "
                 "kanon/{work}/plan to open the draft pull request, and kanon/{work}/ready at the plan branch's head "
                 "to finalise it")


def review_notes(rel: str, text: str) -> str:
    """The Review section's table, posted as the reviewer notes (ADR-007, ADR-017)."""
    rows = [l for l in _section(text, "Review") if l.startswith("|")]
    return "\n".join([NOTES, f"### Review Rounds from `{rel}`", "", *(rows or ["Not yet reviewed."]), "",
                      "Posted by the Kanon worker as a comment-only review; merging is the approval."]) + "\n"


def _refs(session: Session) -> dict[str, str]:
    """{branch: sha} of every kanon/* branch on GitHub whose name and SHA pass the patterns (P3, G-36)."""
    found = call("GET", f"/repos/{session.repo}/git/matching-refs/heads/kanon/", session.token) or []
    refs: dict[str, str] = {}
    for ref in found:
        name = str(ref.get("ref", "")).removeprefix("refs/heads/")
        sha = str((ref.get("object") or {}).get("sha", ""))
        if SIGNAL.fullmatch(name) and SHA.fullmatch(sha):
            refs[name] = sha
    return refs


def delete_branch(session: Session, branch: str) -> None:
    if not SIGNAL.fullmatch(branch) or not branch.endswith("/ready"):
        raise GitHubError(f"the worker deletes only ready signals, not {branch!r}")
    call("DELETE", f"/repos/{session.repo}/git/refs/heads/{branch}", session.token)


def _open_draft(root: Path, session: Session, work: str, sha: str) -> dict:
    """The open pull request from the work's plan branch, opened as a draft when there is none."""
    from kanon import branch as branches
    plan = branches.plan_branch(work)
    pull = _pull_for(session, plan, None)
    if pull:
        return pull
    rel, text = branches.work_file(root, work, ref=sha)
    title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), work)
    return open_or_update(session, plan, "main", title, describe(root, rel, text, sha, "origin/main"))


def record_commit(root: Path, work: str, sha: str, number: int, url: str, today: str) -> str | None:
    """Write the "Approved on merge" record on top of sha with Git plumbing, as the App (CA-1).

    Nothing is checked out and the `main` checkout's index is untouched: the blob, tree and commit
    are built in a temporary index, and refs/heads/kanon/<work>/plan moves only if it is still at
    sha. Returns the new SHA, or None when the work file already holds the row (P3, G-34).
    """
    import tempfile
    from kanon import branch as branches
    rel, text = branches.work_file(root, work, ref=sha)
    if f"{ON_MERGE} #{number}" in text:
        return None
    merges = _git(root, "log", "--merges", "--format=%s", f"origin/main..{sha}")
    merged = [i for i in branches.items(text) if re.search(rf"merge {re.escape(i)} into", merges)]
    marked = _mark_on_merge(text, number, url, today, merged)
    identity = commit_identity(root)
    if not identity:
        raise GitHubError("bot_user_id is missing from [github] in kanon/kanon.toml on main; the record commit "
                          "would not be authored as the App")
    blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=root, input=marked.encode("utf-8"),
                          capture_output=True)
    if blob.returncode != 0:
        raise GitHubError(blob.stderr.decode(errors="replace").strip() or "git hash-object failed")
    with tempfile.TemporaryDirectory() as scratch:
        index = {"GIT_INDEX_FILE": str(Path(scratch) / "index")}
        _git(root, "read-tree", sha, env=index)
        _git(root, "update-index", "--cacheinfo", f"100644,{blob.stdout.decode().strip()},{rel}", env=index)
        tree = _git(root, "write-tree", env=index)
    new = _git(root, "commit-tree", tree, "-p", sha, "-m",
               f"MODIFIED: {work} approved when pull request #{number} merges", env=identity)
    _git(root, "update-ref", f"refs/heads/{branches.plan_branch(work)}", new, sha)
    return new


def finalise(root: Path, session: Session, work: str, sha: str, today: str) -> list[str]:
    """Open the pull request if needed, record its merge as the approval, describe, post notes, mark ready."""
    from kanon import branch as branches
    plan = branches.plan_branch(work)
    if fetch(root, session, plan) != sha:
        return [f"{plan} moved after the ready signal; nothing done"]
    pull = _open_draft(root, session, work, sha)
    number, url = int(pull["number"]), pull.get("html_url", "")
    lines = []
    new = record_commit(root, work, sha, number, url, today)
    if new:
        push(root, session, plan)  # never forced: a session's push meanwhile makes this fail
        lines.append(f"{plan}: record commit {new[:7]} pushed as the App")
    head = new or sha
    rel, text = branches.work_file(root, work, ref=head)
    title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), work)
    open_or_update(session, plan, pull.get("base", {}).get("ref") or "main", title,
                   describe(root, rel, text, head, "origin/main"))
    notes = review_notes(rel, text)
    if any((r.get("body") or "").strip() == notes.strip() for r in reviews(session, number)):
        lines.append(f"pull request #{number}: these review notes are already posted")
    else:
        comment_review(session, number, notes)
        lines.append(f"pull request #{number}: review notes posted")
    lines.append(set_draft(session, number, False))
    return lines


def worker_ready(root: Path, session: Session, today: str | None = None) -> tuple[list[str], bool]:
    """Handle every waiting ready signal; each is deleted whatever the outcome (P2, G-18). (log, all ok)"""
    import datetime as dt
    from kanon import branch as branches
    today = today or dt.date.today().isoformat()
    refs, log, ok = _refs(session), [], True
    for branch, sha in sorted(refs.items()):
        work, kind = SIGNAL.fullmatch(branch).groups()
        if kind != "ready":
            continue
        plan = branches.plan_branch(work)
        try:
            if refs.get(plan) != sha:
                log.append(f"{branch}: stale signal ({plan} is not at {sha[:7]}); nothing done")
            else:
                log += finalise(root, session, work, sha, today)
        except (GitHubError, branches.BranchError, OSError) as error:
            ok = False
            log.append(f"{branch}: failed: {error}")
        try:
            delete_branch(session, branch)
            log.append(f"{branch}: deleted")
        except GitHubError as error:
            ok = False
            log.append(f"{branch}: could not be deleted: {error}")
    return log or ["no ready signals waiting"], ok


def worker(root: Path, action: str, branch: str | None = None, sha: str | None = None,
           session: Session | None = None, today: str | None = None) -> tuple[list[str], bool]:
    """`kanon github worker`: run from the main-only worker workflow (ADR-017). (log, all ok)

    Settings come only from root, the `main` checkout; branches are read only as data.
    """
    from kanon import branch as branches
    if mode(root) != "workflow":
        return ['[github] mode is not "workflow" on main; the worker does nothing'], True
    log: list[str] = []
    if action == "create":
        if not (branch and SIGNAL.fullmatch(branch) and sha and SHA.fullmatch(sha)):
            return [f"refused: {branch!r} at {sha!r} is not a signal branch and SHA"], True
    session = session or sign_in(root)
    ok = True
    if action == "create" and branch.endswith("/plan"):
        work = SIGNAL.fullmatch(branch).group(1)
        try:
            fetch(root, session, branch)
            pull = _open_draft(root, session, work, f"refs/heads/{branch}")
            log.append(f"{branch}: pull request #{pull['number']} is open")
        except (GitHubError, branches.BranchError, OSError) as error:
            ok = False
            log.append(f"{branch}: failed: {error}")
    swept, swept_ok = worker_ready(root, session, today)  # every run ends with the sweep (P3, G-31)
    return log + swept, ok and swept_ok


def protect(root: Path, approvers: list[str], branch: str = "main", run=subprocess.run) -> list[str]:
    """Branch protection with the person's own `gh` login (the App has no Administration permission)."""
    repo = repository(root)
    # Administrators may bypass so the owner can merge pull requests they authored; the App and agents
    # are not administrators and cannot use the owner's login (owner, 2026-11-23, K-404).
    rules = {"required_status_checks": None, "enforce_admins": False, "restrictions": None,
             "required_pull_request_reviews": {"required_approving_review_count": 1, "require_code_owner_reviews": True,
                                               "dismiss_stale_reviews": True, "require_last_push_approval": False},
             "allow_force_pushes": False, "allow_deletions": False, "required_linear_history": False}
    steps = [["gh", "api", "-X", "PUT", f"repos/{repo}/branches/{branch}/protection", "--input", "-"],
             ["gh", "api", "-X", "PATCH", f"repos/{repo}", "-F", "allow_squash_merge=false",
              "-F", "allow_rebase_merge=false", "-F", "allow_merge_commit=true"]]
    out = []
    owners = root / ".github" / "CODEOWNERS"
    if not owners.exists():
        owners.parent.mkdir(parents=True, exist_ok=True)
        owners.write_text("# Written by kanon github protect: approvers review every change.\n* "
                          + " ".join(f"@{a}" for a in approvers) + "\n", encoding="utf-8", newline="\n")
        out.append(".github/CODEOWNERS written; commit it through a pull request")
    for index, step in enumerate(steps):
        result = run(step, cwd=root, input=json.dumps(rules) if index == 0 else None, capture_output=True, text=True)
        if result.returncode != 0:
            raise GitHubError(f"{' '.join(step[:4])} failed: {result.stderr.strip()}")
    out.append(f"{branch} now needs a code owner's approving review; merge commits only")
    return out


def manifest(owner_name: str, redirect: str) -> dict:
    name = f"Kanon ({owner_name})"
    name = name if len(name) <= 34 else f"Kanon ({owner_name[:25]})"  # GitHub's App name limit (K-413)
    return {"name": name, "url": "https://github.com/Bwalker01/Kanon", "redirect_url": redirect,
            "public": False, "default_permissions": dict(PERMISSIONS), "default_events": [],
            "hook_attributes": {"url": "https://example.invalid/kanon", "active": False}}


def setup(root: Path, org: str | None = None, open_browser=None, port: int = 0, wait: float = 600) -> dict:
    """GitHub's App Manifest flow, on the person's computer: create, save the key, fill kanon.toml."""
    import html
    import http.server
    import threading
    import webbrowser
    import secrets
    open_browser = open_browser or webbrowser.open
    result: dict = {}
    state = secrets.token_urlsafe(24)  # only GitHub's answer to this form is accepted (K-409)

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(self.path).query)
            if self.path.startswith("/callback") and "code" in query and query.get("state", [""])[0] == state:
                result["code"] = query["code"][0]
                page = "<p>Kanon received GitHub's answer. You can close this tab.</p>"
            else:
                target = f"https://github.com/organizations/{org}/settings/apps/new" if org else \
                    "https://github.com/settings/apps/new"
                data = html.escape(json.dumps(manifest(org or repository(root).split("/")[0],
                                                       f"http://127.0.0.1:{server.server_port}/callback")))
                page = (f'<form id="f" method="post" action="{target}?state={state}"><input type="hidden" name="manifest" '
                        f'value="{data}"><button>Create the Kanon App on GitHub</button></form>'
                        '<script>document.getElementById("f").submit()</script>')
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page.encode())

    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    open_browser(f"http://127.0.0.1:{server.server_port}/")
    deadline = time.time() + wait
    while "code" not in result and time.time() < deadline:
        time.sleep(0.2)
    server.shutdown()
    server.server_close()
    if "code" not in result:
        raise GitHubError("no answer from GitHub within 10 minutes; run kanon github setup again")
    app = call("POST", f"/app-manifests/{result['code']}/conversions", None, {})
    path = key_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as handle:
        handle.write(app["pem"])
    try:
        bot_id: int | None = bot_user_id(app["slug"])
    except GitHubError:
        bot_id = None  # `kanon github check` prints the line to add later
    settings_path = root / "kanon" / "kanon.toml"
    text = settings_path.read_text(encoding="utf-8")
    problem = None
    try:
        new = github_table(text, int(app["id"]), app["slug"], bot_id)
    except ValueError as error:
        problem = str(error)  # the file is left as it is; the CLI prints the keys to set by hand (D-1, D-9)
    else:
        settings_path.write_text(new, encoding="utf-8", newline="\n")
    open_browser(f"https://github.com/apps/{app['slug']}/installations/new")
    return {"id": app["id"], "slug": app["slug"], "key": str(path), "bot_user_id": bot_id,
            "settings_written": problem is None, "settings_problem": problem}


def settings_by_hand(app: dict) -> list[str]:
    """What the person sets under [github] when `setup` could not update kanon.toml (D-8)."""
    lines = [f"app_id = {app['id']}", f'app_slug = "{app["slug"]}"']
    if app.get("bot_user_id"):
        lines.append(f"bot_user_id = {app['bot_user_id']}")
    else:
        lines.append("and remove any bot_user_id line: it belongs to an earlier App; `kanon github check` prints the new one")
    return lines


def github_table(text: str, app: int, slug: str, bot_id: int | None) -> str:
    """kanon.toml text with `[github]` holding this App's keys and every other key it already had.

    `app_id`, `app_slug` and `bot_user_id` are overwritten; when the bot ID is unknown, an existing
    `bot_user_id` is removed, since it belongs to an earlier App (C-23).
    """
    text = text.replace("\r\n", "\n")  # D-3
    values = {"app_id": str(app), "app_slug": f'"{slug}"'}
    if bot_id is not None:
        values["bot_user_id"] = str(bot_id)
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.fullmatch(r"\[\s*github\s*\]\s*(#.*)?", l)), None)
    if start is None:
        body = "\n".join(f"{k} = {v}" for k, v in values.items())
        return _checked((text.rstrip("\n") + "\n\n" if text.strip() else "") + "[github]\n" + body + "\n", values)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].lstrip().startswith("[")), len(lines))
    section, written = [], set()
    for line in lines[start + 1:end]:
        key = re.match(r"\s*([A-Za-z0-9_-]+)\s*=", line)
        name = key.group(1) if key else None
        if name in ("app_id", "app_slug", "bot_user_id"):
            if name in values and name not in written:
                section.append(f"{name} = {values[name]}")
                written.add(name)
            continue
        section.append(line)
    missing = [f"{k} = {v}" for k, v in values.items() if k not in written]
    insert = len(section)
    while insert > 0 and not section[insert - 1].strip():
        insert -= 1  # new keys go before the blank lines that end the table
    section[insert:insert] = missing
    return _checked("\n".join(lines[:start + 1] + section + lines[end:]), values)


def _checked(new: str, values: dict[str, str]) -> str:
    """Raise ValueError unless the rewrite is valid TOML holding exactly the App's keys (D-1)."""
    try:
        table = tomllib.loads(new).get("github")
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"kanon/kanon.toml could not be updated safely ({error})") from None
    expected = {k: tomllib.loads(f"v = {v}")["v"] for k, v in values.items()}
    if not isinstance(table, dict) or any(table.get(k) != v for k, v in expected.items()) \
            or ("bot_user_id" not in values and "bot_user_id" in table):
        raise ValueError("kanon/kanon.toml could not be updated safely: its [github] table has an unusual layout")
    return new
