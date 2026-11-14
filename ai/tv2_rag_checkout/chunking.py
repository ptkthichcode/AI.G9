import re
import unicodedata
from collections import Counter
from typing import Dict, List, Optional, Tuple, Union

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")

_STOPWORDS = {
    "la", "gi", "cua", "va", "de", "cho", "toi", "minh", "em", "ban", "the", "nao",
    "co", "khong", "mot", "cac", "nhung", "duoc", "trong", "o", "thi", "ma", "nay",
    "do", "khi", "se", "da", "rat", "hay", "voi", "tu", "den", "vi", "sao", "nhu",
    "a", "an", "the", "is", "of", "to", "and", "in", "what", "how", "does",
}

# =====================================================================
# Tiện ích văn bản dùng chung cho cả package
# =====================================================================
def count_words(text: str) -> int:
    return len((text or "").split())


def strip_accents(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def normalize(text: str) -> str:
    """Chữ thường, bỏ dấu, gộp khoảng trắng - dùng để so khớp."""
    return re.sub(r"\s+", " ", strip_accents(text).lower()).strip()


def tokenize(text: str, remove_stopwords: bool = True) -> List[str]:
    toks = re.findall(r"\w+", normalize(text))
    toks = [t for t in toks if len(t) > 1 or t.isdigit()]
    if remove_stopwords:
        toks = [t for t in toks if t not in _STOPWORDS]
    return toks


# =====================================================================
# Nhận diện loại nội dung
# =====================================================================
_FORMULA_RE = re.compile(r"[=∑∫√≈≤≥±×÷^∂∇→⇒]")
_DEFINITION_RE = re.compile(
    r"\b(la|duoc dinh nghia|dinh nghia|goi la|duoc goi|nghia la|khai niem|dinh ly|dinh luat|"
    r"cong thuc|tinh chat|nguyen ly|nguyen tac|thuat toan|phuong phap|vi du|luu y|chu y|"
    r"tom lai|ket luan|means|is defined|definition|theorem|formula|algorithm|example|note)\b"
)
_BULLET_RE = re.compile(r"^([-•*·▪●]|\d+[.)]|[a-zA-Z][.)])\s+")
_HEADING_START_RE = re.compile(
    r"^(\d+(\.\d+)*[.)]?|[IVXLC]+[.)]|chuong|muc|phan|bai|chapter|section|part)\b", re.I
)


def has_formula(text: str) -> bool:
    return bool(_FORMULA_RE.search(text or ""))


def has_definition(text: str) -> bool:
    return bool(_DEFINITION_RE.search(normalize(text)))


def _is_heading(line: str) -> bool:
    """Dòng ngắn, không kết thúc bằng dấu câu, trông như tiêu đề mục."""
    line = line.strip()
    n = len(line.split())
    if not line or n > 12 or line[-1] in ".!?;,:" or has_formula(line):
        return False
    return bool(_HEADING_START_RE.match(normalize(line))) or line.isupper() or line.istitle()


# =====================================================================
# BƯỚC 1: Làm sạch
# =====================================================================
_NOISE_PATTERNS = [
    r"^(page|trang|slide)\s*\d+(\s*(of|/|tren)\s*\d+)?$",   # "Page 3 of 6", "Trang 4"
    r"^\d{1,4}$",                                             # số trang đứng một mình
    r"^[\W_]{3,}$",                                           # đường kẻ ----- ===== ***
    r".*(\.\s?){4,}\s*\d+$",                                  # dòng mục lục "Chương 1 ....... 5"
    r"^(muc luc|table of contents|contents|danh muc (hinh|bang)( anh)?)$",
    r".*(copyright|©|all rights reserved|ban quyen|luu hanh noi bo).*",
    r"^(https?://|www\.)\S+$",                                # dòng chỉ có URL
    r"^\S+@\S+\.\S+$",                                        # dòng chỉ có email
]
_NOISE_RE = [re.compile(p) for p in _NOISE_PATTERNS]
_TRAILING_PAGE_RE = re.compile(r"\s*(page|trang)\s*\d+\s*(of|/)\s*\d+\s*$", re.I)
_TAIL_HEADING_RE = re.compile(
    r"^(tai lieu tham khao|references|bibliography|loi cam on|acknowledg(e)?ments?)\W*$"
)


def _line_key(line: str) -> str:
    return re.sub(r"\d+", "#", normalize(line))


def _is_noise_line(line: str) -> bool:
    n = normalize(line)
    return any(r.match(n) for r in _NOISE_RE)


def _should_join(prev: str, nxt: str) -> bool:
    """Nối dòng bị PDF ngắt giữa câu (dòng trước chưa kết thúc, dòng sau viết thường)."""
    if prev[-1] in ".!?:;" or _BULLET_RE.match(nxt) or _is_heading(prev) or _is_heading(nxt):
        return False
    return nxt[0].islower() or prev.endswith(",")


def clean_text(text: str, return_report: bool = False) -> Union[str, Tuple[str, Dict]]:
    """Loại nhiễu, giữ nội dung học thuật. Các đoạn cách nhau bằng dòng trống."""
    report = {"original_words": count_words(text), "noise_lines": 0,
              "repeated_lines": 0, "tail_cut": False}
    t = unicodedata.normalize("NFC", text or "")
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    t = re.sub(r"[\u200b\u200c\u200d\ufeff\x00-\x08\x0b\x0c\x0e-\x1f]", "", t)
    t = re.sub(r"(\w)-\n(\w)", r"\1\2", t)  # "tính-\ntoán" -> "tínhtoán" (từ bị gạch nối cuối dòng)

    lines = [_TRAILING_PAGE_RE.sub("", re.sub(r"[ \t]+", " ", l).strip()) for l in t.split("\n")]

    # Header/footer: dòng ngắn lặp lại >= 3 lần (đã che số) và không chứa công thức
    counts = Counter(_line_key(l) for l in lines if l and 3 <= len(l.split()) <= 25)

    kept: List[str] = []
    for l in lines:
        if not l:
            kept.append("")
        elif _is_noise_line(l):
            report["noise_lines"] += 1
        elif 3 <= len(l.split()) <= 25 and counts[_line_key(l)] >= 3 and not has_formula(l):
            report["repeated_lines"] += 1
        else:
            kept.append(l)

    # Cắt phần đuôi (Tài liệu tham khảo / Lời cảm ơn) nếu nằm ở nửa sau tài liệu
    non_empty = [i for i, l in enumerate(kept) if l]
    for pos, i in enumerate(non_empty):
        if pos > 0.6 * len(non_empty) and _TAIL_HEADING_RE.match(normalize(kept[i])):
            kept = kept[:i]
            report["tail_cut"] = True
            break

    # Dựng lại đoạn văn
    paras: List[str] = []
    buf = ""
    for l in kept:
        if not l:
            if buf:
                paras.append(buf)
                buf = ""
        elif buf and _should_join(buf, l):
            buf += " " + l
        else:
            if buf:
                paras.append(buf)
            buf = l
    if buf:
        paras.append(buf)

    cleaned = "\n\n".join(paras)
    report["cleaned_words"] = count_words(cleaned)
    return (cleaned, report) if return_report else cleaned


# =====================================================================
# BƯỚC 2: Tách đơn vị
# =====================================================================
def _split_units(text: str, size: int) -> List[str]:
    sentences = [p.strip() for p in _SENT_SPLIT.split(text or "") if p.strip()]

    # Gắn tiêu đề / câu dẫn "...:" với nội dung ngay sau để không bị tách rời
    merged: List[str] = []
    carry = ""
    for s in sentences:
        if carry:
            s, carry = f"{carry} {s}", ""
        if _is_heading(s) or s.endswith(":"):
            carry = s
            continue
        merged.append(s)
    if carry:
        merged.append(carry)

    units: List[str] = []
    for piece in merged:
        words = piece.split()
        if len(words) <= size:
            units.append(piece)
        else:  # câu quá dài -> buộc phải cắt theo từ
            for i in range(0, len(words), size):
                units.append(" ".join(words[i:i + size]))
    return units


# =====================================================================
# BƯỚC 4: Lọc chunk + nhãn
# =====================================================================
def chunk_importance(text: str) -> float:
    """Điểm 0-1: chunk càng có định nghĩa/công thức/từ vựng đa dạng càng quan trọng."""
    toks = tokenize(text)
    density = len(set(toks)) / max(1, len(toks))
    score = 0.3 + 0.3 * has_definition(text) + 0.3 * has_formula(text) + 0.1 * density
    return round(min(1.0, score), 2)


def _is_low_value(text: str, min_words: int) -> bool:
    if has_formula(text):
        return False
    if len(tokenize(text)) < 3:  # gần như không có từ nội dung
        return True
    return count_words(text) < min_words and not has_definition(text)


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / max(1, len(a | b))


def _dedupe(chunks: List[Dict], threshold: float = 0.9) -> Tuple[List[Dict], int]:
    kept, kept_sets, dropped = [], [], 0
    for c in chunks:
        s = set(tokenize(c["text"]))
        if any(_jaccard(s, k) >= threshold for k in kept_sets):
            dropped += 1
            continue
        kept.append(c)
        kept_sets.append(s)
    return kept, dropped


# =====================================================================
# BƯỚC 3 + điều phối
# =====================================================================
def _chunk_core(text, size, overlap, section_id, title, clean, min_words, drop_low_value):
    if size <= 0:
        raise ValueError("size phải > 0")
    overlap = max(0, min(overlap, size // 2))
    report: Dict = {"original_words": count_words(text)}
    if clean:
        text, rep = clean_text(text, return_report=True)
        report.update(rep)

    raw: List[str] = []
    cur: List[str] = []
    cur_w, has_new = 0, False
    for unit in _split_units(text, size):
        w = count_words(unit)
        if cur and cur_w + w > size:
            raw.append(" ".join(cur))
            tail, tw = [], 0
            for x in reversed(cur):  # phần đuôi làm overlap
                xw = count_words(x)
                if tw + xw > overlap:
                    break
                tail.insert(0, x)
                tw += xw
            cur, cur_w, has_new = tail, tw, False
        cur.append(unit)
        cur_w += w
        has_new = True
    if cur and has_new:
        raw.append(" ".join(cur))

    chunks: List[Dict] = []
    low_dropped = 0
    for body in raw:
        if drop_low_value and _is_low_value(body, min_words):
            low_dropped += 1
            continue
        chunks.append({"section_id": section_id, "title": title, "text": body,
                       "word_count": count_words(body), "has_formula": has_formula(body),
                       "has_definition": has_definition(body), "importance": chunk_importance(body)})
    chunks, dup_dropped = _dedupe(chunks)
    prefix = section_id or "doc"
    for i, c in enumerate(chunks, 1):
        c["id"] = f"{prefix}_c{i}"
    report.update({"chunks": len(chunks), "low_value_dropped": low_dropped, "duplicates_dropped": dup_dropped})
    return chunks, report


def chunk_text(
    text: str,
    size: int = 300,
    overlap: int = 50,
    section_id: Optional[str] = None,
    title: Optional[str] = None,
    clean: bool = True,
    min_words: int = 8,
    drop_low_value: bool = True,
    return_report: bool = False,
    strategy: str = "sentence",
):
    """
    Làm sạch rồi cắt 1 văn bản thành các chunk.
    Mỗi chunk: id, section_id, title, text, word_count, has_formula, has_definition, importance.
    return_report=True -> trả (chunks, report) để đưa số liệu "đã loại bao nhiêu nhiễu" vào báo cáo.
    """
    if strategy != "sentence":
        raise ValueError("strategy hiện chỉ hỗ trợ 'sentence'.")
    chunks, report = _chunk_core(text, size, overlap, section_id, title, clean, min_words, drop_low_value)
    return (chunks, report) if return_report else chunks


def chunk_sections(sections: List[Dict], size: int = 300, overlap: int = 50,
                   clean: bool = True, min_words: int = 8, drop_low_value: bool = True,
                   return_report: bool = False, strategy: str = "sentence"):
    """
    Cắt danh sách mục từ TV1. Mỗi mục: {"id","title","content"} (chấp nhận "text"/"body" thay "content").
    """
    if strategy != "sentence":
        raise ValueError("strategy hiện chỉ hỗ trợ 'sentence'.")
    all_chunks: List[Dict] = []
    total = Counter()
    for idx, sec in enumerate(sections or [], start=1):
        sid = str(sec.get("id", f"s{idx}"))
        content = sec.get("content") or sec.get("text") or sec.get("body") or ""
        chunks, rep = _chunk_core(content, size, overlap, sid, sec.get("title"), clean, min_words, drop_low_value)
        all_chunks.extend(chunks)
        for k, v in rep.items():
            if isinstance(v, (int, bool)):
                total[k] += int(v)
    all_chunks, dup = _dedupe(all_chunks)  # trùng lặp giữa các mục
    total["duplicates_dropped"] += dup
    total["chunks"] = len(all_chunks)
    return (all_chunks, dict(total)) if return_report else all_chunks