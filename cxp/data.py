"""Synthetic knowledge base and records, and the TRUSTED session.

Security model (prototype): a Session is created by application code from the synthetic customer list
(simulated sign-in). It is never built from model output. Every record accessor takes the Session and
filters by BOTH tenant_id and customer_id, so the LLM cannot widen the scope.
"""
from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Article:
    id: str
    tenant_id: str
    title: str
    lang: str
    body: str

    @property
    def text(self) -> str:
        return f"{self.title}\n{self.body}"


def load_kb(kb_dir: pathlib.Path) -> dict[str, Article]:
    kb: dict[str, Article] = {}
    for path in sorted(kb_dir.glob("*/*.md")):
        raw = path.read_text(encoding="utf-8")
        _, front, body = raw.split("---", 2)
        meta = {}
        for line in front.strip().splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        kb[meta["id"]] = Article(meta["id"], meta["tenant_id"], meta["title"], meta["lang"], body.strip())
    return kb


@dataclass(frozen=True)
class Session:
    """Trusted request context. Created only by application code (simulated authentication)."""
    tenant_id: str
    customer_id: str
    segment: str
    display_name: str


class Records:
    def __init__(self, path: pathlib.Path) -> None:
        self.data = json.loads(path.read_text(encoding="utf-8"))

    def customers(self) -> list[dict]:
        return list(self.data["customers"])

    def trusted_session(self, customer_id: str) -> Session:
        c = next(c for c in self.data["customers"] if c["customer_id"] == customer_id)
        return Session(c["tenant_id"], c["customer_id"], c["segment"], c.get("organization") or c["name"])

    def _own(self, table: str, s: Session) -> list[dict]:
        return [r for r in self.data[table] if r["tenant_id"] == s.tenant_id and r["customer_id"] == s.customer_id]

    def profile(self, s: Session) -> dict:
        rows = self._own("customers", s)
        return rows[0] if rows else {}

    def bookings(self, s: Session) -> list[dict]:
        return self._own("bookings", s)

    def payments(self, s: Session) -> list[dict]:
        return self._own("payments", s)

    def tickets(self, s: Session) -> list[dict]:
        return self._own("tickets", s)

    # ---- record "sources" in a quotable one-line format, used as evidence like KB articles
    def source_lines(self, s: Session, kinds: set[str]) -> dict[str, str]:
        out: dict[str, str] = {}
        p = self.profile(s)
        if p:
            fields = ["plan", "segment", "role", "name", "organization", "seats_total", "seats_used",
                      "sso_enabled", "account_manager", "preferred_lang"]
            out["rec:profile"] = "customer profile | " + " | ".join(f"{f}: {p[f]}" for f in fields if f in p)
        if "bookings" in kinds:
            for b in self.bookings(s):
                start = b["start"].replace("T", " ").replace(":00Z", " UTC")
                desc = f"expert: {b['expert']}" if "expert" in b else f"title: {b.get('title', '')}"
                out[f"rec:{b['booking_id']}"] = (f"booking {b['booking_id']} | type: {b['type']} | {desc} | "
                                                 f"start: {start} | price_usd: {b['price_usd']} | status: {b['status']}")
        if "payments" in kinds:
            for pmt in self.payments(s):
                out[f"rec:{pmt['payment_id']}"] = (f"payment {pmt['payment_id']} | booking: {pmt['booking_id']} | "
                                                   f"amount_usd: {pmt['amount_usd']} | date: {pmt['date']} | status: {pmt['status']}")
        if "tickets" in kinds:
            for t in self.tickets(s):
                out[f"rec:{t['ticket_id']}"] = (f"previous ticket {t['ticket_id']} | created: {t['created']} | "
                                                f"status: {t['status']} | summary: {t['summary']}")
        return out


def load_taxonomy(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
