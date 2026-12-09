"""Reads managed_docs.toml: which docs docs-impact manages, and each one's mode.

The MCP server, apply_updates.py and the guard_docs.py hook all read the
settings through this one file, so they always agree on each doc's mode:

    mode      /docs-impact checks it    Claude may edit it directly
    review    yes                       no (the guard hook blocks it)
    check     yes                       yes
    direct    no                        yes
"""

import os
from dataclasses import dataclass
from pathlib import Path

import tomllib

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SETTINGS = Path(__file__).resolve().parent / "managed_docs.toml"
MODES = ("review", "check", "direct")
CHECKED_MODES = ("review", "check")  # the modes /docs-impact looks at


@dataclass(frozen=True)
class ManagedDoc:
    """One managed document, for example the user guide."""

    id: str  # short name used by the MCP tools, e.g. "user-guide"
    path: Path  # absolute path to the Markdown file
    mode: str  # "review", "check" or "direct"

    @property
    def display_path(self) -> str:
        """The path relative to the repo, for reports (absolute if outside it)."""
        try:
            return str(self.path.relative_to(REPO_ROOT))
        except ValueError:
            return str(self.path)


def settings_file() -> Path:
    """Where the settings live. Tests point DOCS_IMPACT_SETTINGS at a temp file."""
    return Path(os.environ.get("DOCS_IMPACT_SETTINGS", DEFAULT_SETTINGS))


def load_managed_docs() -> list[ManagedDoc]:
    """Every doc listed in the settings file, whatever its mode."""
    with open(settings_file(), "rb") as f:
        settings = tomllib.load(f)

    docs = []
    for entry in settings.get("doc", []):
        mode = entry.get("mode", "review")
        if mode not in MODES:
            raise ValueError(
                f"{entry['id']}: mode must be one of {MODES}, not {mode!r}"
            )
        docs.append(
            ManagedDoc(id=entry["id"], path=REPO_ROOT / entry["path"], mode=mode)
        )
    return docs


def checked_docs() -> list[ManagedDoc]:
    """Docs in review or check mode: the ones /docs-impact and the MCP server use."""
    return [doc for doc in load_managed_docs() if doc.mode in CHECKED_MODES]


def get_checked_doc(doc_id: str) -> ManagedDoc:
    """Look up a checked doc by its id, with a helpful error if it isn't one."""
    for doc in checked_docs():
        if doc.id == doc_id:
            return doc
    available = ", ".join(d.id for d in checked_docs()) or "none"
    raise KeyError(f"Unknown or unchecked doc {doc_id!r}. Checked docs: {available}")
