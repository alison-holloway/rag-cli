#!/usr/bin/env python3
"""Take the Web UI screenshots used in docs/USER_GUIDE.md.

Runs its own copy of the app, so it never touches your real knowledge base
or a web app you already have running:

- builds the frontend into a temporary folder and serves it on --ui-port
- starts the backend on --api-port with a temporary, empty vector store
- uploads the sample documents in examples/documents/ through the UI
- asks one question from examples/sample_queries.txt (needs Ollama running)
- saves PNGs to docs/images/ (or --out)

Run it again whenever the Web UI changes, to refresh every screenshot.

Requirements: pip install -r tools/requirements-screenshots.txt, Google Chrome,
Node (for the frontend build) and Ollama with the configured model.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DOCS = sorted((ROOT / "examples" / "documents").glob("*.md"))
QUESTION = "What is the difference between supervised and unsupervised learning?"

# The frontend calls this address; the page is pointed at the private
# backend started below instead.
FRONTEND_API = "http://localhost:8000"

# Runs in the page before the app: sends API calls to the private backend,
# and lets the script hold an upload open (window.__hold) to show progress.
PAGE_SETUP = """
localStorage.setItem('rag-assistant-welcome-completed', 'true');
localStorage.setItem('rag-cli-theme', 'light');
const realFetch = window.fetch;
window.__hold = null;
window.fetch = async (url, options) => {
  if (typeof url === 'string' || url instanceof URL) {
    url = String(url).replace('%(frontend_api)s', '%(private_api)s');
    if (url.includes('/api/upload') && window.__hold) await window.__hold;
  }
  return realFetch(url, options);
};
"""


def wait_for(url: str, timeout: float = 120) -> None:
    """Wait until a URL answers, or fail."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=2)
            return
        except Exception:
            time.sleep(1)
    sys.exit(f"Timed out waiting for {url}")


def start_servers(tmp: Path, api_port: int, ui_port: int) -> list[subprocess.Popen]:
    """Build the frontend, then start the backend and a static file server."""
    dist = tmp / "dist"
    print("Building the frontend...")
    subprocess.run(
        ["npm", "run", "build", "--", "--outDir", str(dist), "--emptyOutDir"],
        cwd=ROOT / "frontend",
        check=True,
        capture_output=True,
    )
    env = {
        **os.environ,
        "CHROMA_PERSIST_DIR": str(tmp / "vector_db"),
        "DEFAULT_LLM_PROVIDER": "ollama",
    }
    log = open(tmp / "servers.log", "w")  # noqa: SIM115 - closed with the process
    api = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.main:app", "--port", str(api_port)],
        cwd=ROOT,
        env=env,
        stdout=log,
        stderr=log,
    )
    ui = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(ui_port), "--bind", "127.0.0.1"],
        cwd=dist,
        stdout=log,
        stderr=log,
    )
    print("Starting the backend (loads the embedding model)...")
    wait_for(f"http://127.0.0.1:{api_port}/api/health")
    wait_for(f"http://localhost:{ui_port}/")
    return [api, ui]


async def take_screenshots(out: Path, api_port: int, ui_port: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        # The backend only accepts browser calls from ports 5173 and 3000, which
        # a running web app may already use. This throwaway browser only visits
        # the two local servers above, so it skips that cross-site check.
        browser = await p.chromium.launch(
            channel="chrome", headless=True, args=["--disable-web-security"]
        )
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        # Safeguard: never reach a real web app's backend on port 8000.
        await page.route(f"{FRONTEND_API}/**", lambda route: route.abort())
        # Skip the welcome screen, use light mode, use the private backend.
        await page.add_init_script(
            PAGE_SETUP
            % {
                "frontend_api": FRONTEND_API,
                "private_api": f"http://127.0.0.1:{api_port}",
            }
        )
        await page.goto(f"http://localhost:{ui_port}/")
        try:
            await page.wait_for_selector(".message-input input")
        except Exception:
            await page.screenshot(path=out / "debug-failed.png")
            raise
        await page.wait_for_timeout(1000)

        async def shot(name: str) -> None:
            await page.wait_for_timeout(500)
            await page.screenshot(path=out / f"{name}.png")
            print(f"  saved {name}.png")

        await shot("web-main-chat")

        # At desktop width the Documents sidebar is always open. Hold the
        # first upload open so "Uploading..." shows.
        await page.evaluate(
            "() => { window.__hold = new Promise(r => (window.__release = r)); }"
        )
        upload = page.locator(".document-upload input[type=file]")
        await upload.set_input_files(SAMPLE_DOCS[0])
        await page.wait_for_selector(".upload-progress.uploading")
        await shot("web-uploading")
        await page.evaluate("window.__hold = null; window.__release()")
        await page.wait_for_selector(".notification")
        await shot("web-upload-success")

        for doc in SAMPLE_DOCS[1:]:
            await page.wait_for_selector(".upload-zone:not(.uploading)")
            await upload.set_input_files(doc)
            await page.wait_for_selector(".upload-zone.uploading", state="detached")
        await page.wait_for_function(
            f"document.querySelectorAll('.doc-name').length >= {len(SAMPLE_DOCS)}"
        )
        # Notifications close themselves after 5 seconds.
        await page.wait_for_selector(".notification", state="detached", timeout=20_000)
        await shot("web-document-list")

        await page.click(".settings-btn")
        await shot("web-settings")
        await page.click(".settings-btn")

        await page.fill(".message-input input", QUESTION)
        await page.keyboard.press("Enter")
        await page.wait_for_selector(".loading-indicator")
        await shot("web-asking")

        print("Waiting for the answer from Ollama...")
        await page.wait_for_selector(".sources summary", timeout=300_000)
        await page.click(".sources summary")
        await shot("web-response-with-sources")

        await browser.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "docs" / "images")
    parser.add_argument("--api-port", type=int, default=8011)
    parser.add_argument("--ui-port", type=int, default=5181)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        servers = start_servers(Path(tmp), args.api_port, args.ui_port)
        try:
            asyncio.run(take_screenshots(args.out, args.api_port, args.ui_port))
        finally:
            for server in servers:
                server.terminate()
                server.wait()
    print(f"Done. Screenshots are in {args.out}")


if __name__ == "__main__":
    main()
