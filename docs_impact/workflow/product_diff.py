"""Prints what changed in the *product* on this branch, compared with main.

"Product" means the code users meet: the CLI (src/), the web UI components
(frontend/src/) and the REST API (backend/). Tests, build files, styling and
docs are left out, so the agent only sees changes that could affect the docs.

Usage:  python -m docs_impact.workflow.product_diff [--base main]
"""

import argparse
import subprocess
from fnmatch import fnmatch

from docs_impact.managed_docs import REPO_ROOT

PRODUCT_PATHS = ("src/", "frontend/src/", "backend/")

IGNORED = (
    # tests
    *("tests/*", "*/tests/*", "*/__tests__/*", "*/test_*.py", "*.test.*", "*.spec.*"),
    # styling and images
    *("*.css", "*.svg", "*.png", "*.ico"),
    # docs
    "*.md",
    # build files
    *("*package.json", "*package-lock.json", "*.lock", "*vite.config.*"),
)


def is_product_file(path: str) -> bool:
    return path.startswith(PRODUCT_PATHS) and not any(fnmatch(path, p) for p in IGNORED)


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout


def changed_product_files(base: str = "main") -> list[str]:
    # "base...HEAD" means: only what this branch changed since it left base.
    changed = git("diff", "--name-only", f"{base}...HEAD").splitlines()
    return [f for f in changed if is_product_file(f)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="main", help="branch to compare with")
    base = parser.parse_args().base

    files = changed_product_files(base)
    if not files:
        print(f"No product code changes compared with {base}.")
        return
    print("Changed product files:")
    print("\n".join(f"- {f}" for f in files))
    print("\n" + git("diff", f"{base}...HEAD", "--", *files))


if __name__ == "__main__":
    main()
