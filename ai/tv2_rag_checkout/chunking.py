import re
import unicodedata
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple, Union

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")

_STOPWORDS = {
    "la", "gi", "cua", "va", "de", "cho", "toi", "minh", "em", "ban", "the", "nao",
    "co", "khong", "mot", "cac", "nhung", "duoc", "trong", "o", "thi", "ma", "nay",
    "do", "khi", "se", "da", "rat", "hay", "voi", "tu", "den", "vi", "sao", "nhu",
    "a", "an", "is", "of", "to", "and", "in", "what", "how", "does",
}

STRATEGIES = ("sentence", "window")
SENTENCE_MAX_WORDS = 80          # chế độ "sentence": câu dài hơn mức này bị cắt theo từ
DEFAULT_MIN_WORDS = {"sentence": 4, "window": 8}
REPEAT_MIN = 4                   # dòng ngắn lặp >= 4 lần mới coi là header/footer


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
    """
    Tách từ khóa. Giữ token 1 ký tự khi nó là chữ cái ASCII (ký hiệu như w, t, x trong công thức),
    còn "ý", "ư"... (1 ký tự sau khi bỏ dấu) vẫn bị loại để tránh nhiễu.
    """
    toks: List[str] = []
    for raw in re.findall(r"\w+", text or ""):
        n = normalize(raw)
        if not n:
            continue
        single_symbol = len(raw) == 1 and raw.isascii() and raw.isalpha()
        if len(n) > 1 or n.isdigit() or single_symbol:
            toks.append(n)
    if remove_stopwords:
        toks = [t for t in toks if t not in _STOPWORDS]
    return toks


# =====================================================================
# Nhận diện loại nội dung
# =====================================================================
_FORMULA_RE = re.compile(r"[=∑∫√≈≤≥±×÷^∂∇→⇒]")
_MATH_SYMBOL_RE = re.compile(r"[∑∫√≈≤≥±×÷∂∇→⇒]")
# Lưu ý: KHÔNG để "la" đứng một mình (sau khi bỏ dấu "là" có ở hầu hết câu) -> chỉ dùng cụm đặc trưng
_DEFINITION_RE = re.compile(
    r"\b(duoc dinh nghia|dinh nghia|goi la|duoc goi|nghia la|khai niem|dinh ly|dinh luat|"
    r"cong thuc|tinh chat|nguyen ly|nguyen tac|thuat toan|phuong phap|vi du|luu y|chu y|"
    r"tom lai|ket luan|la mot|la tap hop|la ham|la phep|la ky thuat|la phuong phap|"
    r"means|is defined|definition|theorem|formula|algorithm|example|note)\b"
)
_BULLET_RE = re.compile(r"^([-•*·▪●]|\d+[.)]|[a-zA-Z][.)])\s+")
# Tiêu đề: "1.2 Tên", "3. Tên", "II. Tên", "Chương 3", "Section 2"...
# ("Bài toán này khó" KHÔNG khớp vì sau "bài" phải là số/số La Mã)
_HEADING_START_RE = re.compile(
    r"^((\d+(\.\d+)+[.)]?|\d+[.)]|[ivxlc]+[.)])\s+\S|"
    r"(chuong|muc|phan|bai|chapter|section|part)\s+(\d+|[ivxlc]+)\b)", re.I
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
    return (bool(_HEADING_START_RE.match(normalize(line)))
            or line.isupper() or (n >= 2 and line.istitle()))


# =====================================================================
# BƯỚC 1: Làm sạch
# =====================================================================
_NOISE_PATTERNS = [
    r"^(page|trang|slide)\s*\d+(\s*(of|/|tren)\s*\d+)?$",   # "Page 3 of 6", "Trang 4"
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
    if _MATH_SYMBOL_RE.search(line):      # dòng chứa ký hiệu toán không phải đường kẻ
        return False
    n = normalize(line)
    return any(r.match(n) for r in _NOISE_RE)


def _page_number_indices(lines: List[str]) -> set:
    """
    Dòng chỉ có số (<= 4 chữ số) chỉ bị xóa khi trông giống số trang:
    (a) từ 2 dòng trở lên và tăng dần đều (bước 1-5), hoặc (b) nằm ở dòng đầu/cuối tài liệu.
    Số liệu đứng riêng một dòng giữa nội dung được giữ lại.
    """
    idx = [i for i, l in enumerate(lines) if re.fullmatch(r"\d{1,4}", l)]
    if not idx:
        return set()
    if len(idx) >= 2:
        nums = [int(lines[i]) for i in idx]
        if all(1 <= b - a <= 5 for a, b in zip(nums, nums[1:])):
            return set(idx)
    non_empty = [i for i, l in enumerate(lines) if l]
    edges = {non_empty[0], non_empty[-1]} if non_empty else set()
    return {i for i in idx if i in edges}


def _should_join(prev: str, nxt: str) -> bool:
    """Nối dòng bị PDF ngắt giữa câu (dòng trước chưa kết thúc, dòng sau viết thường)."""
    if prev[-1] in ".!?:;" or _BULLET_RE.match(nxt) or _is_heading(prev) or _is_heading(nxt):
        return False
    return nxt[0].islower() or prev.endswith(",")


def _join_hyphenation(t: str) -> str:
    # Tiếng Anh: "compu-\ntation" -> "computation" (nối liền khi 2 phía đều là chữ ASCII)
    t = re.sub(r"\b([A-Za-z]+)-\n([a-z]+)\b", r"\1\2", t)
    # Còn lại (tiếng Việt: các âm tiết tách bằng khoảng trắng): nối bằng dấu cách, không dính chữ
    return re.sub(r"(\w)-\n(\w)", r"\1 \2", t)


def clean_text(text: str, return_report: bool = False) -> Union[str, Tuple[str, Dict]]:
    """Loại nhiễu, giữ nội dung học thuật. Các đoạn cách nhau bằng dòng trống."""
    report = {"original_words": count_words(text), "noise_lines": 0,
              "repeated_lines": 0, "tail_cut": False}
    t = unicodedata.normalize("NFC", text or "")
    t = t.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    t = re.sub(r"[\u200b\u200c\u200d\ufeff\x00-\x08\x0b\x0c\x0e-\x1f]", "", t)
    t = _join_hyphenation(t)

    lines = [_TRAILING_PAGE_RE.sub("", re.sub(r"[ \t]+", " ", l).strip()) for l in t.split("\n")]
    page_nums = _page_number_indices(lines)

    # Header/footer: dòng ngắn lặp lại >= REPEAT_MIN lần (đã che số), không chứa công thức/định nghĩa
    counts = Counter(_line_key(l) for l in lines if l and 3 <= len(l.split()) <= 25)

    kept: List[str] = []
    for i, l in enumerate(lines):
        if not l:
            kept.append("")
        elif i in page_nums or _is_noise_line(l):
            report["noise_lines"] += 1
        elif (3 <= len(l.split()) <= 25 and counts[_line_key(l)] >= REPEAT_MIN
              and not has_formula(l) and not has_definition(l)):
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


def _window_chunks(units: List[str], size: int, overlap: int) -> List[str]:
    """Gom các đơn vị thành cửa sổ ~size từ, chồng lấn ~overlap từ."""
    raw: List[str] = []
    cur: List[str] = []
    cur_w, has_new = 0, False
    for unit in units:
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
    return raw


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


def _dedupe(chunks: List[Dict], threshold: float = 0.9) -> Tuple[List[Dict], int]:
    """Loại chunk gần trùng (Jaccard >= threshold). Dùng chỉ mục ngược để tránh so khớp O(n^2)."""
    kept: List[Dict] = []
    kept_sizes: List[int] = []
    index: Dict[str, List[int]] = defaultdict(list)
    dropped = 0
    for c in chunks:
        s = set(tokenize(c["text"]))
        shared: Counter = Counter()
        for tok in s:
            for k in index.get(tok, ()):
                shared[k] += 1
        if any(n / (len(s) + kept_sizes[k] - n) >= threshold for k, n in shared.items()):
            dropped += 1
            continue
        for tok in s:
            index[tok].append(len(kept))
        kept.append(c)
        kept_sizes.append(len(s))
    return kept, dropped


# =====================================================================
# BƯỚC 3 + điều phối
# =====================================================================
def _chunk_core(text, size, overlap, section_id, title, clean, min_words, drop_low_value, strategy):
    if strategy not in STRATEGIES:
        raise ValueError(f"strategy phải là một trong {STRATEGIES}")
    if size <= 0:
        raise ValueError("size phải > 0")
    if min_words is None:
        min_words = DEFAULT_MIN_WORDS[strategy]
    overlap = max(0, min(overlap, size // 2))
    report: Dict = {"original_words": count_words(text)}
    if clean:
        text, rep = clean_text(text, return_report=True)
        report.update(rep)

    if strategy == "sentence":   # mỗi chunk là 1 câu (tiêu đề/câu dẫn được gắn vào câu sau)
        raw = _split_units(text, min(size, SENTENCE_MAX_WORDS))
    else:                        # cửa sổ ~size từ có overlap
        raw = _window_chunks(_split_units(text, size), size, overlap)

    prefix = section_id or "doc"
    chunks: List[Dict] = []
    low_dropped = 0
    # pos gán TRƯỚC khi lọc để pos±1 vẫn trỏ đúng câu liền kề trong mục
    for pos, body in enumerate(raw):
        if drop_low_value and _is_low_value(body, min_words):
            low_dropped += 1
            continue
        chunks.append({"id": f"{prefix}_c{pos + 1}", "section_id": section_id, "title": title,
                       "text": body, "pos": pos, "word_count": count_words(body),
                       "has_formula": has_formula(body), "has_definition": has_definition(body),
                       "importance": chunk_importance(body)})
    chunks, dup_dropped = _dedupe(chunks)
    report.update({"chunks": len(chunks), "low_value_dropped": low_dropped, "duplicates_dropped": dup_dropped})
    return chunks, report


def _assign_seq(chunks: List[Dict]) -> None:
    """seq = thứ tự toàn cục của chunk trong tài liệu (dùng để sắp xếp lại ngữ cảnh)."""
    for i, c in enumerate(chunks):
        c["seq"] = i


def chunk_text(
    text: str,
    size: int = 300,
    overlap: int = 50,
    section_id: Optional[str] = None,
    title: Optional[str] = None,
    clean: bool = True,
    min_words: Optional[int] = None,
    drop_low_value: bool = True,
    return_report: bool = False,
    strategy: str = "window",
):
    """
    Làm sạch rồi cắt 1 văn bản thành các chunk.
    strategy: "window"   -> cửa sổ ~size từ, overlap (mặc định, giữ hành vi cũ)
              "sentence" -> mỗi chunk 1 câu (cho truy hồi chính xác + expand_context)
    min_words=None -> tự chọn theo strategy (sentence: 4, window: 8).
    Mỗi chunk: id, section_id, title, text, pos, seq, word_count, has_formula, has_definition, importance.
    return_report=True -> trả (chunks, report) để đưa số liệu "đã loại bao nhiêu nhiễu" vào báo cáo.
    """
    chunks, report = _chunk_core(text, size, overlap, section_id, title, clean, min_words,
                                 drop_low_value, strategy)
    _assign_seq(chunks)
    return (chunks, report) if return_report else chunks


def chunk_sections(sections: List[Dict], size: int = 300, overlap: int = 50,
                   clean: bool = True, min_words: Optional[int] = None, drop_low_value: bool = True,
                   return_report: bool = False, strategy: str = "window"):
    """
    Cắt danh sách mục từ TV1. Mỗi mục: {"id","title","content"} (chấp nhận "text"/"body" thay "content").
    """
    all_chunks: List[Dict] = []
    total = Counter()
    for idx, sec in enumerate(sections or [], start=1):
        sid = str(sec.get("id", f"s{idx}"))
        content = sec.get("content") or sec.get("text") or sec.get("body") or ""
        chunks, rep = _chunk_core(content, size, overlap, sid, sec.get("title"), clean, min_words,
                                  drop_low_value, strategy)
        all_chunks.extend(chunks)
        for k, v in rep.items():
            if isinstance(v, (int, bool)):
                total[k] += int(v)
    all_chunks, dup = _dedupe(all_chunks)  # trùng lặp giữa các mục
    total["duplicates_dropped"] += dup
    total["chunks"] = len(all_chunks)
    _assign_seq(all_chunks)
    return (all_chunks, dict(total)) if return_report else all_chunks
