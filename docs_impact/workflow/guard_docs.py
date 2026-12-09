"""Claude Code hook: stops Claude editing a managed doc that's in "review" mode.

Claude Code runs this before every Edit or Write (see .claude/settings.json).
It receives the tool call as JSON on stdin. If the file is a managed doc in
review mode, it exits with code 2: Claude Code then cancels the edit and shows
Claude the message, which points it to /docs-impact instead.

Docs in "check" or "direct" mode, and every other file, are let through
(exit code 0).
Switch a doc's mode in docs_impact/managed_docs.toml.
"""

import json
import sys
from pathlib import Path

from docs_impact.managed_docs import load_managed_docs

BLOCK = 2  # the exit code Claude Code treats as "refuse this tool call"


def blocked_reason(file_path: str) -> str | None:
    """Why this file can't be edited directly, or None if it can."""
    target = Path(file_path).resolve()
    for doc in load_managed_docs():
        if doc.mode == "review" and doc.path.resolve() == target:
            return (
                f"{doc.display_path} is in review mode, so can't be edited directly. "
                "Use /docs-impact to propose changes for human approval, or switch its "
                "mode to 'direct' in docs_impact/managed_docs.toml."
            )
    return None


def main() -> None:
    call = json.load(sys.stdin)
    file_path = call.get("tool_input", {}).get("file_path")
    reason = blocked_reason(file_path) if file_path else None
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(BLOCK)


if __name__ == "__main__":
    main()
