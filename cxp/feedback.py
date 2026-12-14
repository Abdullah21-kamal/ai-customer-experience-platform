"""Lightweight feedback intelligence (Level 2): counts and a deterministic report over RECORDED feedback.

Feedback items are recorded by the pipeline (analysis `feedback` list, or the suggestion keyword heuristic).
This module only aggregates what is stored. It distinguishes:
  observed feedback (verbatim records) -> recurring themes (counts by category and shared keywords)
  -> possible root causes / proposed improvements (explicitly labelled as hypotheses for a product team)
and never claims that anything was implemented or that satisfaction changed.
Embedding-based clustering is deferred (Level 3).
"""
from __future__ import annotations

import collections
import datetime as dt
import re

from .analysis import FEEDBACK_CATEGORIES

CATEGORY_LABELS = {
    "feature_request": "Feature requests", "usability": "Usability", "reliability_quality": "Reliability and quality",
    "pricing_billing": "Pricing and billing", "support_experience": "Support experience",
    "content_learning": "Content and learning", "praise": "Praise", "other": "Other",
}
# Hypothesis prompts per category: what a product team might investigate. Never presented as verified causes.
NEXT_STEP = {
    "feature_request": "Validate demand with the affected segment before prioritising; check whether a workaround exists in the help center.",
    "usability": "Review the affected flow with a short usability test; check whether help-center wording is unclear.",
    "reliability_quality": "Correlate with session logs/incidents before concluding on a cause.",
    "pricing_billing": "Review with billing/finance; check plan-page clarity.",
    "support_experience": "Review the related tickets and response times.",
    "content_learning": "Review the course/content tooling feedback with the community team.",
    "praise": "Share with the team; no action needed.",
    "other": "Triage manually.",
}
_STOP = set("""a an the to of for and or in on at with be is are was were it this that we our you your i my me us
please would could can should will let add make more have has had just also very really so as by from when if not
it's i'd we'd great nice love like want wish idea suggestion feature""".split())


def keywords(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z\-]{2,}", text.lower()) if w not in _STOP]


def summarize(items: list[dict]) -> dict:
    """items: rows from Store.feedback() (already tenant-filtered by the caller where needed)."""
    by_cat = collections.Counter(i["category"] for i in items)
    themes = []
    for cat, n in by_cat.most_common():
        rows = [i for i in items if i["category"] == cat]
        kw = collections.Counter(k for r in rows for k in set(keywords(r["text"])))
        themes.append({
            "category": cat, "label": CATEGORY_LABELS.get(cat, cat), "count": n,
            "segments": dict(collections.Counter(r.get("segment") or "?" for r in rows)),
            "languages": dict(collections.Counter(r.get("language") or "?" for r in rows)),
            "recurring_keywords": [k for k, c in kw.most_common(5) if c >= 2],
            "examples": [{"ticket_ref": r["ticket_ref"], "text": r["text"], "created_at": r["created_at"]}
                         for r in rows[:3]],
            "suggested_next_step": NEXT_STEP.get(cat, ""),
        })
    return {"total": len(items), "categories": {c: by_cat.get(c, 0) for c in FEEDBACK_CATEGORIES}, "themes": themes}


def report_markdown(summary: dict, scope: str) -> str:
    lines = [f"# Customer feedback report ({scope})",
             f"Generated {dt.datetime.now():%Y-%m-%d %H:%M} from {summary['total']} recorded feedback item(s). "
             "SYNTHETIC demonstration data.",
             "",
             "How to read this report: *Observed feedback* lists the customers' own points, with ticket references. "
             "*Recurring themes* are counts. *Possible next steps* are hypotheses for a product team to investigate. "
             "They are not verified root causes, and nothing here has been implemented.", ""]
    if not summary["themes"]:
        lines.append("No feedback recorded yet.")
    for t in summary["themes"]:
        lines += [f"## {t['label']}: {t['count']} item(s)",
                  f"Segments: {t['segments']} · Languages: {t['languages']}"
                  + (f" · Recurring keywords: {', '.join(t['recurring_keywords'])}" if t["recurring_keywords"] else ""),
                  "", "**Observed feedback (examples):**"]
        lines += [f"- {e['text']} (ticket {e['ticket_ref']}, {e['created_at'][:10]})" for e in t["examples"]]
        lines += ["", f"**Possible next step (hypothesis):** {t['suggested_next_step']}", ""]
    return "\n".join(lines)
