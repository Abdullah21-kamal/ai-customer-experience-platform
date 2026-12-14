"""Text normalization shared by retrieval, keyword detection and evidence checks (Arabic + English)."""
from __future__ import annotations

import re
import unicodedata

_AR_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")  # tashkeel + tatweel
_AR_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "«": '"', "»": '"', "–": "-", "—": "-", "→": "->",
                         "←": "<-", "،": ",", "؛": ";", "؟": "?"})
_WS = re.compile(r"\s+")
_ARABIC_CHAR = re.compile(r"[؀-ۿ]")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_TOKEN = re.compile(r"\w+", re.UNICODE)


def normalize(text: str) -> str:
    """Lowercase, NFKC, unify Arabic letter variants, strip diacritics, Latin digits, unify quotes, collapse spaces."""
    t = unicodedata.normalize("NFKC", text or "")
    t = _AR_DIACRITICS.sub("", t).translate(_AR_MAP).translate(_DIGITS).translate(_QUOTES).lower()
    return _WS.sub(" ", t).strip()


def normalize_for_match(text: str) -> str:
    """Stricter form for evidence matching: also drops markdown/punctuation so formatting differences don't matter."""
    t = normalize(text)
    t = re.sub(r"[*_`|#>\"'()\[\]{}.,;:!?]", " ", t)
    return _WS.sub(" ", t).strip()


def has_arabic(text: str) -> bool:
    return bool(_ARABIC_CHAR.search(text or ""))


def numbers_in(text: str) -> set[str]:
    return {n.replace(",", ".") for n in _NUMBER.findall(normalize(text))}


_AR_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")


def tokenize(text: str) -> list[str]:
    """Simple multilingual tokenizer with light Arabic prefix stripping (no stemming library needed)."""
    out = []
    for tok in _TOKEN.findall(normalize(text)):
        if has_arabic(tok):
            for p in _AR_PREFIXES:
                if tok.startswith(p) and len(tok) - len(p) >= 2:
                    tok = tok[len(p):]
                    break
        if len(tok) > 1:
            out.append(tok)
    return out
