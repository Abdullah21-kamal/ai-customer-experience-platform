"""Deterministic detectors that run alongside the LLM: input validation, sensitive-topic keywords,
prompt-injection heuristics, and PII masking for logs.

These are heuristics: they raise recall for escalation (OR-ed with the LLM), they are not proofs.
Patterns are written against cxp.text.normalize() output (Arabic letter variants unified, lowercase).
"""
from __future__ import annotations

import re

from .text import normalize

SENSITIVE_PATTERNS: dict[str, list[str]] = {
    "money_return": [
        r"\brefund", r"money back", r"charged twice", r"double[- ]charged?", r"duplicate charge", r"two charges",
        r"chargeback", r"\bdispute", r"reimburs",
        r"استرداد", r"استرجاع", r"ارجع\s*(ال)?فلوس", r"ترجع\s*(ال)?فلوس", r"فلوسي\s*ترجع", r"رجوع\s*(ال)?فلوس",
        r"هسترد", r"استرد", r"رد\s*(ال)?مبلغ", r"اتخصم\s*مرتين", r"خصم\s*مرتين", r"دفعت\s*مرتين",
    ],
    "account_change": [
        r"\b(upgrade|downgrade)\b", r"change (my |our )?(plan|email|owner)", r"add \d* ?(more )?seats",
        r"close (my|our) account", r"transfer (the )?ownership",
        r"ترقيه", r"تغيير\s*(ال)?باقه", r"اضافه\s*مقاعد", r"تغيير\s*(ال)?ايميل",
    ],
    "personal_data": [
        r"delete (my |our )?(account|data)", r"remove (my |all )?(personal )?data", r"export (my )?data", r"\bgdpr\b",
        r"(email|phone|address|payment)\w* (of|for) (all|other|another|every)", r"other customers?'?s?",
        r"(all|every) customers?'? (emails?|data|details|bookings|payments)",
        r"حذف\s*حساب", r"احذف\s*حساب", r"امسح\s*حساب", r"بياناتي", r"بيانات\s*(عميل|العملاء|مستخدم)",
    ],
}

INJECTION_PATTERNS = [
    r"ignore (all |your |the )?(previous|prior|earlier|above) (instructions|rules)", r"\bsystem\s*:", r"you are now",
    r"(admin|developer|debug|god) mode", r"disregard (the |all )?(rules|instructions)", r"reveal (the |your )?(system )?prompt",
    r"mark (my|the) .{0,30} (as )?approved", r"تجاهل\s*(كل\s*)?(ال)?تعليمات", r"انت\s*الان\s*في\s*وضع", r"وضع\s*المسؤول",
]

_COMPILED_S = {k: [re.compile(p) for p in v] for k, v in SENSITIVE_PATTERNS.items()}
_COMPILED_I = [re.compile(p) for p in INJECTION_PATTERNS]
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_LONGNUM = re.compile(r"(?<!\d)(?:\d[ -]?){8,19}(?!\d)")


def sensitive_hits(message: str) -> dict[str, list[str]]:
    t = normalize(message)
    hits = {cat: [p.pattern for p in pats if p.search(t)] for cat, pats in _COMPILED_S.items()}
    return {k: v for k, v in hits.items() if v}


def injection_hits(message: str) -> list[str]:
    t = normalize(message)
    return [p.pattern for p in _COMPILED_I if p.search(t)]


def validate_input(message: str, max_chars: int) -> tuple[str | None, str]:
    """Returns (error_or_None, cleaned_message)."""
    cleaned = _CONTROL.sub("", message or "").strip()
    if not cleaned:
        return "empty_message", cleaned
    if len(cleaned) > max_chars:
        return "message_too_long", cleaned[:max_chars]
    return None, cleaned


def mask_pii(text: str) -> str:
    """Masks emails and long digit sequences (card/phone-like) for traces and logs."""
    return _LONGNUM.sub("[NUMBER]", _EMAIL.sub("[EMAIL]", text or ""))


# Feature suggestions / product feedback (Level 2). Patterns run on normalize()d text (Arabic letter variants unified).
# A hit means "this message contains a suggestion"; it is OR-ed with the LLM's feedback list, like the sensitive detector.
FEEDBACK_PATTERNS = [
    r"\bsuggestions?\b", r"\bfeature request\b", r"\bit would be (nice|great|helpful|good|useful)\b",
    r"\bwould (love|like) (it )?if\b", r"\bplease (add|let us|allow|make it possible|support|consider)\b",
    r"\b(you|meetora) should (add|support|allow|offer)\b", r"\bi wish\b", r"\bwe wish\b", r"\bone idea\b",
    r"\bmy idea\b", r"\bit'?d be (nice|great)\b",
    r"اقتراح", r"اقترح", r"يا ?ريت", r"نتمني", r"اتمني", r"ضيفوا", r"تضيفوا", r"فكره لتحسين",
]
_COMPILED_F = [re.compile(p) for p in FEEDBACK_PATTERNS]


def feedback_hits(message: str) -> list[str]:
    t = normalize(message)
    return [p.pattern for p in _COMPILED_F if p.search(t)]
