"""Applies the proposals you approved in a review file, on a new branch.

You run this yourself, after editing the review file, on the same branch:
    docs-impact-apply                     # this branch's review file
    docs-impact-apply <review file>       # or any review file
(Long form, without the short command installed:
    python -m docs_impact.workflow.apply_updates [<review file>])

- Only proposals marked "Decision: approved" are applied. Pending or rejected
  ones are skipped.
- If a section has changed since the proposal was written, the proposal is
  skipped with a warning rather than overwriting the newer text.
- Changes are committed on a new branch, docs-updates/<name>, started from main
  (not from the branch you're on), so docs changes never stack on a product
  branch. Nothing is pushed: check it with `git diff main` and open the pull
  request yourself.
"""

import argparse
import subprocess
import sys
from pathlib import Path

from docs_impact.managed_docs import REPO_ROOT, ManagedDoc, load_managed_docs
from docs_impact.mcp_server.guide import load_sections
from docs_impact.mcp_server.proposals import Proposal, read_proposals, review_path


def replace_section(doc: ManagedDoc, proposal: Proposal) -> str | None:
    """Swap one section's text for the proposed text. Returns a problem, or None."""
    sections = {s.section_id: s for s in load_sections(doc)}
    section = sections.get(proposal.section_id)
    if section is None:
        return "section no longer exists"
    if section.text.rstrip() != proposal.current_text.rstrip():
        return "section has changed since the proposal was written"

    # Keep the blank lines that separated this section from the next one.
    trailing = section.text[len(section.text.rstrip()) :]
    lines = doc.path.read_text(encoding="utf-8").splitlines(keepends=True)
    lines[section.start_line : section.end_line] = [
        proposal.proposed_text.rstrip() + trailing
    ]
    doc.path.write_text("".join(lines), encoding="utf-8")
    return None


def apply_approved(review_file: Path) -> tuple[list[Proposal], list[str], set[Path]]:
    """Apply every approved proposal. Returns (applied, skipped, files changed)."""
    docs = {d.id: d for d in load_managed_docs()}
    applied, skipped, changed = [], [], set()

    for p in read_proposals(review_file):
        label = f"Proposal {p.number} ({p.doc} · {p.section_id})"
        if p.decision != "approved":
            skipped.append(f"{label}: {p.decision}")
            continue
        if p.doc not in docs:
            skipped.append(f"{label}: unknown doc")
            continue
        problem = replace_section(docs[p.doc], p)
        if problem:
            skipped.append(f"{label}: SKIPPED, {problem}")
        else:
            applied.append(p)
            changed.add(docs[p.doc].path)
    return applied, skipped, changed


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout


def branch_exists(branch: str) -> bool:
    return bool(git("branch", "--list", branch).strip())


def update_main() -> None:
    """Bring local main up to date with GitHub's, so docs start from the latest.

    Only ever fast-forwards: if local main has commits GitHub doesn't, stop.
    """
    if "origin" not in git("remote").split():
        print("No 'origin' remote: using your local main as it is.")
        return
    git("fetch", "origin", "main")
    ahead = int(git("rev-list", "--count", "origin/main..main").strip() or 0)
    if ahead:
        sys.exit(
            f"Your local main has {ahead} commit(s) that aren't on GitHub "
            "(origin/main). Push them or remove them, then run this again."
        )
    behind = int(git("rev-list", "--count", "main..origin/main").strip() or 0)
    if not behind:
        return
    if git("branch", "--show-current").strip() == "main":
        git("merge", "--ff-only", "origin/main")
    else:
        git("branch", "-f", "main", "origin/main")
    print(f"Updated your local main with {behind} new commit(s) from GitHub.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Apply approved docs-impact proposals."
    )
    parser.add_argument(
        "review_file",
        type=Path,
        nargs="?",
        help="review file to apply (default: the current branch's review file)",
    )
    review_file = (parser.parse_args().review_file or review_path()).resolve()
    if not review_file.exists():
        sys.exit(
            f"No review file at {review_file}. Run /docs-impact on this branch first."
        )
    print(f"Applying approved proposals from {review_file.name}")

    approved = [p for p in read_proposals(review_file) if p.decision == "approved"]
    if not approved:
        print("No approved proposals in this review. Nothing changed.")
        return

    doc_paths = [str(d.path) for d in load_managed_docs()]
    if git("status", "--porcelain", "--", *doc_paths).strip():
        sys.exit(
            "The managed docs have uncommitted changes. Commit or stash them first."
        )

    branch = f"docs-updates/{review_file.stem}"
    if branch_exists(branch):
        sys.exit(
            f"Branch {branch} already exists, so these proposals may already be "
            f"applied.\nTo look at it:  git checkout {branch}\n"
            f"To apply again: git branch -D {branch}   (then re-run this command)"
        )
    # Always start from an up-to-date main, never from the branch you are on:
    # no stacked branches, and no docs built on an old copy of main.
    update_main()
    git("checkout", "-b", branch, "main")

    applied, skipped, changed = apply_approved(review_file)
    for message in skipped:
        print(f"  - {message}")
    if not applied:
        print(f"Nothing applied. Branch {branch} was created but has no new commits.")
        return

    titles = "\n".join(f"- {p.doc} · {p.section_id}" for p in applied)
    git("add", "--", *map(str, changed))
    git(
        "commit",
        "-m",
        f"Apply approved docs updates from {review_file.name}\n\n{titles}",
    )
    print(f"Applied {len(applied)} proposal(s) on branch {branch}:\n{titles}")
    print("Review with:  git diff main -- docs/")


def run() -> None:
    """Entry point: show git's own message instead of a traceback if git fails."""
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"git {' '.join(e.cmd[1:])} failed:\n{e.stderr.strip()}")


if __name__ == "__main__":
    run()
