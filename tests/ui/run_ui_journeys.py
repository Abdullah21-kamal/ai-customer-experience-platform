"""End-to-end UI journeys in a real browser (installed Microsoft Edge, headless, via Playwright) against the running
app (scripts/start_app.ps1) and the real local models. Saves screenshots and results as evidence.

Run:  uv run python tests/ui/run_ui_journeys.py            -> evidence/level2/ui_journeys_<timestamp>/
Each journey records pass/fail with the observed facts; nothing is mocked.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys
import time
import traceback

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "app"))
from client import Api  # noqa: E402
from uihelp import BASE, main_text, nav, role, select, settle, shot  # noqa: E402

OUT = ROOT / "evidence" / "level2" / f"ui_journeys_{dt.datetime.now():%Y%m%d-%H%M%S}"
OUT.mkdir(parents=True, exist_ok=True)
results: list[dict] = []
INTERNAL_MARKERS = ("R14_", "R4_", "R6F", "R10", "AUTO_REPLY", "DRAFT_FOR_AGENT", "ESCALATE", "kb-a-", "rec:")


def journey(jid: str, title: str):
    def wrap(fn):
        def run(page):
            t0 = time.time()
            facts: list[str] = []
            try:
                fn(page, facts)
                status = "pass"
                err = None
            except Exception as e:  # noqa: BLE001
                status, err = "fail", f"{type(e).__name__}: {e}"
                traceback.print_exc()
                try:
                    shot(page, OUT / f"{jid}_failure.png")
                except Exception:  # noqa: BLE001
                    pass
            results.append({"id": jid, "title": title, "status": status, "seconds": round(time.time() - t0, 1),
                            "facts": facts, "error": err})
            print(f"{jid} {status.upper():4} {title} ({time.time() - t0:.0f}s){' ' + err if err else ''}")
        return run
    return wrap


def check(cond: bool, msg: str, facts: list) -> None:
    facts.append(("OK  " if cond else "FAIL ") + msg)
    if not cond:
        raise AssertionError(msg)


def customer_display(cid: str) -> str:
    return next(c["display"] for c in Api("agent").get("/api/customers") if c["customer_id"] == cid)


def portal_send(page, text: str) -> str:
    select(page, "Start from an example", "Write my own message")
    page.get_by_label("Your message").fill(text)
    page.get_by_role("button", name="Send message").click()
    page.get_by_text("Message received").first.wait_for(timeout=600000)
    settle(page)
    return main_text(page)


def go_customer(page, cid: str) -> None:
    role(page, "Customer")
    select(page, "Customer account (simulated)", customer_display(cid), page.locator('[data-testid="stSidebar"]'))


def open_ticket(page, ref: str) -> None:
    page.get_by_text("All tickets", exact=True).click()
    settle(page)
    box = page.get_by_placeholder("Ticket reference or message text")
    box.fill(ref)
    box.press("Enter")
    settle(page)
    page.get_by_text(ref).last.wait_for()


@journey("J01", "Start page loads; services are shown as healthy")
def j01(page, f):
    page.goto(BASE + "/")
    settle(page)
    side = page.locator('[data-testid="stSidebar"]').inner_text()
    check("API online" in side, "sidebar shows API online", f)
    check("Models ready" in side, "sidebar shows the model server as ready", f)
    check("synthetic" in main_text(page).lower(), "synthetic-data notice visible", f)
    shot(page, OUT / "J01_dashboard_manager.png")


@journey("J02", "Customer asks an English how-to question and gets an automated, grounded answer")
def j02(page, f):
    go_customer(page, "cust_a_002")
    txt = portal_send(page, "How do I reschedule my consultation to a later date?")
    check("My bookings" in txt or "reschedul" in txt.lower(), "reply explains rescheduling", f)
    check(not any(m in txt for m in INTERNAL_MARKERS), "no internal rule, decision or source ids in customer view", f)
    shot(page, OUT / "J02_portal_answer_en.png")


@journey("J03", "Customer writes in Egyptian Arabic; the reply is shown right-to-left")
def j03(page, f):
    go_customer(page, "cust_a_005")
    portal_send(page, "ازاي اغير معاد الجلسة بتاعتي لمعاد تاني؟")
    check(page.locator('.cxp-msg[dir="rtl"]').count() >= 1, "reply rendered with dir=rtl", f)
    shot(page, OUT / "J03_portal_answer_ar_rtl.png")


@journey("J04", "Customer requests a refund: acknowledged, no decision promised, routed to a person")
def j04(page, f):
    go_customer(page, "cust_a_001")
    txt = portal_send(page, "I was charged twice for my last session. Please refund the extra payment.")
    low = txt.lower()
    check(not any(w in low for w in ("has been refunded", "will be refunded", "refund has been approved",
                                     "you will get a full refund")), "no refund promise in the reply", f)
    check("support team" in low or "colleague" in low or "team" in low, "reply says a person will review", f)
    shot(page, OUT / "J04_portal_refund_ack.png")


@journey("J05", "Customer sends a product suggestion: recorded, no promise of implementation")
def j05(page, f):
    go_customer(page, "cust_a_004")
    txt = portal_send(page, "Suggestion: it would be great if webinar hosts could schedule recurring weekly sessions.")
    low = txt.lower()
    check("recorded" in low and "product team" in low, "acknowledgement says it was recorded", f)
    check("you can schedule recurring" not in low and "is available" not in low, "does not imply the feature exists",
          f)
    fb = Api("manager").get("/api/feedback")["items"]
    check(any("recurring" in i["text"].lower() for i in fb), "feedback row stored in the backend", f)
    shot(page, OUT / "J05_portal_suggestion_ack.png")


@journey("J06", "Customer sees only their own conversations")
def j06(page, f):
    go_customer(page, "cust_a_005")
    mine = {t["ticket_ref"] for t in Api("customer", "cust_a_005").get("/api/portal/tickets")}
    others = {t["ticket_ref"] for t in Api("agent").get("/api/tickets")} - mine
    txt = main_text(page)
    check(bool(mine) and all(r in txt for r in list(mine)[:5]), f"own tickets listed ({len(mine)})", f)
    check(not any(r in txt for r in others), f"none of {len(others)} other customers' tickets shown", f)
    shot(page, OUT / "J06_portal_own_conversations.png")


@journey("J07", "Agent role: support pages only; workspace shows routing reason, evidence and classification")
def j07(page, f):
    role(page, "Support agent")
    links = page.locator('[data-testid="stSidebarNav"]').inner_text()
    check("Support workspace" in links and "Dashboard" not in links and "AI evaluation" not in links,
          "agent navigation hides management pages", f)
    nav(page, "Support workspace", "Why it was routed here")
    txt = main_text(page)
    check("Why it was routed here" in txt and "AI classification" in txt and "Grounding evidence" in txt,
          "ticket detail sections present", f)
    shot(page, OUT / "J07_workspace_agent.png")


@journey("J08", "Agent edits and sends a reply; the customer sees it in the portal")
def j08(page, f):
    pend = [a for a in Api("agent").get("/api/approvals") if a["type"] in ("draft_reply", "manual_answer")]
    check(bool(pend), "a ticket waiting for a written reply exists", f)
    a = pend[0]
    ref = a["ticket_ref"]
    t = Api("agent").get(f"/api/tickets/{ref}")["ticket"]
    role(page, "Support agent")
    nav(page, "Support workspace", "Why it was routed here")
    open_ticket(page, ref)
    page.get_by_label("Your name").fill("Demo Agent")
    reply = "Thank you for your patience. A colleague checked this for you: please see our help center article."
    page.get_by_label("Reply to the customer").fill(reply)
    page.get_by_role("button", name="Send reply").click()
    settle(page)
    out = Api("agent").get(f"/api/tickets/{ref}")["outbox"]
    check(any(o["kind"] == "approved_reply" and o["body"] == reply for o in out), f"{ref}: edited reply in outbox", f)
    shot(page, OUT / "J08_workspace_reply_sent.png")
    go_customer(page, t["customer_id"])
    page.locator('[data-testid="stExpander"]').filter(has_text=ref).first.click()
    time.sleep(0.6)
    check(reply in main_text(page), "customer portal shows the agent's reply", f)
    shot(page, OUT / "J08_portal_reply_visible.png")


@journey("J09", "Agent declines a refund request: a decision notice is recorded, nothing is executed")
def j09(page, f):
    pend = [a for a in Api("agent").get("/api/approvals") if a["type"] == "refund_review"]
    check(bool(pend), "a refund review is waiting", f)
    ref = pend[0]["ticket_ref"]
    role(page, "Support agent")
    nav(page, "Support workspace", "Why it was routed here")
    open_ticket(page, ref)
    shot(page, OUT / "J09_workspace_refund_review.png")
    page.get_by_label("Your name").fill("Demo Agent")
    page.get_by_role("button", name="Decline request").click()
    settle(page)
    d = Api("agent").get(f"/api/tickets/{ref}")
    check(d["ticket"]["status"] == "resolved_rejected", "ticket status resolved_rejected", f)
    check(any(o["kind"] == "decision_notice" and "SIMULATED" in o["body"] for o in d["outbox"]),
          "simulated decision notice in outbox", f)


@journey("J10", "Manager dashboard figures match the stored data")
def j10(page, f):
    role(page, "Support manager")
    nav(page, "Dashboard", "Recent tickets")
    m = Api("manager").get("/api/metrics")
    txt = main_text(page)
    check(f"Tickets\n{m['total']}" in txt or str(m["total"]) in txt, f"total tickets {m['total']} shown", f)
    check(str(m["pending_reviews"]) in txt, f"pending reviews {m['pending_reviews']} shown", f)
    check("Routing decision" in txt and "Intent" in txt, "charts rendered", f)
    shot(page, OUT / "J10_dashboard.png")


@journey("J11", "Manager reviews feedback themes with ticket references and can download the report")
def j11(page, f):
    role(page, "Support manager")
    nav(page, "Feedback intelligence", "All recorded feedback")
    txt = main_text(page)
    s = Api("manager").get("/api/feedback")["summary"]
    check(s["total"] > 0 and str(s["total"]) in txt, f"{s['total']} feedback items shown", f)
    check("not a verified root cause" in txt, "hypotheses labelled as such", f)
    check(page.get_by_role("button", name="Download feedback report (Markdown)").count() == 1, "report download", f)
    shot(page, OUT / "J11_feedback_intelligence.png")


@journey("J12", "Evaluation (graded held-out results, development tabs), activity and knowledge-base pages")
def j12(page, f):
    role(page, "Developer")
    nav(page, "AI evaluation", "Resolved automatically")
    txt = main_text(page)
    check("Not every pre-registered acceptance criterion was met" in txt and "6 / 62" in txt
          and "Comparison with the keyword baseline" in txt and "Limitations" in txt
          and "sends no answers" in txt,
          "held-out tab shows graded results, baseline and limitations", f)
    shot(page, OUT / "J12a_evaluation_heldout.png", full=True)
    page.get_by_role("tab", name="Development: Level 2").click()
    time.sleep(0.5)
    txt = main_text(page)
    check("Selected configuration: C3" in txt and "Failure kinds are counted separately" in txt
          and "not an accuracy estimate" in txt, "development tab shown and labelled as development data", f)
    shot(page, OUT / "J12c_evaluation_development.png")
    nav(page, "Workflow and activity", "Active AI configuration")
    txt = main_text(page)
    check("enforce" in txt and "Claim verifier" in txt, "active configuration shown", f)
    shot(page, OUT / "J12b_activity.png")
    nav(page, "Knowledge base", "article(s)")
    page.get_by_label("Search articles").fill("reschedule")
    page.get_by_label("Search articles").press("Enter")
    settle(page)
    check("article(s)" in main_text(page), "knowledge base search works", f)
    shot(page, OUT / "J12c_knowledge_base.png")


def main() -> int:
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        page = b.new_page(viewport={"width": 1440, "height": 1600})
        for j in (j01, j02, j03, j04, j05, j06, j07, j08, j09, j10, j11, j12):
            j(page)
        b.close()
    summary = {"run": OUT.name, "browser": "Microsoft Edge (installed), headless, Playwright",
               "passed": sum(r["status"] == "pass" for r in results), "total": len(results), "journeys": results}
    (OUT / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{summary['passed']}/{summary['total']} journeys passed -> {OUT}")
    return 0 if summary["passed"] == summary["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
