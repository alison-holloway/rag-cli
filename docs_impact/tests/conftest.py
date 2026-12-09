"""Shared test setup: a throwaway copy of the managed docs in a temp folder.

Every test that uses the `workspace` fixture works on these copies, so no
test can touch the real docs/USER_GUIDE.md or docs/SECURITY.md.
"""

from pathlib import Path

import pytest

SAMPLE_GUIDE = """\
# Sample Guide

## Querying Documents

Ask questions:

```bash
# Basic query (this line is a comment, not a heading)
rag-cli query "What is RAG?" --top-k 5
```

## Web UI

### Managing Documents

Click **Delete** to remove a document.

## CLI

### Managing Documents

Run `rag-cli remove`.
"""

SAMPLE_README = """\
# Sample README

## Settings

Use the Context Chunks slider.
"""

SAMPLE_SECURITY = """\
# Security Guide

## Error Message Security

Error messages show file names, never full paths.
"""


@pytest.fixture
def workspace(tmp_path: Path, monkeypatch) -> Path:
    """Temp docs (one per mode), settings and reviews folder, via env vars."""
    (tmp_path / "guide.md").write_text(SAMPLE_GUIDE)
    (tmp_path / "security.md").write_text(SAMPLE_SECURITY)
    (tmp_path / "readme.md").write_text(SAMPLE_README)
    (tmp_path / "settings.toml").write_text(
        f"""
[[doc]]
id = "user-guide"
path = "{tmp_path / "guide.md"}"
mode = "review"

[[doc]]
id = "security"
path = "{tmp_path / "security.md"}"
mode = "direct"

[[doc]]
id = "readme"
path = "{tmp_path / "readme.md"}"
mode = "check"
"""
    )
    monkeypatch.setenv("DOCS_IMPACT_SETTINGS", str(tmp_path / "settings.toml"))
    monkeypatch.setenv("DOCS_IMPACT_REVIEWS_DIR", str(tmp_path / "reviews"))
    monkeypatch.setenv("DOCS_IMPACT_REVIEW_NAME", "test-run")
    return tmp_path
