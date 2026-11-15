"""Pure helpers for the workspace document reader."""

import re
import unicodedata


_VIETNAMESE_MARKERS = set(
    "ăâêôơưđ"
    "áàảãạấầẩẫậắằẳẵặ"
    "ếềểễệốồổỗộớờởỡợ"
    "ứừửữự"
)


def looks_vietnamese(text):
    """Return whether Vietnamese-specific letters are sufficiently frequent."""
    letters = [
        char for char in unicodedata.normalize("NFC", str(text or "")).casefold()
        if char.isalpha()
    ]
    if not letters:
        return False
    marked = sum(char in _VIETNAMESE_MARKERS for char in letters)
    return marked / len(letters) >= 0.08 and marked >= 2


def can_translate(section, document_title):
    """Return whether a section is eligible for Vietnamese translation."""
    content = str((section or {}).get("content") or "")
    title = str(document_title or "").casefold()
    return bool(content.strip()) and not looks_vietnamese(content) and not title.endswith(
        (".py", ".json", ".csv")
    )


def default_reader_index(sections, task):
    """Return the section index represented by the active task."""
    if not sections or not isinstance(task, dict):
        return 0
    section_id = str(task.get("section_id") or "")
    if section_id == "REVIEW":
        return 0
    for index, section in enumerate(sections):
        if str(section.get("id") or "") == section_id:
            return index
    return 0


def reader_label(section, index):
    """Build the user-facing label for one reader section."""
    pages = str(section.get("pages") or "Chưa xác định")
    if pages.lower().startswith("trang"):
        pages = pages[5:].strip()
    return f"Chặng {index + 1} · trang {pages} · {section.get('title') or 'Chưa đặt tên'}"


def clamp_reader_index(index, total):
    """Clamp a reader index to the available section range."""
    if total <= 0:
        return 0
    return max(0, min(int(index), total - 1))
