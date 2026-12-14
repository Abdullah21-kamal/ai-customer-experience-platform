"""Renders docs/assets/architecture.html to docs/assets/architecture.png with the locally installed Edge.

    uv run python docs/assets/render_architecture.py
"""
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1800, "height": 1000}, device_scale_factor=2)
    page.goto((HERE / "architecture.html").as_uri())
    page.wait_for_timeout(300)
    page.screenshot(path=str(HERE / "architecture.png"))
    browser.close()
print(HERE / "architecture.png")
