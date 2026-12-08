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


DEFAULT_LLM_MAX_CHARS = 16_000


def _clip_snippet(text, limit):
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(cleaned) <= limit:
        return cleaned
    if limit <= 3:
        return cleaned[:limit]
    cut = cleaned[: limit - 3].rsplit(" ", 1)[0].strip()
    if not cut:
        cut = cleaned[: limit - 3]
    return f"{cut}..."


def compact_text_for_llm(text, pages=None, max_chars=DEFAULT_LLM_MAX_CHARS):
    """Keep full short texts and evenly compress oversized documents across pages/sections."""
    raw = str(text or "").strip()
    if max_chars <= 0 or len(raw) <= max_chars:
        return raw

    non_empty_pages = [
        (
            index + 1 if page.get("page") is None else page.get("page"),
            str(page.get("text") or "").strip(),
        )
        for index, page in enumerate(pages or [])
        if str(page.get("text") or "").strip()
    ]
    if non_empty_pages:
        overhead = len("[Trang 999]\n\n\n")
        total_pages = len(non_empty_pages)
        per_page = max(40, (max_chars - total_pages * overhead) // total_pages)
        if total_pages * (per_page + overhead) > max_chars:
            step = max(1, (total_pages * (40 + overhead) + max_chars - 1) // max_chars)
            sampled = non_empty_pages[::step]
            if non_empty_pages[-1] not in sampled:
                sampled.append(non_empty_pages[-1])
            non_empty_pages = sampled
            per_page = max(
                40,
                (max_chars - len(non_empty_pages) * overhead) // len(non_empty_pages),
            )
        parts = [
            f"[Trang {page_no}]\n{_clip_snippet(page_text, per_page)}"
            for page_no, page_text in non_empty_pages
        ]
        return "\n\n".join(parts)[:max_chars].rstrip()

    head_len = int(max_chars * 0.4)
    mid_len = int(max_chars * 0.35)
    tail_len = max(0, max_chars - head_len - mid_len - 16)
    mid_start = max(head_len, (len(raw) - mid_len) // 2)
    return (
        f"{raw[:head_len].rstrip()}\n\n...\n\n"
        f"{raw[mid_start:mid_start + mid_len].strip()}\n\n...\n\n"
        f"{raw[-tail_len:].lstrip() if tail_len else ''}"
    )[:max_chars].strip()
