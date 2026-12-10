"""Capture a real runtime screenshot of the /demo page using Playwright.

Usage:
    pip install playwright && playwright install chromium
    python scripts/capture_screenshots.py

Output:
    assets/runtime-screenshot.png
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000"
OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "runtime-screenshot.png"


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
        page.fill("#text", "这是一条用于截图演示的事件")
        page.click("#publish")
        page.wait_for_timeout(1200)
        page.screenshot(path=str(OUTPUT), full_page=True)
        browser.close()
    print(f"saved: {OUTPUT}")


if __name__ == "__main__":
    main()
