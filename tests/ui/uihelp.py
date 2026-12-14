"""Small helpers to drive the Streamlit web app with Playwright and the locally installed Microsoft Edge
(channel="msedge": no browser download). Used by tests/ui/run_ui_journeys.py."""
from __future__ import annotations

import time

BASE = "http://127.0.0.1:8501"


def settle(page, timeout: float = 900.0, quiet: float = 0.8) -> None:
    """Wait until Streamlit has finished the current script run (status widget gone) and the page is quiet."""
    end = time.time() + timeout
    time.sleep(0.4)
    page.locator('[data-testid="stMain"] h1').first.wait_for(timeout=60000)
    while time.time() < end:
        running = page.locator('[data-testid="stStatusWidget"]').count()
        skeleton = page.locator('[data-testid="stSkeleton"]').count()
        if not running and not skeleton:
            time.sleep(quiet)
            if not page.locator('[data-testid="stStatusWidget"]').count():
                return
        time.sleep(0.3)
    raise TimeoutError("Streamlit did not settle")


def select(page, label: str, option: str, scope=None) -> None:
    """Pick an option in a Streamlit selectbox (react-aria combobox in Streamlit 1.68)."""
    root = scope or page
    box = root.get_by_role("combobox", name=label, exact=True).first
    box.click()
    page.get_by_role("option").filter(has_text=option).first.click()
    settle(page)


def nav(page, title: str, wait_text: str | None = None) -> None:
    page.locator('[data-testid="stSidebarNav"] a').filter(has_text=title).first.click()
    settle(page)
    if wait_text:
        page.get_by_text(wait_text).first.wait_for(timeout=60000)
        settle(page)


def role(page, label: str) -> None:
    select(page, "Signed in as (simulated)", label, page.locator('[data-testid="stSidebar"]'))


def shot(page, path, full: bool = True) -> None:
    page.screenshot(path=str(path), full_page=full)


def main_text(page) -> str:
    return page.locator('[data-testid="stMain"]').inner_text()
