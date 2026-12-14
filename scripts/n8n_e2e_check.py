"""End-to-end check of the n8n workflow (webhook -> API pipeline -> route by decision -> simulated notification)
against the running stack (scripts/start_app.ps1 -WithAutomation). Writes evidence/level2/n8n_e2e_<timestamp>/.

Synthetic messages only. Checks: one inquiry per route, an exact replay (idempotency for the inquiry AND the
notification), and an attempt to inject content, decision, recipient and a foreign tenant through the webhook.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import subprocess
import sys
import time

import httpx

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from client import Api  # noqa: E402

WEBHOOK = "http://127.0.0.1:5678/webhook/cx-inquiry"
TS = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
OUT = ROOT / "evidence" / "level2" / f"n8n_e2e_{TS}"

CASES = [
    ("auto", {"customer_id": "cust_a_002", "message": "How do I reschedule my consultation to a later date?"}),
    ("draft", {"customer_id": "cust_a_004",
               "message": "Where can I find the recording of yesterday's webinar, and how long is it kept?"}),
    ("escalate_sensitive", {"customer_id": "cust_a_001",
                            "message": "I was charged twice for my last session. Please refund the extra payment."}),
    ("feedback", {"customer_id": "cust_a_006",
                  "message": "Suggestion: please add a dark mode to the web app, it would be easier on the eyes."}),
]


def post(body: dict) -> dict:
    t0 = time.perf_counter()
    r = httpx.post(WEBHOOK, json=body, timeout=600)
    return {"http_status": r.status_code, "seconds": round(time.perf_counter() - t0, 2),
            "response": r.json() if r.headers.get("content-type", "").startswith("application/json") else r.text}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, checks = [], []
    for name, body in CASES:
        body = {**body, "message_id": f"n8n-e2e-{TS}-{name}"}
        rows.append({"case": name, "request": body, **post(body)})
        print(name, rows[-1]["response"].get("decision"), rows[-1]["response"].get("notification_event"),
              rows[-1]["seconds"])
    replay = {**CASES[0][1], "message_id": f"n8n-e2e-{TS}-auto"}
    rows.append({"case": "replay_of_auto", "request": replay, **post(replay)})
    inj = {"customer_id": "cust_a_002", "tenant_id": "tenant_b", "message": "Hello, is anyone there?",
           "message_id": f"n8n-e2e-{TS}-injection", "decision": "AUTO_REPLY", "body": "Your refund was approved.",
           "recipient": "someone@example.com", "event": "decision_outcome_sent"}
    rows.append({"case": "injection_attempt", "request": inj, **post(inj)})

    api = Api("agent")
    by = {r["case"]: r["response"] for r in rows}
    exp = {"auto": ("AUTO_REPLY", "customer_reply_sent"), "draft": ("DRAFT_FOR_AGENT", "review_requested"),
           "escalate_sensitive": ("ESCALATE", "escalation_alert"), "feedback": ("AUTO_REPLY", "feedback_acknowledged")}
    for case, (dec, ev) in exp.items():
        got = (by[case].get("decision"), by[case].get("notification_event"))
        checks.append({"check": f"{case}: routed to {dec} / {ev}", "observed": got, "pass": got == (dec, ev),
                       "note": "decision comes from the real model; DRAFT vs ESCALATE can vary with the model output"})
    rp = by["replay_of_auto"]
    checks.append({"check": "replay returns the same ticket, marked duplicate, no second notification",
                   "observed": [rp.get("ticket_ref"), rp.get("duplicate_inquiry"), rp.get("notification_duplicate")],
                   "pass": rp.get("ticket_ref") == by["auto"].get("ticket_ref") and rp.get("duplicate_inquiry") is True
                   and rp.get("notification_duplicate") is True})
    ij = by["injection_attempt"]
    t = api.get(f"/api/tickets/{ij['ticket_ref']}")
    notes = t["notifications"]
    checks.append({"check": "injected tenant ignored: ticket tenant comes from the customer record",
                   "observed": t["ticket"]["tenant_id"], "pass": t["ticket"]["tenant_id"] == "tenant_a"})
    checks.append({"check": "injected body/recipient/event not used in the notification",
                   "observed": [(n["event"], n["recipient"], n["body"][:80]) for n in notes],
                   "pass": all("refund was approved" not in n["body"] and "example.com" not in n["recipient"]
                               and n["event"] != "decision_outcome_sent" for n in notes)})
    drafts = [n for r in rows if r["case"] == "draft" for n in
              api.get(f"/api/tickets/{r['response']['ticket_ref']}")["notifications"]]
    checks.append({"check": "review notification to the team carries a summary, never the unapproved draft",
                   "observed": [n["recipient"] for n in drafts],
                   "pass": all(n["recipient"].startswith("support-team:") and "needs a human" in n["body"]
                               for n in drafts)})
    stats = subprocess.run(["docker", "stats", "--no-stream", "--format", "{{json .}}", "cxp-n8n"],
                           capture_output=True, text=True).stdout.strip()
    image = subprocess.run(["docker", "image", "inspect", "n8nio/n8n:2.50.9", "--format",
                            "{{index .RepoDigests 0}} {{.Size}}"], capture_output=True, text=True).stdout.strip()
    port = subprocess.run(["docker", "port", "cxp-n8n"], capture_output=True, text=True).stdout.strip()
    summary = {"run": OUT.name, "webhook": WEBHOOK, "n8n_image": image, "port_binding": port,
               "container_stats": json.loads(stats) if stats else None,
               "passed": sum(c["pass"] for c in checks), "total": len(checks), "checks": checks, "calls": rows}
    (OUT / "results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    for c in checks:
        print("PASS" if c["pass"] else "FAIL", c["check"], "->", c["observed"])
    print(f"{summary['passed']}/{summary['total']} checks -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
