#!/usr/bin/env python3
"""Headless browser regression checks: the chart workflow, and the page served by the engine."""
from __future__ import annotations

import io
import socket
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import openpyxl
import uvicorn
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from redata.engine import Engine  # noqa: E402
from redata.server import create_app  # noqa: E402


def main() -> None:
    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(ROOT), **kwargs)

        def log_message(self, format, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = page.goto(
                f"http://127.0.0.1:{server.server_port}/",
                wait_until="domcontentloaded",
            )
            assert response is not None and response.status == 200, "ReData page did not load"

            # The bundled sample dataset should make the visualization studio usable
            # without a file upload, so this covers the main rendering regression.
            page.locator('button[data-view="visualize"]').first.click()
            chart = page.locator("#chartHost svg")
            chart.wait_for(state="visible", timeout=10_000)
            assert chart.count() > 0, "Visualization studio did not render an SVG chart"

            # Regression assertion: the chart-help paragraph must be a real div.hint,
            # not a malformed custom tag such as <div<div ...>.
            help_text = page.locator("div.hint").filter(
                has_text="Hover or tap a mark to inspect its value."
            )
            assert help_text.count() == 1, "Chart-help markup is missing or malformed"

            page.get_by_role("button", name="Update chart").click()
            page.locator("#chartHost svg").wait_for(state="visible", timeout=10_000)
            assert not errors, "Uncaught browser errors: " + "; ".join(errors)
            print("PASS: page loads in Chromium")
            print("PASS: visualization studio renders an SVG chart")
            print("PASS: chart-help paragraph is valid div.hint markup")
            print("PASS: Update chart re-renders without uncaught JavaScript errors")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def two_sheet_workbook() -> bytes:
    book = openpyxl.Workbook()
    book.active.append(["city", "amount"])
    book.active.append(["Pune", 10])
    second = book.create_sheet("Second")
    second.append(["item", "qty"])
    second.append(["pen", 7])
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def engine_page_checks() -> None:
    """The page's own workers must run under the policy the engine sends.

    A static server sends no Content-Security-Policy, so only a page served by
    the engine shows a policy that is too strict for the workers.
    """
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}/"
    workbook = {"name": "book.xlsx", "mimeType": "application/octet-stream", "buffer": two_sheet_workbook()}

    with tempfile.TemporaryDirectory(prefix="redata-browser-") as workspace:
        engine = Engine(workspace, threads=1)
        engine.start_pipeline(background=False)
        app = create_app(engine, "browser-test-token", port, ui_root=str(ROOT))
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.time() + 10
            while not server.started:
                assert time.time() < deadline, "The engine did not start"
                time.sleep(0.05)

            with sync_playwright() as p:
                browser = p.chromium.launch()

                def without_engine(route):
                    """Same page and headers, but in browser-only mode, which parses Excel in a worker."""
                    response = route.fetch()
                    route.fulfill(response=response,
                                  body=response.text().replace("window.REDATA_ENGINE=", "window.unused="))

                for mode in ("engine", "browser-only"):
                    page = browser.new_page()
                    if mode == "browser-only":
                        page.route(url, without_engine)
                    response = page.goto(url, wait_until="domcontentloaded")
                    assert response is not None and response.headers.get("content-security-policy"), \
                        "The engine page has no Content-Security-Policy, so this check proves nothing"
                    # The first view is drawn once /api/status answers; a click before that is lost.
                    page.locator("#workspaceContent > *").first.wait_for(state="attached", timeout=10_000)

                    page.locator('[data-view="sql"]').first.click()
                    page.get_by_role("button", name="Run query").first.click()
                    result = page.locator("#sqlMessage .result-message.error").or_(
                        page.locator("#sqlMessage").get_by_text("Query completed in"))
                    result.wait_for(state="visible", timeout=20_000)
                    assert "Query completed in" in result.inner_text(), f"SQL lab ({mode}): {result.inner_text()}"
                    print(f"PASS: SQL lab runs a query on the engine's page ({mode} mode)")

                    page.locator("#fileInput").set_input_files(workbook)
                    page.locator("#importSheet option", has_text="Second").wait_for(state="attached", timeout=20_000)
                    print(f"PASS: Excel import lists both worksheets on the engine's page ({mode} mode)")
                    page.close()
                browser.close()
        finally:
            server.should_exit = True
            thread.join(timeout=5)
            sock.close()
            engine.close()


if __name__ == "__main__":
    main()
    engine_page_checks()
