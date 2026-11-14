"""Shared text normalization helpers."""

import re

from core.constants import ALLOWED_PROPER_NOUNS

_ACRONYM_RE = re.compile(r"^[A-Z]{2,5}$")
_WORD_RE = re.compile(r"\b[\wÀ-ỹ]+(?:['’][\wÀ-ỹ]+)*\b", re.UNICODE)
_PROPER_NOUNS = {value.casefold(): value for value in ALLOWED_PROPER_NOUNS}


def normalize_title_case(value):
    """Convert probable Title Case headings to sentence case."""
    text = str(value or "")
    words = list(_WORD_RE.finditer(text))
    if not words:
        return text

    candidates = [
        match.group()
        for match in words
        if not _ACRONYM_RE.fullmatch(match.group())
        and match.group().casefold() not in _PROPER_NOUNS
    ]
    initial_caps = sum(
        word[:1].isupper() for word in candidates if len(word) > 1
    )
    countable = sum(len(word) > 1 for word in candidates)
    if not countable or initial_caps / countable < 0.6:
        return text

    pieces = []
    cursor = 0
    for index, match in enumerate(words):
        pieces.append(text[cursor:match.start()])
        word = match.group()
        if _ACRONYM_RE.fullmatch(word):
            normalized = word
        elif word.casefold() in _PROPER_NOUNS:
            normalized = _PROPER_NOUNS[word.casefold()]
        elif index == 0:
            normalized = word[:1].upper() + word[1:].lower()
        else:
            normalized = word.lower()
        pieces.append(normalized)
        cursor = match.end()
    pieces.append(text[cursor:])
    return "".join(pieces)
