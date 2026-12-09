"""Tests for guide.py: the docs split into the right sections."""

from docs_impact.managed_docs import load_managed_docs
from docs_impact.mcp_server.guide import split_sections
from docs_impact.tests.conftest import SAMPLE_GUIDE


def test_splits_into_sections_in_order():
    ids = [s.section_id for s in split_sections(SAMPLE_GUIDE, "user-guide")]
    assert ids == [
        "Sample Guide",
        "Querying Documents",
        "Web UI",
        "Web UI > Managing Documents",
        "CLI",
        "CLI > Managing Documents",
    ]


def test_comments_inside_code_blocks_are_not_headings():
    query = split_sections(SAMPLE_GUIDE, "user-guide")[1]
    assert "# Basic query" in query.text
    assert "--top-k 5" in query.text


def test_sections_rebuild_the_whole_document():
    sections = split_sections(SAMPLE_GUIDE, "user-guide")
    assert "".join(s.text for s in sections) == SAMPLE_GUIDE


def test_real_docs_split_without_losing_text():
    """The real USER_GUIDE.md and SECURITY.md: every line lands in a section."""
    for doc in load_managed_docs():
        text = doc.path.read_text()
        sections = split_sections(text, doc.id)
        assert len(sections) > 5
        assert "".join(s.text for s in sections) == text
        ids = [s.section_id for s in sections]
        assert len(ids) == len(set(ids)), "section ids must be unique"
