"""Splits a managed Markdown doc into sections: the "articles" of our help centre.

A section is one heading plus everything up to the next heading (of any
level). Its id is its heading path, e.g. "CLI Interface > Managing Documents",
because some headings, such as "Managing Documents", appear more than once.

Lines starting with "#" inside code blocks (bash comments) are not headings.
"""

import re
from dataclasses import dataclass

from docs_impact.managed_docs import ManagedDoc

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


@dataclass
class Section:
    doc: str  # managed doc id, e.g. "user-guide"
    section_id: str  # heading path, e.g. "CLI Interface > Querying Documents"
    heading: str  # the heading text alone
    level: int  # 1 for "#", 2 for "##", ...
    position: int  # 1, 2, 3 ... in document order
    start_line: int  # index of the heading line
    end_line: int  # index one past the section's last line
    text: str  # the full Markdown, heading included


def split_sections(markdown: str, doc_id: str) -> list[Section]:
    """Split Markdown text into sections, in document order."""
    lines = markdown.splitlines(keepends=True)

    # 1. Find the real headings, skipping anything inside a code fence.
    headings = []  # (line index, level, text)
    open_fence = None
    for i, line in enumerate(lines):
        fence = FENCE.match(line)
        if fence:
            marker = fence.group(1)
            if open_fence is None:
                open_fence = marker
            elif marker[0] == open_fence[0] and len(marker) >= len(open_fence):
                open_fence = None
            continue
        if open_fence is None:
            match = HEADING.match(line)
            if match:
                headings.append((i, len(match.group(1)), match.group(2)))

    # 2. Turn each heading into a section running to the next heading.
    sections = []
    path: list[tuple[int, str]] = []  # the chain of parent headings
    seen: dict[str, int] = {}
    for n, (start, level, text) in enumerate(headings):
        end = headings[n + 1][0] if n + 1 < len(headings) else len(lines)

        path = [(lvl, t) for lvl, t in path if lvl < level] + [(level, text)]
        # Leave the document title (the "#" heading) out of the path, for brevity.
        parts = [t for lvl, t in path if lvl > 1] or [text]
        section_id = " > ".join(parts)
        seen[section_id] = seen.get(section_id, 0) + 1
        if seen[section_id] > 1:
            section_id += f" ({seen[section_id]})"

        sections.append(
            Section(
                doc=doc_id,
                section_id=section_id,
                heading=text,
                level=level,
                position=n + 1,
                start_line=start,
                end_line=end,
                text="".join(lines[start:end]),
            )
        )
    return sections


def load_sections(doc: ManagedDoc) -> list[Section]:
    """Read a managed doc from disk and split it into sections."""
    return split_sections(doc.path.read_text(encoding="utf-8"), doc.id)


def find_section(doc: ManagedDoc, section_id: str) -> Section:
    """Find one section by id, or raise KeyError with a helpful message."""
    for section in load_sections(doc):
        if section.section_id == section_id:
            return section
    raise KeyError(
        f"No section {section_id!r} in {doc.id}. Use list_sections to see ids."
    )
