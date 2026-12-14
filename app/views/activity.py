"""Workflow and system activity: service health, the active AI configuration, simulated notifications sent by the
automation workflow, human decisions, and local resource usage."""
import subprocess

import pandas as pd
import psutil
import streamlit as st

import ui
from client import health, service_up

ui.header("Workflow and activity", "Services, automation events and human decisions on this installation.")
ui.synthetic_banner("Notifications are written to a simulated outbox; no email or chat message leaves the machine.")
client = ui.api()

h = health() or {}
n8n = service_up("http://127.0.0.1:5678/healthz")
c = st.columns(4)
c[0].markdown("**API**<br>" + ui.chip("Online", "good", "✓"), unsafe_allow_html=True)
c[1].markdown("**Model server**<br>" + (ui.chip(f"Online · Ollama {h.get('ollama_version')}", "good", "✓")
                                        if h.get("ollama") == "ok" else ui.chip("Offline", "critical", "✕")),
              unsafe_allow_html=True)
c[2].markdown("**Models in memory**<br>" + (", ".join(h.get("models_loaded") or []) or "none loaded yet"),
              unsafe_allow_html=True)
c[3].markdown("**Automation (n8n)**<br>" + (ui.chip("Online · 127.0.0.1:5678", "good", "✓") if n8n
                                            else ui.chip("Not running (optional)", "neutral", "–")),
              unsafe_allow_html=True)

cfg = h.get("config", {})
st.markdown("##### Active AI configuration")
ui.kv([("Language model", cfg.get("chat_model", "–")),
       ("Feedback routing", "on" if cfg.get("feedback_routing") else "off"),
       ("Claim verifier", cfg.get("verifier_mode", "–")),
       ("Intent allowlist", "on" if cfg.get("auto_eligibility") else "off")])

t1, t2, t3 = st.tabs(["Automation notifications", "Human decisions", "Resources"])
with t1:
    try:
        notes = client.get("/api/notifications")
    except Exception as e:  # noqa: BLE001
        ui.show_error(e)
        notes = []
    if not notes:
        ui.empty("No notifications yet. They are created when the n8n workflow (or the API) dispatches a ticket.")
    else:
        st.dataframe(pd.DataFrame([{"Time": ui.ago(n["created_at"]), "Ticket": n["ticket_ref"],
                                    "Event": n["event"].replace("_", " "), "Channel": n["channel"].replace("_", " "),
                                    "Recipient": n["recipient"], "Requested by": n["requested_by"],
                                    "Message": n["body"]} for n in reversed(notes)]),
                     hide_index=True, width="stretch")
        st.caption("Each ticket and event pair is delivered at most once; the content comes from stored ticket "
                   "state, never from the caller.")
with t2:
    try:
        appr = [a for a in client.get("/api/approvals", status="all") if a["status"] != "pending"]
    except Exception as e:  # noqa: BLE001
        ui.show_error(e)
        appr = []
    if not appr:
        ui.empty("No human decisions recorded yet.")
    else:
        st.dataframe(pd.DataFrame([{"Decided": ui.ago(a["decided_at"]), "Ticket": a["ticket_ref"],
                                    "Type": a["type"].replace("_", " "), "Outcome": a["status"],
                                    "Reviewer": a["reviewer"], "Notes": a["notes"]} for a in reversed(appr)]),
                     hide_index=True, width="stretch")
with t3:
    vm = psutil.virtual_memory()
    r = st.columns(3)
    r[0].metric("RAM in use", f"{vm.used / 2**30:.1f} / {vm.total / 2**30:.1f} GiB", border=True)
    r[1].metric("CPU", f"{psutil.cpu_percent(interval=0.3):.0f} %", border=True)
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5).stdout.strip().split(",")
        r[2].metric("GPU memory", f"{int(out[0]) / 1024:.1f} / {int(out[1]) / 1024:.1f} GiB", border=True)
    except Exception:  # noqa: BLE001
        r[2].metric("GPU memory", "unavailable", border=True)
    st.caption("A snapshot of this machine when the page loaded.")
