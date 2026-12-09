"""Tests for product_diff.py: only product code counts as a change."""

import pytest

from docs_impact.workflow.product_diff import is_product_file


@pytest.mark.parametrize(
    "path",
    [
        "src/cli.py",
        "backend/api/routes.py",
        "frontend/src/components/SettingsPanel.jsx",
    ],
)
def test_product_code_counts(path):
    assert is_product_file(path)


@pytest.mark.parametrize(
    "path",
    [
        "tests/test_cli.py",  # tests
        "frontend/src/components/Sidebar.test.jsx",
        "backend/tests/test_routes.py",
        "frontend/src/components/SettingsPanel.css",  # styling
        "frontend/package.json",  # build files
        "docs/USER_GUIDE.md",  # docs
        "docs_impact/mcp_server/server.py",  # this tool itself
        "README.md",
    ],
)
def test_everything_else_is_ignored(path):
    assert not is_product_file(path)
