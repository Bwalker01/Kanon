"""CA-1: the worker acts on the plan and ready branch signals as the App (ADR-017), without the network."""

import subprocess

import pytest

from kanon import github
from kanon import branch as branches
from kanon.cli import main
from kanon.settings import validate_settings
from test_branch import WORK, git
from test_branch import repo as branch_repo  # noqa: F401  (fixture used by test_github's repo)
from test_github import FakeGitHub, item_merged
from test_github import repo as github_repo  # noqa: F401  (fixture)

APP = '\n[github]\napp_id = 123\napp_slug = "kanon-ada"\nbot_user_id = 4242\nmode = "{mode}"\n'
PULLS = "/repos/ada-dev/project/pulls"
REFS = "/repos/ada-dev/project/git/matching-refs/heads/kanon/"
BOT_EMAIL = "4242+kanon-ada[bot]@users.noreply.github.com"


def set_mode(repo, mode):
    path = repo / "kanon" / "kanon.toml"
    path.write_text(path.read_text(encoding="utf-8").split("\n[github]")[0] + APP.format(mode=mode), encoding="utf-8")
    git(repo, "commit", "-q", "-am", f"MODIFIED: {mode} mode", "--no-verify")


@pytest.fixture
def repo(github_repo, monkeypatch):  # noqa: F811
    """main in workflow mode, a plan branch with P1-01 merged, and the worker's checkout on main."""
    set_mode(github_repo, "workflow")
    item_merged(github_repo)
    git(github_repo, "switch", "-q", "main")
    git(github_repo, "update-ref", "refs/remotes/origin/main", "main")
    monkeypatch.setattr(github, "fetch", local_fetch)
    monkeypatch.setattr(github, "_fetch_main", lambda root: None)
    return github_repo


def local_fetch(root, session, branch):
    """The worker's fetch, from the test repository's own branches."""
    try:
        return git(root, "rev-parse", "--verify", "-q", f"refs/heads/{branch}")
    except subprocess.CalledProcessError:
        raise github.GitHubError(f"fetch of {branch} failed: not found") from None


def session():
    return github.Session("ada-dev/project", "t", {}, {"slug": "kanon-ada"})


def fake(refs, open_pulls=(), posted=(), draft=True):
    pull = {"number": 7, "html_url": "https://github.com/ada-dev/project/pull/7", "base": {"ref": "main"},
            "state": "open", "draft": draft, "user": {"login": "kanon-ada[bot]"}, "node_id": "PR_7"}
    return FakeGitHub({
        ("GET", REFS): [{"ref": f"refs/heads/{name}", "object": {"sha": sha}} for name, sha in refs.items()],
        ("GET", f"{PULLS}?state=open"): list(open_pulls),
        ("POST", PULLS): pull,
        ("PATCH", f"{PULLS}/7"): pull,
        ("GET", f"{PULLS}/7/reviews"): [{"body": body} for body in posted],
        ("POST", f"{PULLS}/7/reviews"): {"id": 1},
        ("GET", f"{PULLS}/7"): pull,
        ("POST", "/graphql"): {"data": {"markReadyForReview": {}}},
        ("DELETE", "/repos/ada-dev/project/git/refs/heads/"): None,
    })


def plan_sha(repo):
    return git(repo, "rev-parse", "kanon/build/plan")


def calls(answers, method, prefix=""):
    return [c for c in answers.calls if c[0] == method and c[1].startswith(prefix)]


def test_the_worker_does_nothing_outside_workflow_mode(repo, monkeypatch):
    set_mode(repo, "app")
    answers = fake({})
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "create", "kanon/build/plan", plan_sha(repo), session=session())
    assert ok and "does nothing" in log[0] and answers.calls == []


def test_create_opens_a_draft_and_makes_no_commit(repo, monkeypatch):
    before = plan_sha(repo)
    answers = fake({"kanon/build/plan": before})
    monkeypatch.setattr(github, "call", answers)
    monkeypatch.setattr(github, "push", lambda *a: pytest.fail("create never pushes"))
    log, ok = github.worker(repo, "create", "kanon/build/plan", before, session=session())
    assert ok and "pull request #7 is open" in log[0]
    (post,) = calls(answers, "POST", PULLS)
    assert post[2]["draft"] is True and post[2]["head"] == "kanon/build/plan"
    assert plan_sha(repo) == before and calls(answers, "DELETE") == []


def test_create_leaves_an_open_pull_request_alone(repo, monkeypatch):
    answers = fake({"kanon/build/plan": plan_sha(repo)}, open_pulls=[{"number": 7}])
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "create", "kanon/build/plan", plan_sha(repo), session=session())
    assert ok and calls(answers, "POST", PULLS) == [] and calls(answers, "PATCH") == []


def test_ready_records_the_merge_as_the_app_and_marks_ready(repo, monkeypatch):
    sha, main_before = plan_sha(repo), git(repo, "rev-parse", "main")
    answers = fake({"kanon/build/plan": sha, "kanon/build/ready": sha})
    pushes = []
    monkeypatch.setattr(github, "call", answers)
    monkeypatch.setattr(github, "push", lambda root, s, branch: pushes.append((branch, plan_sha(root))))
    log, ok = github.worker(repo, "ready", session=session(), today="2026-12-01")
    assert ok, log
    new = plan_sha(repo)
    assert pushes == [("kanon/build/plan", new)] and git(repo, "rev-parse", f"{new}^") == sha
    assert git(repo, "log", "-1", "--format=%ae %ce", new) == f"{BOT_EMAIL} {BOT_EMAIL}"
    assert git(repo, "diff", "--name-only", sha, new) == WORK
    text = git(repo, "show", f"{new}:{WORK}")
    assert "| P1-01 | Approved on merge of pull request #7 | 2026-12-01 |" in text
    assert "P1-02 | Approved on merge" not in text
    assert git(repo, "rev-parse", "main") == main_before and git(repo, "status", "--porcelain") == ""
    (notes,) = calls(answers, "POST", f"{PULLS}/7/reviews")
    assert notes[2]["event"] == "COMMENT" and github.NOTES in notes[2]["body"] and "| 1 | P1-01" in notes[2]["body"]
    assert len(calls(answers, "POST", "/graphql")) == 1
    assert [c[1] for c in calls(answers, "DELETE")] == ["/repos/ada-dev/project/git/refs/heads/kanon/build/ready"]


def test_a_repeated_ready_makes_no_second_record_or_notes(repo, monkeypatch):
    sha = plan_sha(repo)
    monkeypatch.setattr(github, "call", fake({"kanon/build/plan": sha, "kanon/build/ready": sha}))
    monkeypatch.setattr(github, "push", lambda *a: None)
    github.worker(repo, "ready", session=session(), today="2026-12-01")
    recorded = plan_sha(repo)
    notes = github.review_notes(*branches.work_file(repo, "build", ref=recorded))
    answers = fake({"kanon/build/plan": recorded, "kanon/build/ready": recorded}, open_pulls=[{"number": 7}],
                   posted=[notes], draft=False)
    monkeypatch.setattr(github, "call", answers)
    monkeypatch.setattr(github, "push", lambda *a: pytest.fail("no record commit the second time"))
    log, ok = github.worker(repo, "ready", session=session(), today="2026-12-02")
    assert ok and plan_sha(repo) == recorded and calls(answers, "POST", f"{PULLS}/7/reviews") == []
    assert any("already posted" in line for line in log) and any("already ready" in line for line in log)
    assert len(calls(answers, "DELETE")) == 1


def test_a_stale_ready_signal_is_skipped_and_deleted(repo, monkeypatch):
    answers = fake({"kanon/build/plan": plan_sha(repo), "kanon/build/ready": "a" * 40})
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "ready", session=session())
    assert ok and "stale signal" in log[0] and calls(answers, "POST") == []
    assert len(calls(answers, "DELETE")) == 1


def test_a_failed_push_is_reported_and_the_signal_still_deleted(repo, monkeypatch):
    sha = plan_sha(repo)
    answers = fake({"kanon/build/plan": sha, "kanon/build/ready": sha})
    monkeypatch.setattr(github, "call", answers)

    def rejected(*a):
        raise github.GitHubError("push of kanon/build/plan failed: rejected (non-fast-forward)")
    monkeypatch.setattr(github, "push", rejected)
    log, ok = github.worker(repo, "ready", session=session())
    assert not ok and any("failed: push" in line for line in log)
    assert calls(answers, "POST", "/graphql") == [] and len(calls(answers, "DELETE")) == 1


def test_a_create_run_also_handles_a_waiting_ready_signal(repo, monkeypatch):  # P3, G-31
    sha = plan_sha(repo)
    answers = fake({"kanon/build/plan": sha, "kanon/build/ready": sha})
    monkeypatch.setattr(github, "call", answers)
    monkeypatch.setattr(github, "push", lambda *a: None)
    log, ok = github.worker(repo, "create", "kanon/other/plan", "b" * 40, session=session())
    assert not ok and "kanon/other/plan: failed" in log[0]
    assert any("deleted" in line for line in log) and len(calls(answers, "POST", "/graphql")) == 1


@pytest.mark.parametrize("branch,sha", [("kanon/build/plan;id", "a" * 40), ("kanon/$(id)/plan", "a" * 40),
                                        ("main", "a" * 40), ("kanon/build/plan", "HEAD"),
                                        ("kanon/build/plan", "a" * 39)])
def test_a_hostile_branch_or_sha_argument_is_refused(repo, monkeypatch, branch, sha):
    answers = fake({})
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "create", branch, sha, session=session())
    assert "refused" in log[0] and answers.calls == []


def test_hostile_listed_branches_are_ignored(repo, monkeypatch):
    sha = plan_sha(repo)
    answers = fake({"kanon/$(id)/ready": sha, "kanon/Build/ready": sha, "kanon/build/ready": "HEAD",
                    "kanon/build/plan": sha})
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "ready", session=session())
    assert ok and log == ["no ready signals waiting"] and calls(answers, "DELETE") == []


def test_settings_on_the_branch_are_ignored(repo, monkeypatch):
    git(repo, "switch", "-q", "kanon/build/plan")
    path = repo / "kanon" / "kanon.toml"
    path.write_text(path.read_text(encoding="utf-8").replace("bot_user_id = 4242", "bot_user_id = 666")
                    .replace('mode = "workflow"', 'mode = "app"'), encoding="utf-8")
    git(repo, "commit", "-q", "-am", "MODIFIED: hostile settings", "--no-verify")
    git(repo, "switch", "-q", "main")
    sha = plan_sha(repo)
    monkeypatch.setattr(github, "call", fake({"kanon/build/plan": sha, "kanon/build/ready": sha}))
    monkeypatch.setattr(github, "push", lambda *a: None)
    log, ok = github.worker(repo, "ready", session=session())
    assert ok and git(repo, "log", "-1", "--format=%ae", "kanon/build/plan") == BOT_EMAIL


def test_the_record_commit_needs_the_bots_identity_on_main(repo, monkeypatch):
    path = repo / "kanon" / "kanon.toml"
    path.write_text(path.read_text(encoding="utf-8").replace("bot_user_id = 4242\n", ""), encoding="utf-8")
    git(repo, "commit", "-q", "-am", "MODIFIED: no bot id", "--no-verify")
    sha = plan_sha(repo)
    answers = fake({"kanon/build/plan": sha, "kanon/build/ready": sha})
    monkeypatch.setattr(github, "call", answers)
    log, ok = github.worker(repo, "ready", session=session())
    assert not ok and any("bot_user_id is missing" in line for line in log) and plan_sha(repo) == sha
    assert len(calls(answers, "DELETE")) == 1


@pytest.mark.parametrize("action", ["pr", "ready"])
def test_pr_notes_and_ready_refuse_in_workflow_mode(repo, monkeypatch, capsys, action):
    git(repo, "switch", "-q", "kanon/build/plan")
    monkeypatch.chdir(repo)
    monkeypatch.setattr(github, "call", lambda *a, **k: pytest.fail("no GitHub call in workflow mode"))
    assert main(["github", action, "build"]) == 2
    assert "workflow mode" in capsys.readouterr().out


def test_notes_refuse_in_workflow_mode(repo, monkeypatch, capsys, tmp_path):
    notes = tmp_path / "notes.md"
    notes.write_text("x", encoding="utf-8")
    monkeypatch.chdir(repo)
    assert main(["github", "notes", "build", str(notes)]) == 2
    assert "workflow mode" in capsys.readouterr().out


def test_mode_is_read_from_origin_main_not_the_branch(repo):  # P3, G-37
    git(repo, "switch", "-q", "kanon/build/plan")
    set_mode(repo, "app")
    assert github.mode(repo) == "app" and github.published_mode(repo) == "workflow"


def test_the_cli_runs_the_worker_and_reports_failure(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    monkeypatch.setattr(github, "sign_in", lambda root: session())
    sha = plan_sha(repo)
    monkeypatch.setattr(github, "call", fake({"kanon/build/plan": sha, "kanon/build/ready": "a" * 40}))
    assert main(["github", "worker", "ready"]) == 0
    assert "stale signal" in capsys.readouterr().out


def test_mode_must_be_app_or_workflow():
    base = '[kanon]\nreview_round_limit = 3\napprovers = ["ada-dev"]\n[github]\nmode = "{}"\n'
    assert validate_settings(base.format("workflow")) == []
    assert any("github.mode" in p.message for p in validate_settings(base.format("actions")))
