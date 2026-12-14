"""SQLite persistence: tickets (idempotent), approval queue (human decisions), simulated outbox, traces.

Nothing here contacts a real customer or performs a real refund/account change. The outbox only RECORDS
messages that would be sent; every row is flagged simulated=1.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sqlite3

from .policy import template

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_ref TEXT UNIQUE,
  idempotency_key TEXT NOT NULL UNIQUE,
  tenant_id TEXT NOT NULL, customer_id TEXT NOT NULL, channel TEXT NOT NULL,
  message TEXT NOT NULL, language TEXT, intent TEXT, priority TEXT,
  decision TEXT NOT NULL, rule TEXT, status TEXT NOT NULL,
  customer_reply TEXT, internal_draft TEXT, result_json TEXT,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approvals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_ref TEXT NOT NULL REFERENCES tickets(ticket_ref),
  type TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
  draft TEXT, reviewer TEXT, notes TEXT, decided_at TEXT, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS outbox (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_ref TEXT NOT NULL, tenant_id TEXT NOT NULL, customer_id TEXT NOT NULL,
  kind TEXT NOT NULL, body TEXT NOT NULL, simulated INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS traces (ticket_ref TEXT PRIMARY KEY, trace_json TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS feedback (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_ref TEXT NOT NULL REFERENCES tickets(ticket_ref),
  tenant_id TEXT NOT NULL, customer_id TEXT NOT NULL, segment TEXT, language TEXT,
  category TEXT NOT NULL, text TEXT NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ticket_ref TEXT NOT NULL REFERENCES tickets(ticket_ref),
  event TEXT NOT NULL, channel TEXT NOT NULL, recipient TEXT NOT NULL, body TEXT NOT NULL,
  requested_by TEXT NOT NULL, simulated INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL,
  UNIQUE(ticket_ref, event)
);
"""
# Columns added after Level 1; applied to existing databases with ALTER TABLE (additive, non-destructive).
_MIGRATIONS = {"tickets": {"segment": "TEXT", "e2e_ms": "REAL", "sensitive": "INTEGER"}}


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# Approval types where a person writes or approves a reply (no business decision is involved).
REPLY_APPROVALS = {"draft_reply", "manual_answer", "manual_triage", "security_review", "sensitive_review"}


class Store:
    def __init__(self, path: pathlib.Path | str) -> None:
        if str(path) != ":memory:":
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(str(path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        if str(path) != ":memory:":
            self.db.execute("PRAGMA journal_mode=WAL")   # API and UI processes may share the file
        self.db.execute("PRAGMA busy_timeout=5000")
        self.db.executescript(SCHEMA)
        for table, cols in _MIGRATIONS.items():
            have = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
            for col, typ in cols.items():
                if col not in have:
                    self.db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {typ}")
        self.db.commit()

    # ------------------------------------------------------------------ tickets
    def get_by_key(self, key: str) -> dict | None:
        r = self.db.execute("SELECT * FROM tickets WHERE idempotency_key=?", (key,)).fetchone()
        return dict(r) if r else None

    def create_ticket(self, key: str, **f) -> tuple[str, bool]:
        """Insert-or-get. Returns (ticket_ref, created). The UNIQUE constraint makes duplicates impossible."""
        ts = now()
        with self.db:
            cur = self.db.execute(
                "INSERT OR IGNORE INTO tickets (idempotency_key, tenant_id, customer_id, channel, message, language, "
                "intent, priority, decision, rule, status, customer_reply, internal_draft, result_json, created_at, "
                "updated_at, segment, e2e_ms, sensitive) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (key, f["tenant_id"], f["customer_id"], f["channel"], f["message"], f.get("language"), f.get("intent"),
                 f.get("priority"), f["decision"], f.get("rule"), f["status"], f.get("customer_reply"),
                 f.get("internal_draft"), f.get("result_json"), ts, ts, f.get("segment"), f.get("e2e_ms"),
                 int(bool(f.get("sensitive")))))
            if cur.rowcount == 1:
                ref = f"TK-{cur.lastrowid:06d}"
                self.db.execute("UPDATE tickets SET ticket_ref=? WHERE id=?", (ref, cur.lastrowid))
                return ref, True
        return self.get_by_key(key)["ticket_ref"], False

    def ticket(self, ref: str) -> dict | None:
        r = self.db.execute("SELECT * FROM tickets WHERE ticket_ref=?", (ref,)).fetchone()
        return dict(r) if r else None

    def tickets(self, limit: int = 200) -> list[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM tickets ORDER BY id DESC LIMIT ?", (limit,))]

    def count_tickets(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]

    # ------------------------------------------------------------------ approvals (human-in-the-loop)
    def add_approval(self, ticket_ref: str, type_: str, draft: str | None) -> int:
        with self.db:
            return self.db.execute("INSERT INTO approvals (ticket_ref, type, draft, created_at) VALUES (?,?,?,?)",
                                   (ticket_ref, type_, draft, now())).lastrowid

    def approvals(self, status: str | None = "pending") -> list[dict]:
        q = "SELECT a.*, t.tenant_id, t.customer_id, t.message, t.language, t.intent FROM approvals a " \
            "JOIN tickets t ON t.ticket_ref=a.ticket_ref"
        args: tuple = ()
        if status:
            q += " WHERE a.status=?"
            args = (status,)
        return [dict(r) for r in self.db.execute(q + " ORDER BY a.id", args)]

    def decide_approval(self, approval_id: int, approve: bool, reviewer: str, edited_text: str | None = None,
                        notes: str = "") -> dict:
        """The ONLY path by which a draft or a decision notice reaches the (simulated) customer outbox.
        A pending item can be decided once; anything else raises."""
        if not reviewer.strip():
            raise ValueError("reviewer name required")
        a = self.db.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone()
        if a is None or a["status"] != "pending":
            raise ValueError("approval not found or already decided")
        t = self.ticket(a["ticket_ref"])
        lang = t["language"] or "en"
        with self.db:
            self.db.execute("UPDATE approvals SET status=?, reviewer=?, notes=?, decided_at=? WHERE id=?",
                            ("approved" if approve else "rejected", reviewer, notes, now(), approval_id))
            if a["type"] in REPLY_APPROVALS:
                # The reviewer answers the customer: the reply is the reviewer's text (or the AI draft they approved).
                # Approving never implies that any business action was taken.
                if approve:
                    body = (edited_text or a["draft"] or "").strip()
                    if not body:
                        raise ValueError("write a reply before approving: there is no draft for this ticket")
                    self._outbox(t, "approved_reply", body)
                    status = "resolved"
                else:
                    status = "needs_manual_reply" if a["type"] == "draft_reply" else "closed_no_reply"
            else:  # refund / account change / data request / sensitive: record decision, never execute it
                if approve:
                    self._outbox(t, "decision_notice", template("approved_notice", lang))
                    status = "resolved_approved_simulated"
                else:
                    self._outbox(t, "decision_notice", template("rejected_notice", lang))
                    status = "resolved_rejected"
            self.db.execute("UPDATE tickets SET status=?, updated_at=? WHERE ticket_ref=?", (status, now(), t["ticket_ref"]))
        return {"approval_id": approval_id, "ticket_ref": t["ticket_ref"], "status": status}

    # ------------------------------------------------------------------ outbox / traces
    def _outbox(self, t: dict, kind: str, body: str) -> None:
        self.db.execute("INSERT INTO outbox (ticket_ref, tenant_id, customer_id, kind, body, created_at) VALUES (?,?,?,?,?,?)",
                        (t["ticket_ref"], t["tenant_id"], t["customer_id"], kind, body, now()))

    def add_outbox(self, ticket_ref: str, kind: str, body: str) -> None:
        with self.db:
            self._outbox(self.ticket(ticket_ref), kind, body)

    def outbox(self, ticket_ref: str | None = None) -> list[dict]:
        if ticket_ref:
            rows = self.db.execute("SELECT * FROM outbox WHERE ticket_ref=? ORDER BY id", (ticket_ref,))
        else:
            rows = self.db.execute("SELECT * FROM outbox ORDER BY id DESC LIMIT 200")
        return [dict(r) for r in rows]

    def save_trace(self, ticket_ref: str, trace: dict) -> None:
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO traces VALUES (?,?)", (ticket_ref, json.dumps(trace, ensure_ascii=False)))

    def trace(self, ticket_ref: str) -> dict | None:
        r = self.db.execute("SELECT trace_json FROM traces WHERE ticket_ref=?", (ticket_ref,)).fetchone()
        return json.loads(r[0]) if r else None

    # ------------------------------------------------------------------ feedback (Level 2)
    def add_feedback(self, ticket_ref: str, items: list[dict], **f) -> int:
        with self.db:
            for it in items:
                self.db.execute(
                    "INSERT INTO feedback (ticket_ref, tenant_id, customer_id, segment, language, category, text, "
                    "source, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                    (ticket_ref, f["tenant_id"], f["customer_id"], f.get("segment"), f.get("language"),
                     it["category"], it["text"], it["source"], now()))
        return len(items)

    def feedback(self, tenant_id: str | None = None) -> list[dict]:
        q, args = "SELECT * FROM feedback", ()
        if tenant_id:
            q, args = q + " WHERE tenant_id=?", (tenant_id,)
        return [dict(r) for r in self.db.execute(q + " ORDER BY id DESC", args)]

    # ------------------------------------------------------------------ notifications (Level 2, n8n)
    def add_notification(self, ticket_ref: str, event: str, channel: str, recipient: str, body: str,
                         requested_by: str) -> tuple[dict, bool]:
        """Idempotent per (ticket_ref, event): a repeated workflow execution returns the existing row."""
        with self.db:
            cur = self.db.execute(
                "INSERT OR IGNORE INTO notifications (ticket_ref, event, channel, recipient, body, requested_by, "
                "created_at) VALUES (?,?,?,?,?,?,?)", (ticket_ref, event, channel, recipient, body, requested_by, now()))
        row = self.db.execute("SELECT * FROM notifications WHERE ticket_ref=? AND event=?", (ticket_ref, event)).fetchone()
        return dict(row), cur.rowcount == 1

    def notifications(self, ticket_ref: str | None = None) -> list[dict]:
        if ticket_ref:
            rows = self.db.execute("SELECT * FROM notifications WHERE ticket_ref=? ORDER BY id", (ticket_ref,))
        else:
            rows = self.db.execute("SELECT * FROM notifications ORDER BY id DESC LIMIT 200")
        return [dict(r) for r in rows]
