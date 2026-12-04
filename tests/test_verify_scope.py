"""VS-1: `kanon verify` checks only the work files the branch changes or names (verify-shallow-clone)."""

import datetime as dt
import subprocess

import pytest

from kanon import approve
from kanon import init as kinit
from kanon import verify as kv
from kanon.cli import main
from test_verify import APPROVERS, PLAN_ONLY, REVIEWED, WORK, commit, git

BAD = PLAN_ONLY.replace("| Output | A file |", "| Output | A seamless file |")  # fails the writing check
NEW = "kanon/work/2026-12-01-fresh.md"


def run(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def paths(repo, all_files=False):
    return {f.path for f in kv.verify(repo, all_files=all_files)}


def touch(repo, rel):
    path = repo / rel
    path.write_text(path.read_text(encoding="utf-8").replace("Recorded when work starts.", "Not started."),
                    encoding="utf-8")


@pytest.fixture
def merged(tmp_path):
    """main holds a work file that fails a check; origin/main is level with it; HEAD is on `feature`."""
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(BAD, encoding="utf-8")
    commit(tmp_path, "merged earlier")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def test_a_work_file_the_branch_does_not_change_is_not_checked(merged):
    assert WORK not in paths(merged)
    assert WORK in paths(merged, all_files=True)


def test_a_failing_history_outside_the_branch_is_not_checked(tmp_path):
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(REVIEWED, encoding="utf-8")
    commit(tmp_path, "plan and review together")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    assert kv.verify(tmp_path) == []
    assert any("not committed on its own" in f.message for f in kv.verify(tmp_path, all_files=True))


def test_a_work_file_committed_on_the_branch_is_checked(merged):
    touch(merged, WORK)
    commit(merged, "edit")
    assert WORK in paths(merged)


def test_a_staged_work_file_is_checked(merged):
    touch(merged, WORK)
    git(merged, "add", WORK)
    assert WORK in paths(merged)


def test_an_unstaged_work_file_is_checked(merged):
    touch(merged, WORK)
    assert WORK in paths(merged)


def test_an_untracked_work_file_is_checked(merged):
    (merged / NEW).write_text(BAD.replace("# Example Work", "# Fresh Work"), encoding="utf-8")
    assert NEW in paths(merged)


@pytest.mark.parametrize("branch", ["kanon/example", "kanon/example/plan", "kanon/example/EX-1"])
def test_the_work_file_named_by_the_branch_is_checked(merged, branch):
    git(merged, "checkout", "-q", "-b", branch)
    assert WORK in paths(merged)


@pytest.mark.parametrize("branch", ["claude/example", "kanon/exam"])
def test_other_branch_names_name_no_work_file(merged, branch):
    git(merged, "checkout", "-q", "-b", branch)
    assert kv.branch_work_file(merged) is None


def test_a_detached_head_names_no_work_file(merged):
    git(merged, "checkout", "-q", "-b", "kanon/example")
    git(merged, "checkout", "-q", "--detach")
    assert kv.branch_work_file(merged) is None
    assert WORK not in paths(merged)


def test_main_level_with_origin_checks_no_work_file(merged):
    git(merged, "checkout", "-q", "main")
    assert WORK not in paths(merged)


def test_an_unpushed_commit_on_main_brings_its_work_file_into_scope(merged):
    git(merged, "checkout", "-q", "main")
    touch(merged, WORK)
    commit(merged, "unpushed")
    assert WORK in paths(merged)


def test_without_origin_main_the_base_is_main(merged):
    git(merged, "update-ref", "-d", "refs/remotes/origin/main")
    assert kv.branch_base(merged) == run(merged, "rev-parse", "main").stdout.strip()
    assert WORK not in paths(merged)


def test_during_a_merge_a_file_changed_only_on_the_merge_head_side_is_checked(merged):
    git(merged, "checkout", "-q", "-b", "side")
    touch(merged, WORK)
    commit(merged, "side edit")
    git(merged, "checkout", "-q", "feature")
    assert run(merged, "merge", "--no-commit", "--no-ff", "side").returncode == 0
    git(merged, "checkout", "HEAD", "--", WORK)  # keep this side's version: nothing staged for the file
    assert kv.merge_heads(merged)
    assert run(merged, "diff", "--cached", "--name-only").stdout.strip() == ""
    assert WORK in kv.work_scope(merged, kv.branch_base(merged))
    assert WORK in paths(merged)


def test_a_local_branch_named_origin_main_does_not_stand_in_for_the_remote(merged):  # R2, B-7
    git(merged, "checkout", "-q", "main")
    touch(merged, WORK)
    commit(merged, "unpushed")
    git(merged, "branch", "origin/main")
    assert kv.base_ref(merged) == "refs/remotes/origin/main"
    assert kv.branch_base(merged) != run(merged, "rev-parse", "HEAD").stdout.strip()


# ---------------------------------------------------------------- no base

def test_an_unborn_head_checks_every_work_file(tmp_path):
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(BAD, encoding="utf-8")
    assert kv.branch_base(tmp_path) is None and not kv.is_shallow(tmp_path)
    assert WORK in paths(tmp_path)


def test_another_default_branch_checks_every_work_file(tmp_path):
    git(tmp_path, "init", "-q", "-b", "master")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(BAD, encoding="utf-8")
    commit(tmp_path, "on master")
    assert kv.branch_base(tmp_path) is None
    assert WORK in paths(tmp_path)


def test_is_shallow_is_false_outside_git(tmp_path):
    assert kv.is_shallow(tmp_path) is False


# ---------------------------------------------------------------- shallow clones

@pytest.fixture
def upstream(tmp_path):
    """A repository whose work file passed: Plan alone, then the review, then later commits."""
    origin = tmp_path / "origin"
    origin.mkdir()
    git(origin, "init", "-q")
    kinit.init(origin, APPROVERS, dt.date(2026, 11, 16))
    (origin / WORK).write_text(PLAN_ONLY, encoding="utf-8")
    commit(origin, "plan alone")
    (origin / WORK).write_text(REVIEWED, encoding="utf-8")
    commit(origin, "review")
    for n in range(3):
        (origin / f"later{n}.txt").write_text(f"{n}\n", encoding="utf-8")
        commit(origin, f"later {n}")
    return origin


def shallow_clone(upstream, target, depth):
    assert run(upstream.parent, "clone", "-q", f"--depth={depth}", upstream.as_uri(), str(target)).returncode == 0
    assert kv.is_shallow(target)
    return target


def test_a_shallow_boundary_that_cuts_an_older_history_passes_on_a_branch(upstream, tmp_path):
    clone = shallow_clone(upstream, tmp_path / "clone", 2)
    git(clone, "checkout", "-q", "-b", "feature")
    assert any("not committed on its own" in f.message for f in kv.verify(clone, all_files=True))  # the cut
    assert kv.verify(clone) == []


def test_a_branch_that_edits_an_older_work_file_reads_no_history_before_the_base(upstream, tmp_path):
    clone = shallow_clone(upstream, tmp_path / "clone", 2)
    git(clone, "checkout", "-q", "-b", "feature")
    touch(clone, WORK)
    commit(clone, "edit an older work file")
    assert WORK in kv.work_scope(clone, kv.branch_base(clone))
    assert kv.verify(clone) == []


def test_a_shallow_clone_without_its_base_reports_one_history_finding(upstream, tmp_path):
    clone = shallow_clone(upstream, tmp_path / "clone", 1)
    git(clone, "checkout", "-q", "-b", "feature")
    (upstream / "after.txt").write_text("after\n", encoding="utf-8")
    commit(upstream, "after the clone")
    assert run(clone, "fetch", "-q", "--depth=1", "origin", "+main:refs/remotes/origin/main").returncode == 0
    assert kv.branch_base(clone) is None
    found = kv.verify(clone)
    assert [(f.path, f.rule) for f in found] == [(".git", "history")]
    assert "git fetch --unshallow origin main:refs/remotes/origin/main" in found[0].message
    assert run(clone, "fetch", "-q", "--unshallow", "origin", "main:refs/remotes/origin/main").returncode == 0
    assert kv.verify(clone) == []  # the command the finding names restores the base


def test_no_exception_covers_the_history_finding(upstream, tmp_path):
    clone = shallow_clone(upstream, tmp_path / "clone", 1)
    git(clone, "checkout", "-q", "-b", "feature")
    (upstream / "after.txt").write_text("after\n", encoding="utf-8")
    commit(upstream, "after the clone")
    run(clone, "fetch", "-q", "--depth=1", "origin", "+main:refs/remotes/origin/main")
    with (clone / "kanon/kanon.toml").open("a", encoding="utf-8") as f:
        f.write('\n[[verify.exceptions]]\npath = ".git"\nrule = "history"\ncontains = "branch base"\nreason = "Test."\n')
    open_, covered = kv.verify_with_exceptions(clone)
    assert covered == [] and ".git" in {f.path for f in open_}


# ---------------------------------------------------------------- pull requests cited at the base

ON_MERGE = PLAN_ONLY.replace("status: in-progress", "status: complete").replace(
    "Pending.", "| Item | Decision | Date | Basis |\n|---|---|---|---|\n"
                "| Result | Approved on merge of pull request #7 | 2026-11-20 | The owner merged it. |")


def test_a_pull_request_cited_at_the_base_counts_as_merged():
    assert approve.cited_merges(ON_MERGE) == {7}
    assert any("#7 has not merged" in m for _, m in approve.check(ON_MERGE, APPROVERS, "complete", set()))
    assert approve.check(ON_MERGE, APPROVERS, "complete", set(), known={7}) == []


def test_an_edited_work_file_keeps_its_merged_approval_without_the_merge_commit(tmp_path):
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(PLAN_ONLY, encoding="utf-8")
    commit(tmp_path, "plan alone")
    (tmp_path / WORK).write_text(ON_MERGE, encoding="utf-8")
    commit(tmp_path, "approved on merge; the merge commit is not in this clone")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    touch(tmp_path, WORK)
    assert not any(f.rule == "approval" for f in kv.verify(tmp_path))
    assert any(f.rule == "approval" for f in kv.verify(tmp_path, all_files=True))


def test_on_a_local_main_without_origin_the_plan_alone_check_still_runs(tmp_path):  # R1, B-1
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(PLAN_ONLY, encoding="utf-8")
    (tmp_path / "src.py").write_text("x = 1\n", encoding="utf-8")
    commit(tmp_path, "plan and build together")
    (tmp_path / WORK).write_text(REVIEWED, encoding="utf-8")
    assert any("not committed on its own" in f.message for f in kv.verify(tmp_path))


def test_on_a_local_main_without_origin_an_on_merge_row_is_not_taken_as_merged(tmp_path):  # R1, B-1
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(PLAN_ONLY, encoding="utf-8")
    commit(tmp_path, "plan alone")
    (tmp_path / WORK).write_text(ON_MERGE, encoding="utf-8")
    commit(tmp_path, "an on-merge row with no merge")
    touch(tmp_path, WORK)
    assert any(f.rule == "approval" for f in kv.verify(tmp_path))


# ---------------------------------------------------------------- exceptions

def add_exception(repo, path, contains="not committed on its own"):
    with (repo / "kanon/kanon.toml").open("a", encoding="utf-8") as f:
        f.write(f'\n[[verify.exceptions]]\npath = "{path}"\nrule = "loop"\ncontains = "{contains}"\nreason = "Test."\n')


def unused(repo):
    return [f.message for f in kv.verify(repo) if "matches nothing" in f.message]


def test_an_exception_whose_path_is_gone_is_reported_on_any_branch(merged):
    add_exception(merged, "kanon/work/2026-01-01-gone.md")
    assert len(unused(merged)) == 1


def test_an_exception_for_an_out_of_scope_work_file_is_not_reported(merged):
    add_exception(merged, WORK)
    assert unused(merged) == []


def test_an_unused_exception_for_an_in_scope_work_file_is_reported(merged):
    add_exception(merged, WORK)
    touch(merged, WORK)
    assert len(unused(merged)) == 1


# ---------------------------------------------------------------- full run

def test_all_reports_what_a_full_check_reports(merged, monkeypatch, capsys):
    monkeypatch.chdir(merged)
    assert main(["verify"]) == 0
    assert main(["verify", "--all"]) == 1
    assert WORK in capsys.readouterr().out


# ---------------------------------------------------------------- skipped checks (verify-skipped-exceptions)

@pytest.fixture
def excepted(tmp_path):
    """A reviewed work file that broke the plan-alone rule, covered by an accepted exception, merged."""
    git(tmp_path, "init", "-q")
    kinit.init(tmp_path, APPROVERS, dt.date(2026, 11, 16))
    (tmp_path / WORK).write_text(REVIEWED, encoding="utf-8")
    add_exception(tmp_path, WORK)
    commit(tmp_path, "plan and review together, with an accepted exception")
    git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(tmp_path, "checkout", "-q", "-b", "feature")
    touch(tmp_path, WORK)
    return tmp_path


def test_an_exception_for_a_skipped_plan_alone_check_is_not_reported(excepted):
    assert WORK in kv.work_scope(excepted, kv.branch_base(excepted))
    assert kv.verify(excepted) == []


def test_another_unused_loop_exception_for_the_same_file_is_still_reported(excepted):
    add_exception(excepted, WORK, contains="exceeds the limit")
    assert len(unused(excepted)) == 1


def test_all_still_applies_the_exception(excepted):
    open_, covered = kv.verify_with_exceptions(excepted, all_files=True)
    assert open_ == []
    assert [(f.path, e.contains) for f, e in covered] == [(WORK, "not committed on its own")]
