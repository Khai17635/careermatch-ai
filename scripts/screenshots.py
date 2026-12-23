"""Capture synthetic demo pages using installed Chrome and optional Playwright."""

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8593"


def capture() -> None:
    folder = Path("docs/screenshots")
    folder.mkdir(exist_ok=True, parents=True)
    server = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8593"],
        stdout=subprocess.DEVNULL,
    )
    try:
        for _ in range(60):
            if server.poll() is not None:
                raise RuntimeError("Could not start the local dashboard")
            try:
                with urllib.request.urlopen(URL + "/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(1)
        with sync_playwright() as browser_api:
            browser = browser_api.chromium.launch(
                channel="chrome",
                headless=True,
                args=["--disable-gpu", "--disable-background-networking"],
            )
            page = browser.new_page(viewport={"width": 1400, "height": 1020})
            page.set_default_timeout(90000)
            page.goto(URL)
            page.get_by_text("Skill inventory", exact=True).wait_for()
            for label, name in [
                ("Job Matching", "matching"),
                ("Job Recommendations", "ranking"),
                ("Evaluation Dashboard", "evaluation"),
                ("Resume Analyzer", "analyzer"),
            ]:
                page.get_by_role("button", name=label, exact=True).click()
                page.get_by_role("heading", name=label, exact=True).first.wait_for()
                if name != "analyzer":
                    page.locator(".js-plotly-plot").first.wait_for()
                else:
                    page.locator('[data-testid="stSelectbox"]').first.click(timeout=10000)
                    page.get_by_text("Tiếng Việt", exact=True).first.click(timeout=10000)
                    page.get_by_role("heading", name="Phân tích CV").first.wait_for(timeout=15000)
                page.wait_for_timeout(1600)
                if page.locator('[data-testid="stException"]').count():
                    raise RuntimeError("Dashboard exception")
                page.screenshot(path=folder / f"{name}.png")
                print(f"Captured {name}", flush=True)
            page.set_viewport_size({"width": 390, "height": 844})
            page.reload()
            page.locator('[data-testid="stMetric"]').first.wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=15)


if __name__ == "__main__":
    capture()
