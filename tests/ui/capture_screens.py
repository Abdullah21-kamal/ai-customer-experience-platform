"""Presentation screenshots of the ACTUAL running app (installed Edge via Playwright, headless). Read-only:
it only navigates and switches tabs and roles; it sends no messages and changes no tickets.

Run (app must be running: scripts/start_app.ps1):
    uv run python tests/ui/capture_screens.py      -> evidence/presentation/screens_<timestamp>/
Each page is captured twice: the 1920x1080 view a viewer sees first, and a tall view for review.
"""
from __future__ import annotations

import datetime as dt
import pathlib
import sys
import time

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from uihelp import BASE, nav, role, select, settle  # noqa: E402

OUT = ROOT / "evidence" / "presentation" / f"screens_{dt.datetime.now():%Y%m%d-%H%M%S}"

# (file stem, role, page title in the sidebar, text to wait for, optional tab, optional customer account)
SHOTS = [
    ("01_dashboard", "Support manager", "Dashboard", "Recent tickets", None, None),
    ("02_feedback_intelligence", "Support manager", "Feedback intelligence", "Themes", None, None),
    ("03_portal_customer", "Customer", "Customer portal", "Your conversations", None, "Karim Fawzy"),
    ("04_support_workspace", "Support agent", "Support workspace", "Waiting for a decision", None, None),
    ("05_knowledge_base", "Support agent", "Knowledge base", "article(s)", None, None),
    ("06_evaluation_heldout", "Developer", "AI evaluation", "Resolved automatically", None, None),
    ("07_evaluation_development", "Developer", "AI evaluation", "Resolved automatically", "Development: Level 2",
     None),
    ("08_workflow_activity", "Developer", "Workflow and activity", "Active AI configuration", None, None),
]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(BASE + "/")
        settle(page)
        for stem, r, title, wait, tab, account in SHOTS:
            page.set_viewport_size({"width": 1920, "height": 1080})
            role(page, r)
            if account:
                select(page, "Customer account (simulated)", account, page.locator('[data-testid="stSidebar"]'))
            if r == "Customer":  # the customer role sees only the portal (no sidebar navigation)
                page.get_by_text(wait).first.wait_for(timeout=60000)
                settle(page)
            else:
                nav(page, title, wait)
            if tab:
                page.get_by_role("tab", name=tab).click()
                time.sleep(0.8)
            page.screenshot(path=str(OUT / f"{stem}_1080p.png"))
            page.set_viewport_size({"width": 1920, "height": 4200})
            time.sleep(1.0)
            page.screenshot(path=str(OUT / f"{stem}_full.png"))
            print("captured", stem)
        b.close()
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
