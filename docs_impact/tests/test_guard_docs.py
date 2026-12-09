"""Tests for guard_docs.py: review-mode docs are blocked, everything else allowed."""

import json
import subprocess
import sys

from docs_impact.managed_docs import REPO_ROOT
from docs_impact.workflow.guard_docs import blocked_reason


def test_review_mode_doc_is_blocked(workspace):
    # In the test settings, the guide is in review mode.
    assert "review mode" in blocked_reason(str(workspace / "guide.md"))


def test_check_mode_doc_is_allowed(workspace):
    # ...the readme is in check mode: checked by /docs-impact, but editable.
    assert blocked_reason(str(workspace / "readme.md")) is None


def test_direct_mode_doc_is_allowed(workspace):
    # ...and the security doc is in direct mode.
    assert blocked_reason(str(workspace / "security.md")) is None


def test_other_files_are_allowed(workspace):
    assert blocked_reason(str(REPO_ROOT / "src" / "cli.py")) is None


def test_hook_exits_with_code_2_when_blocking(workspace):
    """Run the hook the way Claude Code does: JSON on stdin, check the exit code."""
    call = {
        "tool_name": "Edit",
        "tool_input": {"file_path": str(workspace / "guide.md")},
    }
    result = subprocess.run(
        [sys.executable, "-m", "docs_impact.workflow.guard_docs"],
        input=json.dumps(call),
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert result.returncode == 2
    assert "/docs-impact" in result.stderr
