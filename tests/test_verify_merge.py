"""VM-1: `kanon verify` reads the commits being merged in during a merge (verify-merge-history)."""

import subprocess

from kanon import approve
from kanon import verify as kv
from test_verify import PLAN_ONLY as BASE_PLAN, REVIEWED as BASE_REVIEWED, commit, git
from test_verify import repo  # noqa: F401  (fixture)

OTHER = "kanon/work/2026-11-29-other.md"
# Mostly unique content, so Git's similarity detection (50%) never takes this file for a rename of the
# fixture's work file when `--follow` runs; short template-only files would be matched.
UNIQUE = "".join(f"| Note {n} | Distinct line {n * 7919} for the merge test |\n" for n in range(60))
PLAN_ONLY = BASE_PLAN.replace("# Example Work", "# Other Work").replace("| Output | A file |\n", "| Output | A file |\n" + UNIQUE)
REVIEWED = BASE_REVIEWED.replace("# Example Work", "# Other Work").replace("| Output | A file |\n", "| Output | A file |\n" + UNIQUE)


def run(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def loop_findings(root, rel):
    return [f for f in kv.verify(root, all_files=True) if f.path == rel and f.rule == "loop"]


def conflicting_merge(repo, side_work):
    """main and `side` both change conflict.txt; `side` also runs side_work(). Leaves the merge unfinished."""
    (repo / "conflict.txt").write_text("base\n", encoding="utf-8")
    commit(repo, "base")
    git(repo, "checkout", "-q", "-b", "side")
    (repo / "conflict.txt").write_text("side\n", encoding="utf-8")
    commit(repo, "side change")
    side_work()
    git(repo, "checkout", "-q", "main")
    (repo / "conflict.txt").write_text("main\n", encoding="utf-8")
    commit(repo, "main change")
    assert run(repo, "merge", "--no-edit", "side").returncode != 0  # stops on the conflict
    (repo / "conflict.txt").write_text("both\n", encoding="utf-8")
    git(repo, "add", "conflict.txt")


def test_a_work_file_new_on_the_other_side_passes_during_the_merge(repo):  # noqa: F811
    def side():
        (repo / OTHER).write_text(PLAN_ONLY, encoding="utf-8")
        commit(repo, "plan alone")
        (repo / OTHER).write_text(REVIEWED, encoding="utf-8")
        commit(repo, "review")
    conflicting_merge(repo, side)
    assert kv.merge_heads(repo)
    assert loop_findings(repo, OTHER) == []


def test_a_work_file_that_broke_the_rule_on_the_other_side_is_still_reported(repo):  # noqa: F811
    def side():
        (repo / OTHER).write_text(REVIEWED, encoding="utf-8")  # plan and review in one commit
        commit(repo, "plan and review together")
    conflicting_merge(repo, side)
    assert any("not committed on its own" in f.message for f in loop_findings(repo, OTHER))


def test_a_work_file_changed_on_both_sides_passes(repo):  # noqa: F811, M-4
    (repo / OTHER).write_text(PLAN_ONLY, encoding="utf-8")
    commit(repo, "plan alone on main")

    def side():
        (repo / OTHER).write_text(REVIEWED, encoding="utf-8")
        commit(repo, "review on side")
    conflicting_merge(repo, side)
    versions = kv.history_of(repo, OTHER)
    assert [v.text for v in versions] == [PLAN_ONLY, REVIEWED]  # both sides, oldest first
    assert loop_findings(repo, OTHER) == []


def test_a_pull_request_merged_on_the_other_side_counts_during_the_merge(repo):  # noqa: F811, M-1
    def side():
        git(repo, "checkout", "-q", "-b", "feature")
        (repo / "feature.txt").write_text("x\n", encoding="utf-8")
        commit(repo, "feature")
        git(repo, "checkout", "-q", "side")
        git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-ff", "--no-verify",
            "-m", "Merge pull request #5 from ada-dev/feature", "feature")
    conflicting_merge(repo, side)
    assert 5 in approve.merged_pull_requests(repo)


def test_every_head_of_an_octopus_merge_is_read(repo):  # noqa: F811, M-3
    for name in ("one", "two"):
        git(repo, "checkout", "-q", "-b", name, "main")
        (repo / f"{name}.txt").write_text(name, encoding="utf-8")
        commit(repo, name)
    git(repo, "checkout", "-q", "main")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "merge", "-q", "--no-commit", "one", "two")
    expected = {run(repo, "rev-parse", n).stdout.strip() for n in ("one", "two")}
    assert set(kv.merge_heads(repo)) == expected


def test_without_a_merge_the_history_is_unchanged(repo):  # noqa: F811, M-4
    assert kv.merge_heads(repo) == []
    log = run(repo, "log", "--follow", "--format=%H", "--", "kanon/work/2026-11-16-example.md").stdout.split()
    assert [v.commit for v in kv.history_of(repo, "kanon/work/2026-11-16-example.md")] == list(reversed(log))


# VF-1: `history_of` stops at a copy entry (verify-follow-copies, M-5).
COPY = "kanon/work/2026-11-29-copy.md"
TEMPLATE = BASE_PLAN.replace("# Example Work", "# Copy Work").replace("| Output | A file |", "| Output | |").replace(
    "| Creator | Builder |", "| Creator | |")
COPY_REVIEWED = BASE_REVIEWED.replace("# Example Work", "# Copy Work")


def add_template_then_review(repo):
    """A short template-like work file next to the fixture's similar one; plan and review then committed together."""
    (repo / COPY).write_text(TEMPLATE, encoding="utf-8")
    commit(repo, "template")
    (repo / COPY).write_text(COPY_REVIEWED, encoding="utf-8")
    commit(repo, "plan and review together")


def test_a_template_like_work_file_is_judged_on_its_own_history(repo):  # noqa: F811
    add_template_then_review(repo)
    raw = run(repo, "log", "--follow", "--name-status", "--format=", "--", COPY).stdout
    assert any(line.startswith("C") for line in raw.splitlines()), raw  # Git does take it for a copy (C-3)
    versions = kv.history_of(repo, COPY)
    created = run(repo, "log", "--diff-filter=A", "--format=%H", "--", COPY).stdout.split()
    assert [v.text for v in versions] == [TEMPLATE, COPY_REVIEWED]
    assert versions[0].commit == created[0]
    assert loop_findings(repo, COPY)


def test_a_work_file_copied_on_the_other_side_has_its_own_history_during_the_merge(repo):  # noqa: F811, C-2, D-1
    source = "kanon/work/2026-11-29-source.md"

    def side():
        # The copy source exists only on `side`, where `--follow` over both heads goes past the copy entry.
        (repo / source).write_text(BASE_PLAN.replace("# Example Work", "# Copy Work"), encoding="utf-8")
        commit(repo, "source plan alone")
        add_template_then_review(repo)

    conflicting_merge(repo, side)
    assert kv.merge_heads(repo)
    assert [v.text for v in kv.history_of(repo, COPY)] == [TEMPLATE, COPY_REVIEWED]
    assert loop_findings(repo, COPY)


def test_a_renamed_work_file_keeps_its_versions_before_the_rename(repo):  # noqa: F811
    (repo / OTHER).write_text(PLAN_ONLY, encoding="utf-8")
    commit(repo, "plan alone")
    (repo / OTHER).write_text(REVIEWED, encoding="utf-8")
    commit(repo, "review")
    renamed = "kanon/work/2026-11-29-renamed.md"
    git(repo, "mv", OTHER, renamed)
    commit(repo, "rename")
    assert [v.text for v in kv.history_of(repo, renamed)] == [PLAN_ONLY, REVIEWED, REVIEWED]
    assert not loop_findings(repo, renamed)
