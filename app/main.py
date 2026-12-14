"""AI-Powered Customer Experience Platform: web app entry point (Streamlit multi-page app, API client).

Run with scripts/start_app.ps1, or:  uv run streamlit run app/main.py   (the API must be running on 127.0.0.1:8000).

The role selector SIMULATES sign-in for demonstration. It decides which pages are shown and which role header the
UI sends; the backend enforces the role on every request. It is not authentication."""
from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

import ui  # noqa: E402
from client import Api, ApiError, health  # noqa: E402

st.set_page_config(page_title="CX Platform (prototype)", page_icon=":material/support_agent:", layout="wide",
                   initial_sidebar_state="expanded")
ui.setup_css()

ROLES = {"Customer": "customer", "Support agent": "agent", "Support manager": "manager", "Developer": "developer"}
V = pathlib.Path(__file__).resolve().parent / "views"
PAGES = {
    "portal": st.Page(V / "portal.py", title="Customer portal", icon=":material/chat:", url_path="portal"),
    "dashboard": st.Page(V / "dashboard.py", title="Dashboard", icon=":material/monitoring:", url_path="dashboard"),
    "workspace": st.Page(V / "workspace.py", title="Support workspace", icon=":material/inbox:", url_path="workspace"),
    "feedback": st.Page(V / "feedback.py", title="Feedback intelligence", icon=":material/lightbulb:",
                        url_path="feedback"),
    "kb": st.Page(V / "kb.py", title="Knowledge base", icon=":material/menu_book:", url_path="knowledge"),
    "evaluation": st.Page(V / "evaluation.py", title="AI evaluation", icon=":material/fact_check:",
                          url_path="evaluation"),
    "activity": st.Page(V / "activity.py", title="Workflow and activity", icon=":material/account_tree:",
                        url_path="activity"),
}
NAV = {
    "customer": {"Customer": ["portal"]},
    "agent": {"Support": ["workspace", "kb"], "Try it": ["portal"]},
    "manager": {"Management": ["dashboard", "feedback"], "Support": ["workspace", "kb"],
                "Operations": ["evaluation", "activity"], "Try it": ["portal"]},
    "developer": {"Management": ["dashboard", "feedback"], "Support": ["workspace", "kb"],
                  "Operations": ["evaluation", "activity"], "Try it": ["portal"]},
}

with st.sidebar:
    st.markdown("### CX Platform")
    st.caption("AI-assisted customer support · functional prototype")
    role_label = st.selectbox("Signed in as (simulated)", list(ROLES), index=2, key="role_label",
                              help="Simulated role for the demo. The backend enforces what each role may do.")
    role = ROLES[role_label]
    st.session_state["role"] = role

    if "customers" not in st.session_state:
        try:
            st.session_state["customers"] = Api(role).get("/api/customers")
        except ApiError:
            st.session_state["customers"] = []
    customers = st.session_state["customers"]
    if customers:
        opts = {c["customer_id"]: f'{c["display"]} ({c["segment"].upper()})' for c in customers}
        cid = st.selectbox("Customer account (simulated)", list(opts), format_func=opts.get, key="customer_id",
                           help="Used by the customer portal. Synthetic customers of two fictional companies "
                                 "(Meetora and Sahel Advisory).")
    else:
        cid = None
    st.session_state["cid"] = cid

    h = health()
    st.divider()
    if h is None:
        st.markdown(ui.chip("API offline", "critical", "✕"), unsafe_allow_html=True)
    else:
        st.markdown(ui.chip("API online", "good", "✓") + " " +
                    (ui.chip("Models ready", "good", "✓") if h.get("ollama") == "ok"
                     else ui.chip("Model server offline", "critical", "✕")), unsafe_allow_html=True)
    st.caption("Synthetic data · simulated sessions · nothing is sent externally.")

pages = {section: [PAGES[k] for k in keys] for section, keys in NAV[role].items()}
nav = st.navigation(pages, position="sidebar")

if h is None:
    ui.header("Backend unavailable", "The web app could not reach the local API.")
    st.error("The API at http://127.0.0.1:8000 is not running. Start everything with "
             "`.\\scripts\\start_app.ps1` from the project folder.", icon=":material/cloud_off:")
    st.stop()
if not customers:
    st.session_state.pop("customers", None)

nav.run()
