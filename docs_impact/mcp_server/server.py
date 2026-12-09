"""The docs MCP server: the complete list of what an AI agent may do with the docs.

An MCP *server* offers *tools*. An MCP *client* (Claude Code, Claude Desktop,
another agent) starts this file, asks which tools exist, and calls them. The
client never touches the doc files itself; it can only do what's listed here.

    Read:     list_sections, get_section, search_guide
    Propose:  start_review, propose_update, finish_review

There is deliberately no tool that edits a doc. Proposals go into a review
file, and only you apply them (workflow/apply_updates.py).

Run by Claude Code via .mcp.json:  python -m docs_impact.mcp_server.server
"""

from typing import Literal

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from docs_impact.managed_docs import checked_docs, get_checked_doc
from docs_impact.mcp_server import proposals
from docs_impact.mcp_server.guide import find_section, load_sections
from docs_impact.mcp_server.search import search_sections

mcp = MCPServer(
    "docs-impact",
    instructions=(
        "Read, search and propose updates to this project's managed docs "
        "(user guide, security guide and READMEs). You cannot edit the docs: "
        "propose changes and a human approves them."
    ),
)
READ_ONLY = ToolAnnotations(read_only_hint=True)


def lookup(doc: str, section_id: str | None = None):
    """Turn a bad doc or section id into an error message the agent can act on."""
    try:
        managed = get_checked_doc(doc)
        return (managed, find_section(managed, section_id)) if section_id else managed
    except KeyError as e:
        raise ToolError(str(e.args[0])) from e


# --- Read ----------------------------------------------------------------------


@mcp.tool(annotations=READ_ONLY)
def list_sections(doc: str | None = None) -> list[dict]:
    """List every section of the managed docs (or of one doc): its doc, id,
    heading, level and position. Use the doc and id with get_section."""
    docs = [lookup(doc)] if doc else checked_docs()
    return [
        {
            "doc": s.doc,
            "section_id": s.section_id,
            "heading": s.heading,
            "level": s.level,
            "position": s.position,
        }
        for d in docs
        for s in load_sections(d)
    ]


@mcp.tool(annotations=READ_ONLY)
def get_section(doc: str, section_id: str) -> str:
    """Get the full Markdown text of one section."""
    _, section = lookup(doc, section_id)
    return section.text


@mcp.tool(annotations=READ_ONLY)
def search_guide(query: str, top_k: int = 5) -> list[dict]:
    """Find the sections most related to a question or a product change, across
    all managed docs (semantic search). Describe the change in plain words and
    include exact names, such as option names, labels and default values."""
    return search_sections(query, top_k)


# --- Propose (writes only to docs_impact/reviews/, never to a doc) ----------------


@mcp.tool()
def start_review(changed_files: list[str]) -> str:
    """Start a fresh review file for this branch, listing the product files that
    changed. Call once at the start of a run; replaces any earlier run's file."""
    return f"Started review: {proposals.start_review(changed_files)}"


@mcp.tool()
def propose_update(
    doc: str,
    section_id: str,
    proposed_text: str,
    reason: str,
    confidence: Literal["high", "medium", "low"],
) -> str:
    """Propose a replacement for one whole section (heading included). It is
    recorded for human review; the doc itself is NOT changed. The server copies
    the section's current text itself, so give only the new text."""
    managed, section = lookup(doc, section_id)
    number = proposals.add_proposal(managed, section, proposed_text, reason, confidence)
    return f"Recorded proposal {number} in {proposals.review_path()}"


@mcp.tool()
def finish_review(summary: str) -> str:
    """Write the run's summary into the review file. If nothing needs updating,
    say so plainly, e.g. 'No documentation updates needed: ...'."""
    return f"Summary written to {proposals.write_summary(summary)}"


if __name__ == "__main__":
    mcp.run("stdio")  # talk to the client over stdin/stdout
