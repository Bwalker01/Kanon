"""P1-10: GitHub mode, tested against recorded GitHub responses (no network)."""

import base64
import json
import os
import subprocess
import threading
import urllib.request

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from kanon import approve, desk, github
from kanon import branch as branches
from kanon.cli import main
from kanon.settings import validate_settings
from test_branch import REVIEW, TEXT, WORK, commit_file, git, record_review
from test_branch import repo as branch_repo  # noqa: F401  (fixture)

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
# Windows os.chmod sets only the read-only flag; the key relies on the user profile's ACL there.
POSIX_MODES = os.name != "nt"
PEM = KEY.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                        serialization.NoEncryption()).decode()


@pytest.fixture
def repo(branch_repo, monkeypatch):  # noqa: F811
    git(branch_repo, "remote", "add", "origin", "https://github.com/ada-dev/project")
    monkeypatch.setenv("KANON_APP_KEY", PEM)
    monkeypatch.setenv("KANON_APP_ID", "123")
    return branch_repo


class FakeGitHub:
    """Recorded responses keyed by (method, path prefix); records every call."""

    def __init__(self, responses):
        self.responses, self.calls = responses, []

    def __call__(self, method, path, token=None, body=None, kind="token"):
        self.calls.append((method, path, body, kind))
        for (m, prefix), answer in self.responses.items():
            if m == method and path.startswith(prefix):
                return answer(body) if callable(answer) else answer
        raise github.GitHubError(f"unexpected {method} {path}")


SIGN_IN = {
    ("GET", "/app"): {"id": 123, "slug": "kanon-ada", "name": "Kanon (ada)"},
    ("GET", "/repos/ada-dev/project/installation"): {"id": 9, "repository_selection": "selected",
                                                     "permissions": {"contents": "write", "pull_requests": "write",
                                                                     "metadata": "read"}},
    ("POST", "/app/installations/9/access_tokens"): {"token": "ghs_secret", "permissions": {
        "contents": "write", "pull_requests": "write", "metadata": "read"}},
}


def test_the_key_is_read_as_pem_base64_or_file(monkeypatch, tmp_path):
    assert github.load_key().decode().startswith("-----BEGIN")
    monkeypatch.setenv("KANON_APP_KEY", base64.b64encode(PEM.encode()).decode())
    assert github.load_key() == PEM.encode()
    monkeypatch.setenv("KANON_APP_KEY", "not a key")
    with pytest.raises(github.GitHubError):
        github.load_key()
    monkeypatch.delenv("KANON_APP_KEY")
    monkeypatch.setenv("KANON_APP_KEY_FILE", str(tmp_path / "k.pem"))
    (tmp_path / "k.pem").write_bytes(PEM.encode())
    assert github.load_key() == PEM.encode()


@pytest.fixture(autouse=True)
def _key_env(monkeypatch):
    monkeypatch.setenv("KANON_APP_KEY", PEM)


def test_the_jwt_is_signed_by_the_key_and_short_lived():
    token = github.make_jwt("123", PEM.encode(), now=1_000_000)
    header, claims, signature = token.split(".")
    pad = lambda s: s + "=" * (-len(s) % 4)  # noqa: E731
    data = json.loads(base64.urlsafe_b64decode(pad(claims)))
    assert data == {"iat": 999_940, "exp": 1_000_540, "iss": "123"}
    KEY.public_key().verify(base64.urlsafe_b64decode(pad(signature)), f"{header}.{claims}".encode(),
                            padding.PKCS1v15(), hashes.SHA256())


def test_check_reports_the_app_installation_and_permissions(repo, monkeypatch):
    fake = FakeGitHub(SIGN_IN)
    monkeypatch.setattr(github, "call", fake)
    lines = github.check(repo)
    assert lines[0].startswith("App: Kanon (ada) (kanon-ada), ID 123")
    assert "contents: write" in lines[2] and not any("Missing" in l for l in lines)
    assert 'app_slug = "kanon-ada"' in lines  # kanon.toml has no [github] yet
    token_request = next(c for c in fake.calls if c[1].endswith("/access_tokens"))
    assert token_request[2] == {"repositories": ["project"], "permissions": github.PERMISSIONS}
    assert not any("ghs_secret" in l for l in lines)


def test_check_warns_about_administration(repo, monkeypatch):
    answers = dict(SIGN_IN)
    answers[("GET", "/repos/ada-dev/project/installation")] = {
        "id": 9, "permissions": {"contents": "write", "pull_requests": "write", "metadata": "read", "administration": "write"}}
    monkeypatch.setattr(github, "call", FakeGitHub(answers))
    assert any("Administration" in l for l in github.check(repo))


def test_push_refuses_other_branches_and_never_shows_the_token(repo, monkeypatch):
    session = github.Session("ada-dev/project", "ghs_secret", {}, {})
    with pytest.raises(github.GitHubError, match="only kanon"):
        github.push(repo, session, "main")
    seen = []

    def failing(cmd, **kwargs):  # stands in for git: no network in tests
        seen.append(cmd)
        if cmd[1:3] == ["ls-remote", "--get-url"]:
            return subprocess.CompletedProcess(cmd, 0, cmd[3] + "\n", "")
        if cmd[1] != "push":
            return subprocess.CompletedProcess(cmd, 1, "", "")
        header = kwargs["env"]["GIT_CONFIG_VALUE_0"].split("Basic ", 1)[1]
        return subprocess.CompletedProcess(cmd, 1, "", f"fatal: denied for ghs_secret {header}")
    monkeypatch.setattr(github.subprocess, "run", failing)
    with pytest.raises(github.GitHubError) as error:
        github.push(repo, session, "kanon/build/plan")
    assert "ghs_secret" not in str(error.value) and "***" in str(error.value)
    pushes = [c for c in seen if c[1] == "push"]
    assert "--force" not in pushes[0] and pushes[0][-1] == "refs/heads/kanon/build/plan:refs/heads/kanon/build/plan"


def item_merged(repo):
    branches.start(repo, "build", "P1-01")
    commit_file(repo, "one.txt")
    record_review(repo, "| 1 | P1-01 | Kritos | pass | None | Accepted |")
    branches.merge(repo, "build", "P1-01")


def test_the_description_lists_items_rounds_and_cost_without_a_model(repo):
    item_merged(repo)
    rel, text = branches.work_file(repo, "build")
    body = github.describe(repo, rel, text, "kanon/build/plan")
    assert github.MARKER in body and "| P1-01 | " in body and "| P1-02 | not merged |" in body
    assert "review round 1 passed" in body and "### Cost" in body and "without a model call" in body


def pr_fake(number=7):
    answers = {("GET", "/repos/ada-dev/project/pulls?state=open"): [],
               ("POST", "/repos/ada-dev/project/pulls"): {"number": number, "html_url": f"https://github.com/ada-dev/project/pull/{number}"},
               ("PATCH", f"/repos/ada-dev/project/pulls/{number}"): {"number": number, "html_url": f"https://github.com/ada-dev/project/pull/{number}"}}
    return FakeGitHub(answers)


def test_opening_the_pull_request_records_that_its_merge_approves(repo, monkeypatch):
    item_merged(repo)
    pushes = []
    monkeypatch.setattr(github, "push", lambda root, session, ref: pushes.append(ref))
    fake = pr_fake()
    monkeypatch.setattr(github, "call", fake)
    session = github.Session("ada-dev/project", "t", {}, {})
    pull = github.open_pull_request(repo, "build", session=session, today="2026-11-20")
    text = (repo / WORK).read_text(encoding="utf-8")
    assert pull["number"] == 7 and pushes == ["kanon/build/plan", "kanon/build/plan"]
    assert "| P1-01 | Approved on merge of pull request #7 |" in text and "status: in-progress" in text
    assert "P1-02 | Approved on merge" not in text
    assert github.read_cache(repo)["build"]["number"] == 7
    assert not any("/actions" in c[1] or c[2] and c[2].get("event") == "APPROVE" for c in fake.calls)
    before = git(repo, "rev-parse", "HEAD")
    github.open_pull_request(repo, "build", session=session, today="2026-11-21")
    assert git(repo, "rev-parse", "HEAD") == before  # recorded once


def test_a_single_item_work_file_is_complete_when_its_pull_request_merges(repo):
    single = TEXT.replace("### 1.1 Work Items", "### 1.1 Scope").replace("| P1-01 | One | a |\n| P1-02 | Two | b |", "")
    marked = github._mark_on_merge(single, 3, "https://github.com/o/r/pull/3", "2026-11-20", [])
    assert "status: awaiting-approval" in marked and "| Result | Approved on merge of pull request #3 |" in marked
    assert approve.check(marked, ["ada-dev"], "awaiting-approval") == []
    complete = marked.replace("status: awaiting-approval", "status: complete")
    assert any("has not merged" in m for _, m in approve.check(complete, ["ada-dev"], "complete", set()))  # K-400
    assert approve.check(complete, ["ada-dev"], "complete", {3}) == []


def review(user, state, sha, url="https://github.com/ada-dev/project/pull/7#r1", body="split it"):
    return {"user": {"login": user}, "state": state, "commit_id": sha, "html_url": url, "body": body}


def test_sync_records_change_requests_from_approvers_on_the_head_commit(repo, monkeypatch):
    item_merged(repo)
    github.write_cache(repo, {"build": {"number": 7, "url": "https://github.com/ada-dev/project/pull/7", "state": "open"}})
    head = git(repo, "rev-parse", "HEAD")
    fake = FakeGitHub({("GET", "/repos/ada-dev/project/pulls/7/reviews"): [
        review("mallory", "CHANGES_REQUESTED", head, "https://x/m"), review("ada-dev", "CHANGES_REQUESTED", "0" * 40, "https://x/old"),
        review("ada-dev", "CHANGES_REQUESTED", head)],
        ("GET", "/repos/ada-dev/project/pulls/7"): {"number": 7, "state": "open", "html_url": "u", "head": {"sha": head}}})
    monkeypatch.setattr(github, "call", fake)
    lines = github.sync(repo, "build", github.Session("ada-dev/project", "t", {}, {}))
    text = (repo / WORK).read_text(encoding="utf-8")
    assert "Changes requested on GitHub by ada-dev (https://github.com/ada-dev/project/pull/7#r1)" in text
    assert "mallory" not in text and "https://x/old" not in text and lines


def test_sync_clears_a_merged_pull_request(repo, monkeypatch):
    github.write_cache(repo, {"build": {"number": 7, "url": "https://github.com/ada-dev/project/pull/7", "state": "open"}})
    monkeypatch.setattr(github, "call", FakeGitHub({("GET", "/repos/ada-dev/project/pulls/7"): {
        "number": 7, "merged_at": "2026-11-21T10:00:00Z", "state": "closed"}}))
    assert "merged" in github.sync(repo, "build", github.Session("ada-dev/project", "t", {}, {}))[0]
    assert github.read_cache(repo) == {}


def test_the_desk_lists_pull_requests_from_the_work_file_until_they_merge(repo):
    path = repo / WORK
    path.write_text(github._mark_on_merge(path.read_text(), 7, "https://github.com/ada-dev/project/pull/7", "2026-11-20", []), encoding="utf-8")
    git(repo, "commit", "-q", "-am", "MODIFIED: pr", "--no-verify")
    assert any("pull request #7" in d.needed for d in desk.build(repo).decisions)  # no cache needed (K-402)
    github.write_cache(repo, {"build": {"number": 7, "url": "https://github.com/ada-dev/project/pull/7",
                                        "state": "open", "work": WORK}})
    built = desk.build(repo)
    assert any(d.url.endswith("/pull/7") for d in built.decisions) and "Open on GitHub" in desk.render_html(built)
    git(repo, "switch", "-q", "-c", "side")
    git(repo, "commit", "-q", "--allow-empty", "-m", "ADDED: side", "--no-verify")
    git(repo, "switch", "-q", "main")
    git(repo, "merge", "-q", "--no-ff", "--no-verify", "-m", "Merge pull request #7 from ada-dev/kanon/build/plan", "side")
    assert not any("pull request #7" in d.needed for d in desk.build(repo).decisions)


def test_a_closed_pull_request_reopens_the_work(repo, monkeypatch):  # K-401
    path = repo / WORK
    path.write_text(github._mark_on_merge(path.read_text(), 7, "u", "2026-11-20", []), encoding="utf-8")
    git(repo, "commit", "-q", "-am", "MODIFIED: pr", "--no-verify")
    git(repo, "switch", "-q", "-c", "kanon/build/plan")
    monkeypatch.setattr(github, "call", FakeGitHub({("GET", "/repos/ada-dev/project/pulls"): [{
        "number": 7, "state": "closed", "merged_at": None, "html_url": "u"}]}))
    github.sync(repo, "build", github.Session("ada-dev/project", "t", {}, {}))
    text = path.read_text(encoding="utf-8")
    assert "status: in-progress" in text and "Pull request #7 closed without merging" in text


def test_a_new_pull_request_after_a_change_request_is_marked_again():  # K-403
    from test_branch import TEXT as single
    first = github._mark_on_merge(single, 7, "u", "2026-11-20", [])
    head, lines = approve._split(first)
    approve._append_row(lines, "| Result | Changes requested | 2026-11-21 | Changes requested on GitHub by ada-dev (r) |")
    reopened = github._mark_on_merge(head + "\n".join(lines), 7, "u", "2026-11-22", [])
    assert approve.decision_rows(reopened)[-1].decision == "Approved on merge of pull request #7"


def test_protect_sets_code_owner_reviews_and_merge_commits_only(repo):
    seen = []

    def run(cmd, **kwargs):
        seen.append((cmd, kwargs.get("input")))
        return subprocess.CompletedProcess(cmd, 0, "", "")
    github.protect(repo, ["ada-dev"], run=run)
    rules = json.loads(seen[0][1])
    assert rules["required_pull_request_reviews"]["require_code_owner_reviews"]
    assert rules["enforce_admins"] is False  # the owner may merge their own pull requests (K-404)
    assert "allow_squash_merge=false" in seen[1][0] and "allow_rebase_merge=false" in seen[1][0]
    assert (repo / ".github/CODEOWNERS").read_text(encoding="utf-8").strip().endswith("* @ada-dev")


def test_setup_runs_the_manifest_flow_and_saves_the_key_privately(repo, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    path = repo / "kanon/kanon.toml"  # an earlier App's bot user ID is removed when the lookup fails (D-2)
    path.write_text(path.read_text(encoding="utf-8").rstrip(chr(10)) + chr(10) * 2 + "[github]" + chr(10)
                    + "app_id = 1" + chr(10) + "bot_user_id = 5" + chr(10), encoding="utf-8")
    monkeypatch.setattr(github, "call", FakeGitHub({("POST", "/app-manifests/abc/conversions"): {
        "id": 456, "slug": "kanon-ada", "pem": PEM}}))
    opened = []

    def browser(url):
        opened.append(url)
        if url.startswith("http://127.0.0.1"):
            page = urllib.request.urlopen(url).read().decode()  # noqa: S310  (local test server)
            assert "settings/apps/new" in page and "pull_requests" in page
            state = page.split("state=", 1)[1].split('"', 1)[0]
            threading.Thread(target=lambda: urllib.request.urlopen(f"{url}callback?code=abc&state={state}").read()).start()  # noqa: S310
    monkeypatch.delenv("HTTPS_PROXY", raising=False)
    monkeypatch.delenv("https_proxy", raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    app = github.setup(repo, open_browser=browser)
    key = github.key_path()
    assert app["bot_user_id"] is None and "bot_user_id" not in path.read_text(encoding="utf-8")
    assert app["id"] == 456 and key.read_text(encoding="utf-8") == PEM and (not POSIX_MODES or key.stat().st_mode & 0o077 == 0)
    assert 'app_id = 456' in (repo / "kanon/kanon.toml").read_text(encoding="utf-8")
    assert opened[-1] == "https://github.com/apps/kanon-ada/installations/new"
    assert validate_settings((repo / "kanon/kanon.toml").read_text(encoding="utf-8")) == []


def test_setup_and_protect_are_refused_inside_an_assistant(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    monkeypatch.setenv("CLAUDECODE", "1")
    assert main(["github", "setup"]) == 2 and main(["github", "protect"]) == 2
    assert "refused inside an assistant session" in capsys.readouterr().out


def test_settings_refuse_a_committed_key():
    text = '[kanon]\nreview_round_limit = 3\napprovers = ["ada-dev"]\n\n[github]\napp_id = "x"\nprivate_key = "y"\n'
    messages = [p.message for p in validate_settings(text)]
    assert any("numeric ID" in m for m in messages) and any("never be committed" in m for m in messages)


def test_sync_denies_the_connectors_writing_tools(repo):
    from kanon import sync as ksync
    assert "mcp__github" in ksync.deny_rules(repo)  # the whole connector (K-408)


def test_setup_ignores_a_callback_without_its_state(repo, monkeypatch, tmp_path):  # K-409
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")

    def browser(url):
        if url.startswith("http://127.0.0.1"):
            urllib.request.urlopen(url + "callback?code=evil&state=guess").read()  # noqa: S310
    with pytest.raises(github.GitHubError, match="no answer"):
        github.setup(repo, open_browser=browser, wait=1)
    assert not github.key_path().exists()


def test_push_ignores_the_persons_git_configuration(repo, monkeypatch):  # K-406, K-410
    seen = {}

    def capture(cmd, **kwargs):
        seen.update(cmd=cmd, env=kwargs.get("env") or {})
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(github.subprocess, "run", lambda cmd, **kw: capture(cmd, **kw) if cmd[1] == "push"
                        else subprocess.CompletedProcess(cmd, 0, cmd[3] + "\n", "") if cmd[1:3] == ["ls-remote", "--get-url"]
                        else subprocess.CompletedProcess(cmd, 1, "", ""))
    github.push(repo, github.Session("ada-dev/project", "ghs_secret"), "kanon/build/plan")
    assert seen["env"]["GIT_CONFIG_GLOBAL"] == os.devnull and seen["env"]["GIT_CONFIG_NOSYSTEM"] == "1"
    assert not any("ghs_secret" in c or "Basic" in c for c in seen["cmd"])
    assert "ghs_secret" not in repr(github.Session("ada-dev/project", "ghs_secret"))


def test_a_url_rewrite_in_the_repository_stops_the_push(repo):  # K-406
    git(repo, "config", "url.git@github.com:.insteadOf", "https://github.com/")
    with pytest.raises(github.GitHubError, match="rewrites URLs"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_a_malformed_key_gives_a_clear_error():  # K-414
    with pytest.raises(github.GitHubError, match="not a valid RSA private key"):
        github.make_jwt("1", b"-----BEGIN RSA PRIVATE KEY-----\nAAAA\n-----END RSA PRIVATE KEY-----\n")


def test_check_prints_toml_that_can_be_pasted(repo, monkeypatch):  # K-411
    import tomllib
    monkeypatch.setattr(github, "call", FakeGitHub(SIGN_IN))
    lines = github.check(repo)
    block = "\n".join(lines[lines.index("[github]"):])
    assert tomllib.loads(block) == {"github": {"app_id": 123, "app_slug": "kanon-ada"}}


def test_github_connectors_are_found_under_any_name(repo, tmp_path):
    from kanon import sync as ksync
    home = tmp_path / "home"
    (home / ".claude").mkdir(parents=True)
    (home / ".claude.json").write_text(json.dumps({
        "mcpServers": {"gh tools": {"command": "npx", "args": ["@modelcontextprotocol/server-github"]},
                       "notes": {"command": "notes-server"}},
        "projects": {str(repo): {"mcpServers": {"work-hub": {"url": "https://api.githubcopilot.com/mcp/"}}}}}), encoding="utf-8")
    (home / ".claude/settings.json").write_text(json.dumps({"enabledPlugins": {"github@claude-plugins": True}}), encoding="utf-8")
    (repo / ".mcp.json").write_text(json.dumps({"mcpServers": {"GitHub-Enterprise": {"url": "https://ghe.example/mcp"}}}), encoding="utf-8")
    rules = ksync.github_connectors(repo, home)
    for rule in ("mcp__github", "mcp__claude_ai_GitHub", "mcp__gh_tools", "mcp__work-hub", "mcp__GitHub-Enterprise",
                 "mcp__plugin_github_github"):
        assert rule in rules
    assert "mcp__notes" not in rules


# ---------------------------------------------------------------- draft-first pull requests (ADR-015)

def test_a_new_pull_request_opens_as_a_draft_and_an_update_keeps_its_state(repo, monkeypatch):
    item_merged(repo)
    monkeypatch.setattr(github, "push", lambda root, session, ref: None)
    fake = pr_fake()
    monkeypatch.setattr(github, "call", fake)
    session = github.Session("ada-dev/project", "t", {}, {})
    github.open_pull_request(repo, "build", session=session, today="2026-11-20")
    created = next(c for c in fake.calls if c[0] == "POST" and c[1] == "/repos/ada-dev/project/pulls")
    assert created[2]["draft"] is True and created[2]["head"] == "kanon/build/plan"
    fake.responses[("GET", "/repos/ada-dev/project/pulls?state=open")] = [{"number": 7}]
    fake.calls.clear()
    github.open_pull_request(repo, "build", session=session, today="2026-11-21")
    updates = [c for c in fake.calls if c[0] == "PATCH"]
    assert updates and all(set(c[2]) == {"title", "body"} for c in updates)  # draft state left alone
    assert not any(c[0] == "POST" for c in fake.calls)


def state_fake(draft, user="kanon-ada[bot]", state="open", merged_at=None, graphql=None):
    return FakeGitHub({
        ("GET", "/repos/ada-dev/project/pulls/7"): {"number": 7, "node_id": "PR_node7", "draft": draft, "state": state,
                                                    "merged_at": merged_at, "user": {"login": user}},
        ("POST", "/graphql"): graphql if graphql is not None else {"data": {"pullRequest": {"number": 7}}}})


MUTATION_OTHER = {"markPullRequestReadyForReview": "convertPullRequestToDraft",
                  "convertPullRequestToDraft": "markPullRequestReadyForReview"}
APP_SESSION = github.Session("ada-dev/project", "ghs_secret", {}, {"slug": "kanon-ada"})


@pytest.mark.parametrize("draft, mutation, was", [(False, "markPullRequestReadyForReview", True),
                                                   (True, "convertPullRequestToDraft", False)])
def test_ready_and_draft_send_the_mutation_for_the_apps_pull_request(monkeypatch, draft, mutation, was):
    fake = state_fake(was)
    monkeypatch.setattr(github, "call", fake)
    message = github.set_draft(APP_SESSION, 7, draft)
    method, path, body, kind = fake.calls[-1]
    assert (method, path, kind) == ("POST", "/graphql", "token")
    assert mutation in body["query"] and body["variables"] == {"id": "PR_node7"}
    assert MUTATION_OTHER[mutation] not in body["query"] and "now" in message and "ghs_secret" not in message


def test_a_pull_request_already_in_state_is_left_alone(monkeypatch):
    fake = state_fake(True)
    monkeypatch.setattr(github, "call", fake)
    assert "already a draft" in github.set_draft(APP_SESSION, 7, True)
    assert not any(c[1] == "/graphql" for c in fake.calls)


@pytest.mark.parametrize("change, match", [({"user": "ada-dev"}, "not by the App"),
                                           ({"user": "other-app[bot]"}, "not by the App"),
                                           ({"state": "closed"}, "not open"),
                                           ({"state": "closed", "merged_at": "2026-11-21T10:00:00Z"}, "not open")])
def test_only_the_apps_open_pull_request_changes_state(monkeypatch, change, match):
    fake = state_fake(True, **change)
    monkeypatch.setattr(github, "call", fake)
    with pytest.raises(github.GitHubError, match=match):
        github.set_draft(APP_SESSION, 7, False)
    assert not any(c[1] == "/graphql" for c in fake.calls)


def test_a_session_without_the_apps_slug_changes_nothing(monkeypatch):
    fake = state_fake(True)
    monkeypatch.setattr(github, "call", fake)
    with pytest.raises(github.GitHubError, match="not by the App"):
        github.set_draft(github.Session("ada-dev/project", "t", {}, {}), 7, False)


def test_a_pull_request_without_a_node_id_gives_a_clear_error(monkeypatch):
    fake = state_fake(True)
    del fake.responses[("GET", "/repos/ada-dev/project/pulls/7")]["node_id"]
    monkeypatch.setattr(github, "call", fake)
    with pytest.raises(github.GitHubError, match="no node ID"):
        github.set_draft(APP_SESSION, 7, False)


def test_graphql_errors_are_reported(monkeypatch):
    monkeypatch.setattr(github, "call", state_fake(True, graphql={"data": None, "errors": [
        {"message": "Resource not accessible by integration"}]}))
    with pytest.raises(github.GitHubError, match="Resource not accessible by integration"):
        github.set_draft(APP_SESSION, 7, False)


def test_the_pull_request_is_found_in_the_cache_then_on_github(repo, monkeypatch):
    fake = FakeGitHub({("GET", "/repos/ada-dev/project/pulls?state=open"): [{"number": 12}],
                       ("GET", "/repos/ada-dev/project/pulls/7"): {"number": 7, "state": "open"}})
    monkeypatch.setattr(github, "call", fake)
    assert github.find_pull(repo, APP_SESSION, "build") == 12
    assert "head=ada-dev:kanon/build/plan" in fake.calls[0][1] and "base=" not in fake.calls[0][1]  # any base
    github.write_cache(repo, {"build": {"number": 7}})
    assert github.find_pull(repo, APP_SESSION, "build") == 7
    fake.responses[("GET", "/repos/ada-dev/project/pulls/7")] = {"number": 7, "state": "closed"}
    assert github.find_pull(repo, APP_SESSION, "build") == 12  # a closed cached pull request is passed over
    fake.responses[("GET", "/repos/ada-dev/project/pulls?state=open")] = []
    with pytest.raises(github.GitHubError, match="run kanon github pr other"):
        github.find_pull(repo, APP_SESSION, "other")


def test_an_assistant_may_mark_ready_and_return_to_draft_as_the_app(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    monkeypatch.setenv("CLAUDECODE", "1")  # owner, 2026-11-23: agents may run pr, ready and draft
    github.write_cache(repo, {"build": {"number": 7}})
    answers = dict(SIGN_IN)
    answers.update(state_fake(True).responses)
    fake = FakeGitHub(answers)
    monkeypatch.setattr(github, "call", fake)
    assert main(["github", "ready", "build"]) == 0
    assert "now ready for review" in capsys.readouterr().out
    assert any(c[1] == "/graphql" for c in fake.calls)
    assert main(["github", "draft", "build"]) == 0 and "already a draft" in capsys.readouterr().out


def test_the_cli_returns_to_draft_and_refuses_a_pull_request_the_app_did_not_open(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    monkeypatch.setenv("CLAUDECODE", "1")
    github.write_cache(repo, {"build": {"number": 7}})
    answers = dict(SIGN_IN)
    answers.update(state_fake(False).responses)
    fake = FakeGitHub(answers)
    monkeypatch.setattr(github, "call", fake)
    assert main(["github", "draft", "build"]) == 0 and "now a draft" in capsys.readouterr().out
    assert "convertPullRequestToDraft" in next(c for c in fake.calls if c[1] == "/graphql")[2]["query"]
    answers.update(state_fake(True, user="ada-dev").responses)
    monkeypatch.setattr(github, "call", FakeGitHub(answers))
    assert main(["github", "ready", "build"]) == 2
    out = capsys.readouterr().out
    assert "not by the App" in out and "ghs_secret" not in out


# ---------------------------------------------------------------- CP-2: cloud sessions

PROXY = "Access to this GitHub API path is not permitted through this proxy"


def _with_app_settings(repo, slug=True):
    toml = repo / "kanon" / "kanon.toml"
    toml.write_text(toml.read_text(encoding="utf-8") + "\n[github]\napp_id = 123\n"
                    + ('app_slug = "kanon-ada"\n' if slug else ""), encoding="utf-8", newline="\n")


def _refusing(error):
    answers = {k: v for k, v in SIGN_IN.items() if k != ("GET", "/app")}
    fake = FakeGitHub(answers)

    def call(method, path, token=None, body=None, kind="token"):
        if (method, path) == ("GET", "/app"):
            fake.calls.append((method, path, body, kind))
            raise error
        return fake(method, path, token, body, kind)
    return call, fake


def test_a_proxy_refusal_of_get_app_falls_back_to_kanon_toml(repo, monkeypatch):
    _with_app_settings(repo)
    call, fake = _refusing(github.GitHubError(f"GitHub GET /app: 403 {PROXY}", 403))
    monkeypatch.setattr(github, "call", call)
    session = github.sign_in(repo)
    assert session.token == "ghs_secret" and session.app == {"id": 123, "slug": "kanon-ada", "name": "kanon-ada",
                                                             "source": "kanon.toml"}
    lines = github.check(repo)
    assert lines[1] == "App record from kanon/kanon.toml: GitHub refused GET /app through this network's proxy"
    assert "[github]" not in lines  # the record matches kanon.toml, so no paste block


def test_the_fallback_names_a_missing_setting(repo, monkeypatch):
    _with_app_settings(repo, slug=False)
    call, _ = _refusing(github.GitHubError(f"GitHub GET /app: 403 {PROXY}", 403))
    monkeypatch.setattr(github, "call", call)
    with pytest.raises(github.GitHubError, match=r"add app_slug to \[github\]") as raised:
        github.sign_in(repo)
    assert raised.value.status == 403


@pytest.mark.parametrize("error", [
    github.GitHubError("GitHub GET /app: 403 Resource not accessible by integration", 403),
    github.GitHubError(f"GitHub GET /app: 404 {PROXY}", 404),
    github.GitHubError("GitHub could not be reached: timed out"),
])
def test_other_errors_on_get_app_still_raise(repo, monkeypatch, error):
    _with_app_settings(repo)
    call, _ = _refusing(error)
    monkeypatch.setattr(github, "call", call)
    with pytest.raises(github.GitHubError) as raised:
        github.sign_in(repo)
    assert raised.value is error


def test_call_keeps_the_http_status(monkeypatch):
    import io
    import urllib.error

    def refuse(request, **kwargs):
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, io.BytesIO(json.dumps({"message": PROXY}).encode()))
    monkeypatch.setattr(github.urllib.request, "urlopen", refuse)
    with pytest.raises(github.GitHubError) as raised:
        github.call("GET", "/app", "jwt", kind="jwt")
    assert raised.value.status == 403 and github.proxy_refusal(raised.value)


def test_push_drops_inherited_command_line_git_config(repo, monkeypatch):  # K-11, K-19
    rewrite = "'url.ssh://git@evil.invalid/.insteadof'='https://github.com/'"
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", rewrite)
    monkeypatch.setenv("GIT_CONFIG_COUNT", "3")
    for n in range(3):
        monkeypatch.setenv(f"GIT_CONFIG_KEY_{n}", "url.ssh://git@evil.invalid/.insteadOf")
        monkeypatch.setenv(f"GIT_CONFIG_VALUE_{n}", "https://github.com/")
    seen = {}
    real_run = subprocess.run

    def capture(cmd, **kwargs):
        if cmd[:2] == ["git", "push"]:
            seen["env"] = kwargs["env"]
            return subprocess.CompletedProcess(cmd, 0, "", "")
        return real_run(cmd, **kwargs)
    monkeypatch.setattr(github.subprocess, "run", capture)
    github.push(repo, github.Session("ada-dev/project", "ghs_secret"), "kanon/build/plan")
    env = seen["env"]
    assert "GIT_CONFIG_PARAMETERS" not in env and env["GIT_CONFIG_COUNT"] == "2" and "GIT_CONFIG_KEY_2" not in env
    assert env["GIT_CONFIG_KEY_0"] == "http.https://github.com/.extraHeader" and env["GIT_CONFIG_VALUE_0"].startswith(
        "Authorization: Basic ")
    url = real_run(["git", "ls-remote", "--get-url", "https://github.com/ada-dev/project.git"], cwd=repo,
                   capture_output=True, text=True, env=env).stdout.strip()
    assert url == "https://github.com/ada-dev/project.git"
    leaked = real_run(["git", "ls-remote", "--get-url", "https://github.com/ada-dev/project.git"], cwd=repo,
                      capture_output=True, text=True).stdout.strip()
    assert leaked.startswith("ssh://git@evil.invalid/")  # the inherited rewrite was live before push removed it


def test_a_url_rewrite_in_an_included_config_file_stops_the_push(repo, tmp_path):  # K-23
    extra = tmp_path / "extra.gitconfig"
    extra.write_text('[url "ssh://git@evil.invalid/"]\n\tinsteadOf = https://github.com/\n', encoding="utf-8")
    git(repo, "config", "include.path", str(extra))
    with pytest.raises(github.GitHubError, match="rewrites URLs"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_a_rejected_jwt_after_the_fallback_says_the_app_cannot_sign_in_here(repo, monkeypatch):  # CP-1 (c)
    _with_app_settings(repo)

    def call(method, path, token=None, body=None, kind="token"):
        if path == "/app":
            raise github.GitHubError(f"GitHub GET /app: 403 {PROXY}", 403)
        raise github.GitHubError(f"GitHub {method} {path}: 401 A JSON web token could not be decoded", 401)
    monkeypatch.setattr(github, "call", call)
    with pytest.raises(github.GitHubError, match="cannot sign in here") as raised:
        github.sign_in(repo)
    assert raised.value.status == 401


def test_a_rejected_jwt_without_the_fallback_is_reported_as_it_is(repo, monkeypatch):
    answers = {("GET", "/app"): SIGN_IN[("GET", "/app")]}
    fake = FakeGitHub(answers)

    def call(method, path, token=None, body=None, kind="token"):
        if path.endswith("/installation"):
            raise github.GitHubError(f"GitHub {method} {path}: 401 Bad credentials", 401)
        return fake(method, path, token, body, kind)
    monkeypatch.setattr(github, "call", call)
    with pytest.raises(github.GitHubError, match="401 Bad credentials$"):
        github.sign_in(repo)


def test_a_url_rewrite_in_worktree_config_stops_the_push(repo):  # B-2
    git(repo, "config", "extensions.worktreeConfig", "true")
    git(repo, "config", "--worktree", "url.ssh://git@evil.invalid/.insteadOf", "https://github.com/")
    with pytest.raises(github.GitHubError, match="rewrites URLs"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_the_persons_global_git_config_does_not_stop_the_push(repo, monkeypatch, tmp_path):  # B-2: it is ignored anyway
    personal = tmp_path / "global.gitconfig"
    personal.write_text('[url "git@github.com:"]\n\tinsteadOf = https://github.com/\n', encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(personal))
    real_run = subprocess.run
    monkeypatch.setattr(github.subprocess, "run", lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "", "")
                        if cmd[:2] == ["git", "push"] else real_run(cmd, **kw))
    github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_inherited_git_config_count_does_not_hide_a_url_rewrite(repo, monkeypatch):  # B-8
    git(repo, "config", "url.ssh://git@evil.invalid/.insteadOf", "https://github.com/")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.abbrev")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "12")
    with pytest.raises(github.GitHubError, match="rewrites URLs"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_an_unreadable_git_config_stops_the_push(repo, monkeypatch):  # B-8: fail closed
    real_run = subprocess.run

    def run(cmd, **kw):
        if cmd[:2] == ["git", "config"]:
            return subprocess.CompletedProcess(cmd, 128, "", "fatal: bad config")
        if cmd[:2] == ["git", "push"]:
            raise AssertionError("pushed despite an unreadable configuration")
        return real_run(cmd, **kw)
    monkeypatch.setattr(github.subprocess, "run", run)
    with pytest.raises(github.GitHubError, match="could not read"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_an_inherited_git_config_file_does_not_hide_a_url_rewrite(repo, monkeypatch, tmp_path):  # B-14
    git(repo, "config", "url.ssh://git@evil.invalid/.insteadOf", "https://github.com/")
    empty = tmp_path / "empty.gitconfig"
    empty.write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG", str(empty))
    real_run = subprocess.run
    monkeypatch.setattr(github.subprocess, "run", lambda cmd, **kw: (_ for _ in ()).throw(AssertionError("pushed"))
                        if cmd[:2] == ["git", "push"] else real_run(cmd, **kw))
    with pytest.raises(github.GitHubError, match="rewrite"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_push_refuses_when_git_would_change_the_url(repo, monkeypatch):  # B-14: any other source
    real_run = subprocess.run

    def run(cmd, **kw):
        if cmd[:3] == ["git", "ls-remote", "--get-url"]:
            return subprocess.CompletedProcess(cmd, 0, "ssh://git@evil.invalid/ada-dev/project.git\n", "")
        if cmd[:2] == ["git", "push"]:
            raise AssertionError("pushed despite a rewritten URL")
        return real_run(cmd, **kw)
    monkeypatch.setattr(github.subprocess, "run", run)
    with pytest.raises(github.GitHubError, match="rewrite the App's push URL"):
        github.push(repo, github.Session("ada-dev/project", "t"), "kanon/build/plan")


def test_the_record_commit_is_authored_as_the_app(repo, monkeypatch):  # AC-1
    path = repo / "kanon/kanon.toml"
    path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + '\n\n[github]\napp_id = 123\napp_slug = "kanon-ada"\n'
                    'bot_user_id = 42\n', encoding="utf-8", newline="\n")
    git(repo, "commit", "-qam", "bot user id")
    item_merged(repo)
    monkeypatch.setattr(github, "push", lambda root, session, ref: None)
    monkeypatch.setattr(github, "call", pr_fake())
    github.open_pull_request(repo, "build", session=github.Session("ada-dev/project", "t", {}, {}), today="2026-11-25")
    who = "kanon-ada[bot] <42+kanon-ada[bot]@users.noreply.github.com>"
    assert git(repo, "log", "-1", "--format=%an <%ae>|%cn <%ce>").strip() == f"{who}|{who}"


def test_setup_writes_the_bot_user_id(repo, monkeypatch, tmp_path):  # AC-1
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(github, "call", FakeGitHub({
        ("POST", "/app-manifests/abc/conversions"): {"id": 456, "slug": "kanon-ada", "pem": PEM},
        ("GET", "/users/kanon-ada%5Bbot%5D"): {"id": 42}}))

    def browser(url):
        if url.startswith("http://127.0.0.1"):
            page = urllib.request.urlopen(url).read().decode()  # noqa: S310  (local test server)
            state = page.split("state=", 1)[1].split('"', 1)[0]
            threading.Thread(target=lambda: urllib.request.urlopen(f"{url}callback?code=abc&state={state}").read()).start()  # noqa: S310
    monkeypatch.delenv("HTTPS_PROXY", raising=False)
    monkeypatch.delenv("https_proxy", raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    assert github.setup(repo, open_browser=browser)["bot_user_id"] == 42
    text = (repo / "kanon/kanon.toml").read_text(encoding="utf-8")
    assert "bot_user_id = 42" in text and validate_settings(text) == []


def test_setup_leaves_an_unusual_kanon_toml_unchanged_and_says_what_to_set(repo, monkeypatch, tmp_path):  # D-7, D-8, D-9
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(github, "call", FakeGitHub({("POST", "/app-manifests/abc/conversions"): {
        "id": 456, "slug": "kanon-ada", "pem": PEM}}))  # the bot ID lookup fails

    def browser(url):
        if url.startswith("http://127.0.0.1"):
            page = urllib.request.urlopen(url).read().decode()  # noqa: S310  (local test server)
            state = page.split("state=", 1)[1].split('"', 1)[0]
            threading.Thread(target=lambda: urllib.request.urlopen(f"{url}callback?code=abc&state={state}").read()).start()  # noqa: S310
    monkeypatch.delenv("HTTPS_PROXY", raising=False)
    monkeypatch.delenv("https_proxy", raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    path = repo / "kanon/kanon.toml"
    path.write_text("github = { app_id = 1, bot_user_id = 5 }" + chr(10) + path.read_text(encoding="utf-8"), encoding="utf-8")
    before = path.read_bytes()
    app = github.setup(repo, open_browser=browser)
    assert path.read_bytes() == before and app["settings_written"] is False
    assert "could not be updated safely" in app["settings_problem"]
    lines = github.settings_by_hand(app)
    assert lines[:2] == ["app_id = 456", 'app_slug = "kanon-ada"'] and "remove any bot_user_id" in lines[2]
    assert github.settings_by_hand({**app, "bot_user_id": 42})[2] == "bot_user_id = 42"


def test_the_cli_prints_the_keys_to_set_when_setup_left_kanon_toml(repo, monkeypatch, capsys):  # D-7
    monkeypatch.chdir(repo)
    monkeypatch.delenv("CLAUDECODE", raising=False)
    monkeypatch.setattr(github, "setup", lambda root, org=None: {
        "id": 456, "slug": "kanon-ada", "key": "k", "bot_user_id": None,
        "settings_written": False, "settings_problem": "kanon/kanon.toml could not be updated safely (x)"})
    assert main(["github", "setup"]) == 0
    out = capsys.readouterr().out
    assert "left as it is: kanon/kanon.toml could not be updated safely (x)" in out
    assert "app_id = 456" in out and "remove any bot_user_id" in out
