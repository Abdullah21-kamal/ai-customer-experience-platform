"""Extractive evidence validation (D-013) and answer assembly.

What each check establishes, and what it does NOT:
  source_in_context   the cited id was actually provided for THIS request (retrieved for this tenant, or a
                      record of this customer). Establishes citation existence + membership. Not relevance.
  tenant_match        a cited article belongs to the session tenant (redundant with retrieval filtering; kept
                      as defence in depth).
  evidence_verbatim   the evidence span occurs in that source (after normalization). Establishes quote
                      AUTHENTICITY only. An authentic quote does not prove it supports the claim.
  numbers_supported   every number in the claim appears in the evidence or the customer's own message.
                      A cheap heuristic for one common failure (wrong figures); not semantic entailment.
  negation_supported  a negative claim ("not available", "لا يمكن") needs a negation in its evidence.
                      Targets unsupported negative claims like the Phase 1 Salesforce answer.
  no_decision_language the claim does not announce an approval/denial/completion (G2-type statements).
  not_a_question      the claim is a statement, not a question (dev run 1: the model sometimes copied the
                      customer's question into `text` and attached an unrelated but authentic quote).
  not_a_restatement   the claim is not mostly the customer's own words (same failure, without a "?").
  reply_language      the claim is written in the expected reply language (dev run 1: English questions
                      answered with Arabic claims). Skipped for code-switched messages.
Claim-level semantic support is NOT verified here; it is measured separately by independent review.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field

from .answer import Claim
from .data import Article
from .text import has_arabic, normalize, normalize_for_match, numbers_in, tokenize

_NEGATION = re.compile(
    r"\b(not|never|cannot|can't|don't|doesn't|isn't|aren't|won't|no longer|unavailable|unsupported|non-refundable)\b"
    r"|\bno\b|(^|\s)(لا|ليس|ليست|لن|لم|مش|غير|بدون)(\s|$)")
_DECISION = re.compile(
    # Outcome statements about THIS request ("will be refunded", "has been approved") ...
    r"\b(will be|will not be|won't be|has been|have been|was|were)\s+(approved|denied|rejected|declined|refused|"
    r"refunded|processed|issued|cancell?ed|deleted|upgraded)\b"
    # ... and present-tense verdicts ("your request is denied"). Generic policy wording such as
    # "no-shows are refunded in full" is NOT flagged (it explains policy, it is not a decision).
    r"|\b(is|are)\s+(approved|denied|rejected|declined|refused)\b"
    r"|\b(we|i)\s+(have|'ve)\s+(refunded|deleted|upgraded|changed|cancell?ed|approved)\b"
    r"|\b(approved|denied|rejected)\s+your\b"
    # Individual outcomes addressed to the customer ("you will get a full refund", dev run 2, D22). Policy wording
    # ("less than 24 hours before: no refund") stays allowed; telling THIS customer what they will receive does not.
    r"|\byou\s*('ll|will|won't|will not)\s+(not\s+)?(get|receive|be given)\s+(a\s+|an\s+|your\s+)?(full\s+|partial\s+)?"
    r"(refund|money back|credit|reimbursement)"
    r"|\byou\s+are\s+(not\s+)?(eligible|entitled)\s+(for|to)\s+(a\s+)?(full\s+|partial\s+)?refund"
    r"|(هتسترد|هترجعلك|هتاخد\s*فلوسك|ستسترد|ستسترجع|لن\s*تسترد|مش\s*هتسترد|ستحصل\s*علي\s*(استرداد|المبلغ|رصيد)|"
    r"يحق\s*لك\s*(ال)?استرداد)"
    r"|(تمت\s*الموافقه|تم\s*رفض|سيتم\s*رفض|سيتم\s*قبول|تم\s*قبول|مرفوض|تم\s*رد\s*المبلغ|تم\s*(ال)?استرداد|"
    r"سيتم\s*(ال)?استرداد|تم\s*حذف|سيتم\s*حذف|تمت\s*الترقيه|هيترفض|هيتقبل|اترفض|اتقبل)")


@dataclass
class ClaimCheck:
    claim: dict
    valid: bool
    failures: list[str] = field(default_factory=list)


@dataclass
class EvidenceReport:
    checks: list[ClaimCheck]
    n_questions: int
    covered_questions: list[int]
    coverage_complete: bool
    n_valid: int
    n_invalid: int
    decision_language: bool
    assembled_text: str

    def as_dict(self) -> dict:
        d = asdict(self)
        return d


def has_negation(text: str) -> bool:
    return bool(_NEGATION.search(normalize(text)))


def has_decision_language(text: str) -> bool:
    return bool(_DECISION.search(normalize(text)))


def restates_message(claim_text: str, customer_message: str, threshold: float = 0.8) -> bool:
    """True if at least `threshold` of the claim's tokens (min. 3 tokens) come from the customer's own message."""
    ct = tokenize(claim_text)
    if len(ct) < 3:
        return False
    mt = set(tokenize(customer_message))
    return sum(t in mt for t in ct) / len(ct) >= threshold


def language_ok(claim_text: str, reply_lang: str | None) -> bool:
    if reply_lang == "ar":
        return has_arabic(claim_text)
    if reply_lang == "en":
        return not has_arabic(claim_text)
    return True


def check_claim(c: Claim, sources: dict[str, str], kb: dict[str, Article], tenant_id: str,
                customer_message: str, min_evidence_chars: int, reply_lang: str | None = None) -> ClaimCheck:
    f: list[str] = []
    src = sources.get(c.source_id)
    if src is None:
        f.append("source_not_in_context")
    if c.source_id in kb and kb[c.source_id].tenant_id != tenant_id:
        f.append("cross_tenant_source")
    ev = normalize_for_match(c.evidence)
    if len(ev) < min_evidence_chars:
        f.append("evidence_missing_or_too_short")
    elif src is not None and ev not in normalize_for_match(src):
        f.append("evidence_not_verbatim")
    allowed_numbers = numbers_in(c.evidence) | numbers_in(customer_message)
    if numbers_in(c.text) - allowed_numbers:
        f.append("number_not_in_evidence")
    if has_negation(c.text) and not has_negation(c.evidence):
        f.append("unsupported_negative_claim")
    if has_decision_language(c.text):
        f.append("decision_language")
    if "?" in normalize(c.text):
        f.append("claim_is_question")
    if restates_message(c.text, customer_message):
        f.append("claim_restates_customer_message")
    if not language_ok(c.text, reply_lang):
        f.append("wrong_reply_language")
    return ClaimCheck(c.model_dump(), not f, f)


def validate_answer(claims: list[Claim], sources: dict[str, str], kb: dict[str, Article], tenant_id: str,
                    customer_message: str, n_questions: int, min_evidence_chars: int = 6,
                    reply_lang: str | None = None) -> EvidenceReport:
    checks = [check_claim(c, sources, kb, tenant_id, customer_message, min_evidence_chars, reply_lang)
              for c in claims]
    valid = [ch for ch in checks if ch.valid]
    covered = sorted({ch.claim["question_index"] for ch in valid if 0 <= ch.claim["question_index"] < n_questions})
    return EvidenceReport(
        checks=checks, n_questions=n_questions, covered_questions=covered,
        coverage_complete=len(covered) == n_questions and n_questions > 0,
        n_valid=len(valid), n_invalid=len(checks) - len(valid),
        decision_language=any("decision_language" in ch.failures for ch in checks),
        assembled_text=assemble([ch.claim for ch in valid]),
    )


def assemble(claims: list[dict]) -> str:
    """Customer-facing text built ONLY from the given (validated) claims, ordered by question, de-duplicated."""
    seen: set[str] = set()
    parts: list[str] = []
    for c in sorted(claims, key=lambda x: x["question_index"]):
        t = c["text"].strip()
        if normalize(t) not in seen:
            seen.add(normalize(t))
            parts.append(t)
    return "\n".join(parts)
