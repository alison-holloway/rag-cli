"""Tests for apply_updates.py: only approved proposals change the doc."""

import pytest

from docs_impact.managed_docs import get_checked_doc
from docs_impact.mcp_server import proposals
from docs_impact.mcp_server.guide import find_section
from docs_impact.workflow import apply_updates
from docs_impact.workflow.apply_updates import apply_approved, main


def propose(section_id: str, new_text: str) -> None:
    doc = get_checked_doc("user-guide")
    proposals.add_proposal(doc, find_section(doc, section_id), new_text, "test", "high")


def decide(review, number: int, decision: str) -> None:
    """Do what a reviewer does: edit the Decision line of one proposal."""
    text = review.read_text()
    head, sep, rest = text.partition(f"## Proposal {number}:")
    review.write_text(
        head + sep + rest.replace("Decision: pending", f"Decision: {decision}", 1)
    )


def test_only_approved_proposals_are_applied(workspace):
    proposals.start_review(["src/cli.py"])
    propose("Querying Documents", "## Querying Documents\n\nAPPROVED CHANGE\n")
    propose("CLI > Managing Documents", "### Managing Documents\n\nREJECTED CHANGE\n")
    propose("Web UI > Managing Documents", "### Managing Documents\n\nPENDING CHANGE\n")
    review = proposals.review_path()
    decide(review, 1, "approved")
    decide(review, 2, "rejected")

    applied, skipped, _ = apply_approved(review)

    guide = (workspace / "guide.md").read_text()
    assert [p.number for p in applied] == [1]
    assert "APPROVED CHANGE" in guide
    assert "REJECTED CHANGE" not in guide
    assert "PENDING CHANGE" not in guide
    assert "--top-k 5" not in guide  # the old text was replaced
    assert "## Web UI\n" in guide  # neighbouring sections are intact
    assert len(skipped) == 2


def test_nothing_changes_until_something_is_approved(workspace):
    before = (workspace / "guide.md").read_text()
    proposals.start_review([])
    propose("Querying Documents", "## Querying Documents\n\nNew text\n")

    applied, _, _ = apply_approved(proposals.review_path())

    assert applied == []
    assert (workspace / "guide.md").read_text() == before


def test_stale_proposal_is_skipped_not_overwritten(workspace):
    proposals.start_review([])
    propose("Querying Documents", "## Querying Documents\n\nProposed text\n")
    decide(proposals.review_path(), 1, "approved")

    # Someone edits the section after the proposal was written.
    guide = workspace / "guide.md"
    guide.write_text(guide.read_text().replace("Ask questions:", "Ask anything:"))

    applied, skipped, _ = apply_approved(proposals.review_path())

    assert applied == []
    assert "changed since the proposal" in skipped[0]
    assert "Ask anything:" in guide.read_text()


def test_default_is_this_branchs_review_file(workspace, monkeypatch, capsys):
    """Run with no file named: it finds the review file for the current branch."""
    monkeypatch.setattr("sys.argv", ["docs-impact-apply"])
    with pytest.raises(SystemExit, match="No review file"):
        main()

    proposals.start_review([])
    propose("Querying Documents", "## Querying Documents\n\nNew text\n")
    main()  # nothing approved, so it stops before touching git
    out = capsys.readouterr().out
    assert "test-run.md" in out
    assert "Nothing changed" in out


def test_existing_branch_gives_a_clear_message(workspace, monkeypatch):
    """Applying the same review twice stops with advice, not a git error."""
    proposals.start_review([])
    propose("Querying Documents", "## Querying Documents\n\nNew text\n")
    decide(proposals.review_path(), 1, "approved")
    monkeypatch.setattr("sys.argv", ["docs-impact-apply"])
    monkeypatch.setattr(apply_updates, "git", lambda *args: "")  # docs unchanged
    monkeypatch.setattr(apply_updates, "branch_exists", lambda branch: True)

    with pytest.raises(SystemExit, match="already exists"):
        main()
    assert "New text" not in (workspace / "guide.md").read_text()


def test_docs_branch_starts_from_main(workspace, monkeypatch):
    """The docs branch is created from main, not stacked on the current branch."""
    proposals.start_review([])
    propose("Querying Documents", "## Querying Documents\n\nNew text\n")
    decide(proposals.review_path(), 1, "approved")
    calls = []
    monkeypatch.setattr("sys.argv", ["docs-impact-apply"])
    monkeypatch.setattr(apply_updates, "git", lambda *args: calls.append(args) or "")
    monkeypatch.setattr(apply_updates, "branch_exists", lambda branch: False)

    main()

    assert ("checkout", "-b", "docs-updates/test-run", "main") in calls


# update_main() with real git: a temp "GitHub" (bare repo) and a local clone.


def run_git(cwd, *args):
    import subprocess

    return subprocess.run(
        ["git", "-c", "user.name=T", "-c", "user.email=t@example.com", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def clones(tmp_path, monkeypatch):
    """GitHub (bare), a local clone the script runs in, and a second clone."""
    github = tmp_path / "github.git"
    run_git(tmp_path, "init", "--bare", "-b", "main", str(github))
    for name in ("local", "other"):
        run_git(tmp_path, "clone", "-q", str(github), name)
    local, other = tmp_path / "local", tmp_path / "other"
    (other / "a.txt").write_text("one")
    run_git(other, "add", ".")
    run_git(other, "commit", "-q", "-m", "first")
    run_git(other, "push", "-q", "origin", "main")
    run_git(local, "pull", "-q", "origin", "main")
    monkeypatch.setattr(apply_updates, "REPO_ROOT", local)
    return local, other


def push_new_commit(other):
    (other / "b.txt").write_text("two")
    run_git(other, "add", ".")
    run_git(other, "commit", "-q", "-m", "merged on GitHub")
    run_git(other, "push", "-q", "origin", "main")
    return run_git(other, "rev-parse", "HEAD")


def test_stale_main_is_updated_when_on_another_branch(clones):
    local, other = clones
    run_git(local, "checkout", "-q", "-b", "feature")
    latest = push_new_commit(other)

    apply_updates.update_main()

    assert run_git(local, "rev-parse", "main") == latest
    assert run_git(local, "branch", "--show-current") == "feature"


def test_stale_main_is_updated_when_on_main(clones):
    local, other = clones
    latest = push_new_commit(other)

    apply_updates.update_main()

    assert run_git(local, "rev-parse", "HEAD") == latest


def test_local_commits_on_main_stop_the_run(clones):
    local, _ = clones
    (local / "c.txt").write_text("local only")
    run_git(local, "add", ".")
    run_git(local, "commit", "-q", "-m", "not pushed")

    with pytest.raises(SystemExit, match="aren't on GitHub"):
        apply_updates.update_main()
