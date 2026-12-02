"""
rag_assistant.py - Trợ lý Tra cứu & Hướng dẫn tại chỗ (Màn hình 3).

Luồng: guardrail đầu vào (chặn giải hộ) -> chunking -> truy hồi top-k (TF-IDF) -> mở rộng ngữ cảnh
       -> LLM (prompt lookup HOẶC guide) -> guardrail đầu ra (code/đáp án/quá nhiều bước, <= 80 từ) -> JSON.
"""
import hashlib
import json
import math
from collections import Counter, OrderedDict
from typing import Dict, List, Optional

from ._llm import ask_llm
from .chunking import chunk_sections, chunk_text, count_words, tokenize
from .guardrail import (GUIDE_FALLBACK_MESSAGE, MAX_WORDS, NOT_FOUND_MESSAGE, check_request,
                        get_system_prompt, validate_answer)

MIN_COVERAGE = 0.3          # tối thiểu 30% (theo trọng số) từ khóa câu hỏi phải có trong ngữ cảnh
MIN_COVERAGE_ASSIGN = 0.12  # chế độ guide có kèm đề bài: truy hồi bằng cả đề nên ngưỡng thấp hơn

# Từ "hướng dẫn" chung chung, không mang nội dung học thuật -> bỏ khỏi truy vấn tìm kiếm
_GUIDE_NOISE = {
    "huong", "dan", "lam", "bai", "cach", "giai", "buoc", "goi", "chi", "tung", "de", "cau", "tap", "bt",
    "dau", "tien", "tiep", "theo", "xu", "ly", "thuc", "hien", "hoan", "thanh", "giup", "ho", "viet",
    "code", "sao", "neu", "sinh", "vien", "step", "how", "solve", "this", "assignment", "hint",
    "bat", "can",
}

# ---------------------------------------------------------------------
# Cache chunk theo tài liệu: không cắt/làm sạch lại cho mỗi câu hỏi
# ---------------------------------------------------------------------
_CHUNK_CACHE: "OrderedDict[str, List[Dict]]" = OrderedDict()
_CACHE_MAX = 32


def clear_chunk_cache() -> None:
    _CHUNK_CACHE.clear()


def _get_chunks(sections: Optional[List[Dict]], doc_text: Optional[str], strategy: str) -> List[Dict]:
    payload = (json.dumps(sections, ensure_ascii=False, sort_keys=True, default=str)
               if sections else (doc_text or ""))
    key = hashlib.md5(f"{strategy}|{bool(sections)}|{payload}".encode("utf-8")).hexdigest()
    if key in _CHUNK_CACHE:
        _CHUNK_CACHE.move_to_end(key)
        return _CHUNK_CACHE[key]
    chunks = (chunk_sections(sections, strategy=strategy) if sections
              else chunk_text(doc_text or "", strategy=strategy))
    _CHUNK_CACHE[key] = chunks
    if len(_CHUNK_CACHE) > _CACHE_MAX:
        _CHUNK_CACHE.popitem(last=False)
    return chunks


def _features(text: str) -> List[str]:
    toks = tokenize(text)
    return toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]  # thêm bigram cho tiếng Việt


def rank_chunks(question: str, chunks: List[Dict], top_k: int = 3) -> List[Dict]:
    """Xếp hạng chunk theo cosine TF-IDF. Mỗi kết quả kèm 'score' và 'coverage'."""
    if not chunks:
        return []
    docs = [Counter(_features(f"{c.get('title') or ''} {c.get('heading') or ''} {c['text']}")) for c in chunks]
    n = len(docs)
    df = Counter(f for d in docs for f in d)
    idf = {f: math.log((n + 1) / (df[f] + 1)) + 1 for f in df}

    q = Counter(_features(question))
    q_unigrams = {f for f in q if "_" not in f}
    if not q:
        return []
    q_vec = {f: tf * idf.get(f, 1.0) for f, tf in q.items()}
    q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0
    total_w = sum(idf.get(f, 1.0) for f in q_unigrams) or 1.0

    scored = []
    for chunk, d in zip(chunks, docs):
        d_vec = {f: tf * idf[f] for f, tf in d.items()}
        d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
        dot = sum(q_vec[f] * d_vec.get(f, 0.0) for f in q_vec)
        matched = sum(idf.get(f, 1.0) for f in q_unigrams if f in d)
        scored.append({**chunk, "score": dot / (q_norm * d_norm), "coverage": matched / total_w})
    scored.sort(key=lambda c: c["score"], reverse=True)
    return scored[:top_k]


def expand_context(top: List[Dict], chunks: List[Dict], window: int = 1, max_words: int = 250) -> List[Dict]:
    """Chunk là 1 câu nên ngắn: lấy thêm câu liền trước/sau (cùng mục) quanh các câu trúng."""
    if not top or "pos" not in top[0]:
        return top
    by_key = {(c.get("section_id"), c["pos"]): c for c in chunks if "pos" in c}
    picked = {c["id"]: c for c in top}
    total = sum(c["word_count"] for c in picked.values())
    for d in range(1, window + 1):
        for c in top:
            for step in (-d, d):
                n = by_key.get((c.get("section_id"), c["pos"] + step))
                if n and n["id"] not in picked and total + n["word_count"] <= max_words:
                    picked[n["id"]] = n
                    total += n["word_count"]
    return sorted(picked.values(), key=lambda c: c.get("seq", 0))


def _context_coverage(query: str, ctx: List[Dict]) -> float:
    q = set(tokenize(query))
    if not q:
        return 0.0
    have = set(tokenize(" ".join(f"{c.get('title') or ''} {c.get('heading') or ''} {c['text']}" for c in ctx)))
    return len(q & have) / len(q)


def _guide_query(question: str, assignment_text: Optional[str]):
    """Truy vấn cho chế độ guide: bỏ từ 'hướng dẫn' chung chung, thêm đề bài (nếu có) để tìm khái niệm liên quan."""
    toks = [t for t in tokenize(question) if t not in _GUIDE_NOISE and not t.isdigit()]
    extra = " ".join((assignment_text or "").split()[:120])
    return (" ".join(toks) + " " + extra).strip(), bool(extra)


def _result(answer: str, *, mode: str = "lookup", refused: bool = False, found: bool = True,
            reason: str = "none", source_section: Optional[str] = None,
            sources: Optional[List[str]] = None) -> Dict:
    return {
        "answer": answer,
        "word_count": count_words(answer),
        "mode": mode,             # lookup | guide  (TV4 có thể gắn nhãn "Tra cứu"/"Gợi ý hướng làm")
        "refused": refused,       # True: bị guardrail chặn (TV4 hiện khung cảnh báo)
        # reason: none | solve | injection | assignment_copy | output_blocked | not_found | guide_generic | empty
        "reason": reason,
        "found": found,           # False: tài liệu không có thông tin (guide_generic: trả gợi ý chung)
        "source_section": source_section,
        "sources": sources or [],
    }


def _shorten(answer: str, max_words: int) -> str:
    prompt = f"Rút gọn câu trả lời sau xuống dưới {max_words} từ, giữ ý chính và công thức:\n{answer}"
    return ask_llm(prompt, temperature=0.0, max_tokens=200)


def answer_lookup(
    question: str,
    sections: Optional[List[Dict]] = None,
    doc_text: Optional[str] = None,
    top_k: int = 3,
    max_words: int = MAX_WORDS,
    use_llm_guard: bool = False,
    assignment_text: Optional[str] = None,
    strategy: str = "sentence",
    context_window: int = 1,
    max_context_words: int = 250,
) -> Dict:
    """
    Hàm chính TV3 gọi trong route API.
    - question: câu hỏi của sinh viên;  sections: [{"id","title","content"}] từ TV1 | doc_text: văn bản thô
    - assignment_text: đề bài (nếu có) -> giúp nhận diện việc dán đề và tìm khái niệm liên quan khi hướng dẫn
    Kết quả có "mode": "lookup" (tra cứu) hoặc "guide" (gợi ý hướng làm, không giải hộ).
    """
    question = (question or "").strip()
    if not question:
        return _result("Vui lòng nhập câu hỏi.", found=False, reason="empty")

    verdict = check_request(question, use_llm=use_llm_guard, assignment_text=assignment_text)
    if verdict["blocked"]:
        return _result(verdict["message"], refused=True, reason=verdict["reason"])

    mode = verdict["mode"] or "lookup"
    guide = mode == "guide"

    def no_info() -> Dict:
        if guide:  # hướng dẫn vẫn có khung tiếp cận chung (cố định, không gọi LLM)
            return _result(GUIDE_FALLBACK_MESSAGE, mode=mode, found=False, reason="guide_generic")
        return _result(NOT_FOUND_MESSAGE, mode=mode, found=False, reason="not_found")

    if guide:
        query, has_assign = _guide_query(question, assignment_text)
        if not query:
            return no_info()
        min_cov = MIN_COVERAGE_ASSIGN if has_assign else MIN_COVERAGE
    else:
        query, min_cov = question, MIN_COVERAGE

    chunks = _get_chunks(sections, doc_text, strategy)
    top = rank_chunks(query, chunks, top_k)
    if not top:
        return no_info()
    ctx = expand_context(top, chunks, context_window, max_context_words)
    if max(top[0]["coverage"], _context_coverage(query, ctx)) < min_cov:
        return no_info()

    context = "\n".join(f"[Mục {c.get('section_id') or '-'}] {c['text']}" for c in ctx)
    if guide:
        prompt = (
            f"NGỮ CẢNH (từ tài liệu):\n{context}\n\n"
            + (f"ĐỀ BÀI:\n{assignment_text}\n\n" if assignment_text else "")
            + f"YÊU CẦU CỦA SINH VIÊN: {question}\n\n"
            f"Hãy gợi ý hướng làm (tối đa 3 gợi ý ngắn), chỉ ra khái niệm/công thức liên quan có trong ngữ cảnh, "
            f"kết thúc bằng 1 câu hỏi gợi mở. KHÔNG tính ra kết quả, KHÔNG viết code/đoạn văn hoàn chỉnh. "
            f"Tối đa {max_words} từ:"
        )
    else:
        prompt = f"NGỮ CẢNH:\n{context}\n\nCÂU HỎI: {question}\n\nTrả lời (tối đa {max_words} từ):"
    raw = ask_llm(prompt, system=get_system_prompt(mode), temperature=0.1, max_tokens=250)

    if not raw:  # LLM lỗi/timeout
        if guide:
            return no_info()
        raw = top[0]["text"]
    if NOT_FOUND_MESSAGE.lower() in raw.lower() and count_words(raw) <= 8:
        return no_info()

    guard = validate_answer(raw, max_words, mode)          # lớp 3: kiểm tra ĐẦU RA của LLM
    if "too_long" in guard["violations"]:
        guard = validate_answer(_shorten(raw, max_words) or raw, max_words, mode)
    if guard["blocked"]:                                   # LLM lỡ đưa lời giải/code/quá nhiều bước
        return _result(guard["answer"], mode=mode, refused=True, reason="output_blocked")
    return _result(guard["answer"], mode=mode, source_section=top[0].get("section_id"),
                   sources=[c["id"] for c in top])
