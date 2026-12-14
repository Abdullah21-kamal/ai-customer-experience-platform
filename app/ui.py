"""Shared presentation helpers: styling, status chips, RTL text, empty and error states, charts.

Chart colours follow the validated reference palette (dataviz skill, references/palette.md): single-series charts use
categorical slot 1 (#257de0) with direct value labels; status colours are reserved for state and always ship with an
icon and a label."""
from __future__ import annotations

import html
import re

import pandas as pd
import streamlit as st

from client import ApiError

SERIES_1 = "#257de0"
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d", "neutral": "#8a8a8a"}

DECISION_LABEL = {"AUTO_REPLY": ("Automated reply", "good", "✓"),
                  "DRAFT_FOR_AGENT": ("Agent review", "warning", "✎"),
                  "ESCALATE": ("Escalated", "serious", "▲")}
STATUS_LABEL = {
    "auto_resolved": ("Resolved automatically", "good", "✓"),
    "feedback_logged": ("Feedback recorded", "good", "✓"),
    "resolved_approved_simulated": ("Resolved after approval", "good", "✓"),
    "resolved": ("Resolved", "good", "✓"),
    "resolved_rejected": ("Closed: request declined", "neutral", "■"),
    "pending_review": ("Waiting for team review", "warning", "◷"),
    "needs_manual_reply": ("Draft rejected: manual reply needed", "warning", "✎"),
    "closed_no_reply": ("Closed without reply", "neutral", "■"),
    "escalated": ("Escalated to a specialist", "serious", "▲"),
    "awaiting_customer": ("Waiting for customer details", "neutral", "…"),
    "needs_clarification": ("Waiting for customer details", "neutral", "…"),
}

CSS = """
<style>
:root { --cxp-ink:#191919; --cxp-ink2:#5f6368; --cxp-line:rgba(11,11,11,0.10); }
html, body, [class*="css"] { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
.block-container { padding-top: 1.6rem; max-width: 1280px; }
h1 { font-size: 1.55rem !important; font-weight: 650 !important; letter-spacing: -0.01em; }
h2 { font-size: 1.15rem !important; font-weight: 620 !important; }
h3 { font-size: 1.05rem !important; font-weight: 620 !important; }
h5 { font-size: .92rem !important; font-weight: 620 !important; margin-top:.6rem; }
.cxp-sub { color: var(--cxp-ink2); margin-top: -0.6rem; margin-bottom: 1rem; font-size: 0.93rem; }
.cxp-chip { display:inline-flex; align-items:center; gap:.35rem; padding:.12rem .55rem; border-radius:999px;
            font-size:.80rem; font-weight:560; border:1px solid var(--cxp-line); background:#fff; color:var(--cxp-ink);
            white-space:nowrap; }
.cxp-dot { width:.55rem; height:.55rem; border-radius:50%; display:inline-block; }
.cxp-msg { border:1px solid var(--cxp-line); border-radius:10px; padding:.75rem .9rem; background:#fff;
           white-space:pre-wrap; line-height:1.55; overflow-wrap:anywhere; }
.cxp-msg.customer { background:#f4f7fb; }
.cxp-meta { color: var(--cxp-ink2); font-size:.80rem; margin-bottom:.25rem; }
.cxp-kv { display:grid; grid-template-columns: max-content 1fr; gap:.25rem .9rem; font-size:.88rem; }
.cxp-kv dt { color: var(--cxp-ink2); } .cxp-kv dd { margin:0; overflow-wrap:anywhere; }
.cxp-banner { border-left:3px solid #8a8a8a; background:#f6f6f6; padding:.45rem .75rem; border-radius:6px;
              font-size:.82rem; color:#444; margin-bottom: .9rem; }
.cxp-empty { border:1px dashed #c9c9c9; border-radius:10px; padding:1.3rem; text-align:center; color:#666; }
[dir="rtl"] { text-align: right; }
textarea, input[type="text"] { unicode-bidi: plaintext; }
.cxp-chart-title { font-weight:600; font-size:.88rem; color:#191919; margin:.2rem 0 .45rem 0; }
.cxp-bars { display:flex; flex-direction:column; gap:7px; margin-bottom:.5rem; }
.cxp-bar-row { display:grid; grid-template-columns: minmax(110px, 34%) 1fr; align-items:center; gap:10px; }
.cxp-bar-label { font-size:.82rem; color:#555; text-align:right; white-space:nowrap; overflow:hidden;
                 text-overflow:ellipsis; }
.cxp-bar-track { display:flex; align-items:center; gap:6px; border-left:1px solid #c2c2c2; min-height:18px; }
.cxp-bar { height:14px; background:#257de0; border-radius:0 4px 4px 0; }
.cxp-bar-val { font-size:.80rem; color:#191919; font-variant-numeric: tabular-nums; }
div[data-testid="stMetricValue"] { font-size: 1.6rem; }
</style>
"""

_AR = re.compile(r"[؀-ۿ]")


def setup_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def header(title: str, subtitle: str) -> None:
    st.title(title)
    st.markdown(f'<div class="cxp-sub">{html.escape(subtitle)}</div>', unsafe_allow_html=True)


def synthetic_banner(extra: str = "") -> None:
    st.markdown('<div class="cxp-banner">Functional prototype. Companies, customers, records and policies are '
                f'<b>synthetic</b>; replies and notifications are simulated, never sent. {html.escape(extra)}</div>',
                unsafe_allow_html=True)


def chip(label: str, level: str = "neutral", icon: str = "") -> str:
    color = STATUS.get(level, STATUS["neutral"])
    return (f'<span class="cxp-chip"><span class="cxp-dot" style="background:{color}"></span>'
            f'{html.escape(icon)} {html.escape(label)}</span>')


def decision_chip(decision: str | None) -> str:
    label, level, icon = DECISION_LABEL.get(decision or "", (decision or "unknown", "neutral", "•"))
    return chip(label, level, icon)


def status_chip(status: str | None) -> str:
    label, level, icon = STATUS_LABEL.get(status or "", ((status or "unknown").replace("_", " "), "neutral", "•"))
    return chip(label, level, icon)


def status_text(status: str | None) -> str:
    return STATUS_LABEL.get(status or "", ((status or "unknown").replace("_", " "),))[0]


def is_rtl(text: str) -> bool:
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(bool(_AR.match(c)) for c in letters) / len(letters) > 0.3


def message(text: str, kind: str = "", meta: str = "") -> None:
    d = "rtl" if is_rtl(text or "") else "ltr"
    m = f'<div class="cxp-meta">{html.escape(meta)}</div>' if meta else ""
    st.markdown(f'{m}<div class="cxp-msg {kind}" dir="{d}">{html.escape(text or "")}</div>', unsafe_allow_html=True)


def kv(pairs: list[tuple[str, str]]) -> None:
    body = "".join(f"<dt>{html.escape(k)}</dt><dd>{v}</dd>" for k, v in pairs)
    st.markdown(f'<dl class="cxp-kv">{body}</dl>', unsafe_allow_html=True)


def empty(text: str) -> None:
    st.markdown(f'<div class="cxp-empty">{html.escape(text)}</div>', unsafe_allow_html=True)


def show_error(e: Exception) -> None:
    if isinstance(e, ApiError):
        if e.status is None:
            st.error(e.detail, icon=":material/cloud_off:")
        elif e.status == 401:
            st.error("The web app could not authenticate to the local API (token mismatch). Restart both with "
                     "scripts/start_app.ps1.", icon=":material/lock:")
        elif e.status == 403:
            st.warning(f"Not permitted for this role: {e.detail}", icon=":material/block:")
        else:
            st.error(f"API error {e.status}: {e.detail}", icon=":material/error:")
    else:
        st.error(f"Unexpected error: {type(e).__name__}: {e}", icon=":material/error:")


def bar(counts: dict, title: str, label_map: dict | None = None):
    """Horizontal single-series bar chart in plain HTML (one hue, 4px rounded data end anchored to the baseline,
    direct value labels, hover title) plus a table view."""
    st.markdown(f'<div class="cxp-chart-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if not counts:
        empty(f"No data yet for {title.lower()}.")
        return
    rows = sorted(((label_map or {}).get(k, str(k).replace("_", " ")), v) for k, v in counts.items())
    rows.sort(key=lambda r: -r[1])
    top = max(v for _, v in rows) or 1
    total = sum(v for _, v in rows)
    body = "".join(
        f'<div class="cxp-bar-row" title="{html.escape(lbl)}: {v} of {total}">'
        f'<div class="cxp-bar-label" dir="auto">{html.escape(lbl)}</div>'
        f'<div class="cxp-bar-track"><div class="cxp-bar" style="width:{max(v / top * 100, 1.5):.1f}%"></div>'
        f'<span class="cxp-bar-val">{v}</span></div></div>' for lbl, v in rows)
    st.markdown(f'<div class="cxp-bars" role="img" aria-label="{html.escape(title)}">{body}</div>',
                unsafe_allow_html=True)
    with st.expander("Table view"):
        st.dataframe(pd.DataFrame(rows, columns=[title, "Count"]), hide_index=True, width="stretch")


def fmt_ms(ms) -> str:
    if ms is None:
        return "–"
    return f"{ms / 1000:.1f} s" if ms >= 1000 else f"{ms:.0f} ms"


def api(role: str | None = None, customer_id: str | None = None):
    """API client for the current (simulated) role. The portal always acts as the selected customer."""
    from client import Api
    return Api(role or st.session_state.get("role", "customer"),
               customer_id if customer_id is not None else st.session_state.get("cid"))


def ago(ts: str | None) -> str:
    return (ts or "")[:16].replace("T", " ")
