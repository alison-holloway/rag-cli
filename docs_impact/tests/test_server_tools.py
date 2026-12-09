"""Tests for server.py, through a real MCP client (connected in memory).

These call the tools exactly as Claude Code would: by name, with arguments.
The key promise: propose_update writes to the review file and never the doc.
"""

import pytest
from mcp import Client

from docs_impact.mcp_server.server import mcp

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def call(tool: str, **args):
    async with Client(mcp, raise_exceptions=True) as client:
        return await client.call_tool(tool, args)


def text_of(result) -> str:
    return "".join(c.text for c in result.content)


async def test_the_server_offers_exactly_these_tools():
    async with Client(mcp) as client:
        names = {t.name for t in (await client.list_tools()).tools}
    assert names == {
        "list_sections",
        "get_section",
        "search_guide",
        "start_review",
        "propose_update",
        "finish_review",
    }


async def test_review_and_check_docs_are_exposed_direct_docs_are_not(workspace):
    # Test settings: user-guide is "review", readme is "check", security "direct".
    result = await call("list_sections")
    docs = {s["doc"] for s in result.structured_content["result"]}
    assert docs == {"user-guide", "readme"}

    result = await call(
        "get_section", doc="security", section_id="Error Message Security"
    )
    assert result.is_error
    assert "unchecked doc" in text_of(result)


async def test_get_section_returns_the_text(workspace):
    result = await call(
        "get_section", doc="user-guide", section_id="CLI > Managing Documents"
    )
    assert "rag-cli remove" in text_of(result)


async def test_propose_update_writes_the_review_and_never_the_doc(workspace):
    guide = workspace / "guide.md"
    before = guide.read_text()

    await call("start_review", changed_files=["src/cli.py"])
    result = await call(
        "propose_update",
        doc="user-guide",
        section_id="Querying Documents",
        proposed_text="## Querying Documents\n\nNow with --json.\n",
        reason="New --json option on query.",
        confidence="high",
    )
    await call("finish_review", summary="One section needs updating.")

    assert not result.is_error
    assert guide.read_text() == before  # the doc is untouched

    review = (workspace / "reviews" / "test-run.md").read_text()
    assert "## Proposal 1: user-guide · Querying Documents" in review
    assert "Decision: pending" in review
    assert "Now with --json." in review
    assert "--top-k 5" in review  # the server copied the current text itself
    assert "One section needs updating." in review


async def test_unknown_section_is_a_helpful_error(workspace):
    result = await call(
        "propose_update",
        doc="user-guide",
        section_id="Nope",
        proposed_text="x",
        reason="x",
        confidence="low",
    )
    assert result.is_error
    assert "list_sections" in text_of(result)
