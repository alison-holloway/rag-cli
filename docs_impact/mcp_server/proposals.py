"""The review file: where proposed doc updates are recorded for a human to approve.

This file owns the review format in both directions:
- writing it (start_review, add_proposal, write_summary), used by the MCP tools
- reading it back (read_proposals), used by workflow/apply_updates.py

Nothing here ever writes to a managed doc. It only writes to docs_impact/reviews/.
"""

import os
import re
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from docs_impact.managed_docs import REPO_ROOT, ManagedDoc
from docs_impact.mcp_server.guide import Section

DEFAULT_REVIEWS_DIR = Path(__file__).resolve().parent.parent / "reviews"
SUMMARY_PLACEHOLDER = "_Run in progress: the summary is written at the end._"

HOW_TO_APPROVE = """\
> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch, or
> `docs-impact-apply <this file>` for a review downloaded from a PR check.
> Only approved proposals are applied, on a new branch from `main`."""


@dataclass
class Proposal:
    number: int
    doc: str
    section_id: str
    file: str
    decision: str  # "pending", "approved" or "rejected"
    confidence: str
    reason: str
    current_text: str
    proposed_text: str


# --- Where the review file lives ---------------------------------------------


def review_name() -> str:
    """One review per branch: the current git branch name, made filename-safe."""
    name = os.environ.get("DOCS_IMPACT_REVIEW_NAME")
    if not name:
        name = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    return re.sub(r"[^A-Za-z0-9._-]+", "-", name)


def review_path() -> Path:
    reviews_dir = Path(os.environ.get("DOCS_IMPACT_REVIEWS_DIR", DEFAULT_REVIEWS_DIR))
    return reviews_dir / f"{review_name()}.md"


# --- Writing -------------------------------------------------------------------


def fenced(text: str) -> str:
    """Wrap text in a ~~~~ fence longer than any ~ run inside it."""
    longest = max((len(m) for m in re.findall(r"~+", text)), default=0)
    fence = "~" * max(4, longest + 1)
    return f"{fence}markdown\n{text.rstrip()}\n{fence}\n"


def start_review(changed_files: list[str]) -> Path:
    """Begin a fresh review file for this branch (replacing any earlier run)."""
    path = review_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    files = "\n".join(f"- `{f}`" for f in changed_files) or "- _(none)_"
    path.write_text(
        f"# Docs impact review: {review_name()}\n\n"
        f"Generated: {date.today().isoformat()} · Compared with: main\n\n"
        f"{HOW_TO_APPROVE}\n\n"
        f"## Product files changed\n\n{files}\n\n"
        f"## Summary\n\n{SUMMARY_PLACEHOLDER}\n"
    )
    return path


def add_proposal(
    doc: ManagedDoc, section: Section, proposed_text: str, reason: str, confidence: str
) -> int:
    """Append one proposal to the review file. Returns its number."""
    path = review_path()
    if not path.exists():
        start_review([])
    number = len(read_proposals(path)) + 1
    reason = " ".join(reason.split())  # keep it on one line
    with open(path, "a", encoding="utf-8") as f:
        f.write(
            f"\n---\n\n## Proposal {number}: {doc.id} · {section.section_id}\n\n"
            f"- Doc: {doc.id}\n"
            f"- Section: {section.section_id}\n"
            f"- File: {doc.display_path}\n"
            f"- Decision: pending\n"
            f"- Confidence: {confidence}\n"
            f"- Reason: {reason}\n\n"
            f"### Current text\n\n{fenced(section.text)}\n"
            f"### Proposed text\n\n{fenced(proposed_text)}"
        )
    return number


def write_summary(summary: str) -> Path:
    """Fill in the Summary section of the review file."""
    path = review_path()
    if not path.exists():
        start_review([])
    text = path.read_text(encoding="utf-8")
    path.write_text(
        text.replace(SUMMARY_PLACEHOLDER, summary.strip(), 1), encoding="utf-8"
    )
    return path


# --- Reading (used by apply_updates.py) ----------------------------------------

PROPOSAL_HEADING = re.compile(r"^## Proposal (\d+):", re.MULTILINE)
FIELD = re.compile(
    r"^- (Doc|Section|File|Decision|Confidence|Reason): (.*)$", re.MULTILINE
)
TEXT_BLOCK = r"### {} text\n\n(~{{4,}})markdown\n(.*?)\n\1\n"


def read_proposals(path: Path) -> list[Proposal]:
    """Parse every proposal in a review file."""
    text = path.read_text(encoding="utf-8")
    starts = [m.start() for m in PROPOSAL_HEADING.finditer(text)] + [len(text)]

    proposals = []
    for start, end in zip(starts, starts[1:]):
        block = text[start:end]
        fields = dict(FIELD.findall(block))
        current = re.search(TEXT_BLOCK.format("Current"), block, re.DOTALL)
        proposed = re.search(TEXT_BLOCK.format("Proposed"), block, re.DOTALL)
        decision = fields.get("Decision", "").strip().split()
        proposals.append(
            Proposal(
                number=int(PROPOSAL_HEADING.match(block).group(1)),
                doc=fields.get("Doc", "").strip(),
                section_id=fields.get("Section", "").strip(),
                file=fields.get("File", "").strip(),
                decision=decision[0].lower() if decision else "pending",
                confidence=fields.get("Confidence", "").strip(),
                reason=fields.get("Reason", "").strip(),
                current_text=current.group(2) if current else "",
                proposed_text=proposed.group(2) if proposed else "",
            )
        )
    return proposals
