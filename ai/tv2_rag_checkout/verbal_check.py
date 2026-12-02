"""
verbal_check.py - Verbal Check (hỏi xoáy) chống sao chép từ ChatGPT ở Nhánh B.

Ý tưởng: người tự làm bài nhớ được vì sao viết một chi tiết cụ thể;
người copy thì khó giải thích. Ta chọn 1 chi tiết CỤ THỂ trong bài nộp để hỏi.
"""
import re
from difflib import SequenceMatcher
from typing import Dict, Optional

from ._llm import ask_json
from .chunking import normalize, tokenize

PASS_SCORE = 6              # thang 0-10; >= 6 là đạt
HEURISTIC_MAX_SCORE = 5.0   # chấm dự phòng bằng từ khóa (không có LLM) không bao giờ đủ điểm đạt

_SYSTEM = (
    "Bạn là giảng viên kiểm tra xem sinh viên có THỰC SỰ hiểu bài mình nộp hay chỉ sao chép "
    "từ công cụ AI. Chỉ trả về JSON hợp lệ, không thêm chữ nào khác."
)

# Dòng "giống code": từ khóa đầu dòng, kết thúc bằng `);` / `{` / `}`, hoặc toán tử đặc trưng
_CODE_LINE_RE = re.compile(
    r"^\s*(def |class |for .*:|while .*:|if .*:|elif |else:|return\b|import |from \w+ import |#include|"
    r"SELECT |INSERT |UPDATE |public |private |function |const |let |var )"
    r"|\)\s*;\s*$|\{\s*$|^\s*\}|=>|==|!="
)


def _looks_like_code(text: str) -> bool:
    """Coi là code khi có khối ``` hoặc tỉ lệ dòng giống code đủ lớn (không nhầm văn xuôi có ; hay 'for')."""
    if "```" in text:
        return True
    lines = [l for l in text.splitlines() if l.strip()]
    if not lines:
        return False
    code_lines = sum(1 for l in lines if _CODE_LINE_RE.search(l))
    return code_lines >= 1 and code_lines / len(lines) >= 0.25


def _fallback_excerpt(submission: str) -> str:
    """Không có LLM: chọn câu/dòng giàu chi tiết nhất (độ dài vừa phải, có số/ký hiệu)."""
    candidates = [s.strip() for s in re.split(r"\n+|(?<=[.!?])\s+", submission) if len(s.split()) >= 4]
    if not candidates:
        return submission.strip()[:200]

    def score(s: str) -> float:
        n = len(s.split())
        bonus = 3 * len(re.findall(r"\d", s)) + 2 * len(re.findall(r"[=()<>\[\]_%+*/]", s))
        return bonus - abs(n - 18) * 0.5
    return max(candidates, key=score)[:300]


def _fallback_question(excerpt: str, is_code: bool) -> str:
    if is_code:
        return (f"Hãy giải thích bằng lời của bạn đoạn sau hoạt động thế nào và vì sao "
                f"bạn chọn cách viết này thay vì cách khác: «{excerpt}»")
    return (f"Trong bài bạn viết có đoạn: «{excerpt}». Hãy giải thích bằng lời của bạn "
            f"vì sao bạn đưa ra ý này và nó dựa trên căn cứ nào?")


def generate_verbal_question(submission_text: str, assignment_text: Optional[str] = None) -> Dict:
    """
    Sinh 1 câu hỏi xoáy. Trả về:
    {"question", "target_excerpt", "expected_points", "source": "llm|fallback"}
    """
    submission_text = (submission_text or "").strip()
    if len(submission_text.split()) < 3:
        return {"question": "", "target_excerpt": "", "expected_points": [],
                "source": "error", "error": "Bài nộp quá ngắn để hỏi xoáy."}

    is_code = _looks_like_code(submission_text)
    prompt = (
        (f"ĐỀ BÀI:\n{assignment_text}\n\n" if assignment_text else "")
        + f"BÀI NỘP CỦA SINH VIÊN:\n{submission_text[:6000]}\n\n"
        "Nhiệm vụ: chọn ĐÚNG 1 chi tiết cụ thể trong bài nộp (một dòng code, một lựa chọn kỹ thuật, "
        "một con số, một lập luận) rồi đặt 1 câu hỏi 'tại sao' hoặc 'hoạt động thế nào' về nó.\n"
        "Yêu cầu: câu hỏi bám sát chi tiết đó, KHÔNG chung chung, người không tự làm khó trả lời, "
        "không quá 40 từ, tiếng Việt.\n"
        'Trả về JSON: {"question": "...", "target_excerpt": "trích NGUYÊN VĂN đoạn bị hỏi từ bài nộp", '
        '"expected_points": ["ý 1", "ý 2"]}'
    )
    data = ask_json(prompt, system=_SYSTEM, temperature=0.4, max_tokens=400)

    if isinstance(data, dict) and data.get("question") and data.get("target_excerpt"):
        excerpt = str(data["target_excerpt"]).strip()
        # Kiểm tra LLM không bịa: đoạn trích phải thật sự nằm trong bài nộp
        if excerpt and normalize(excerpt) in normalize(submission_text):
            points = data.get("expected_points") or []
            points = [str(p) for p in points] if isinstance(points, list) else []
            return {"question": str(data["question"]).strip(), "target_excerpt": excerpt,
                    "expected_points": points, "source": "llm"}

    excerpt = _fallback_excerpt(submission_text)
    return {"question": _fallback_question(excerpt, is_code), "target_excerpt": excerpt,
            "expected_points": [], "source": "fallback"}


def grade_verbal_answer(
    question: str,
    target_excerpt: str,
    student_answer: str,
    submission_text: str = "",
    expected_points: Optional[list] = None,
) -> Dict:
    """Chấm câu trả lời hỏi xoáy -> {"score","passed","feedback","flags"}"""
    answer = (student_answer or "").strip()
    flags = []
    if len(answer.split()) < 5:
        return {"score": 0, "passed": False, "flags": ["too_short"],
                "feedback": "Câu trả lời quá ngắn, chưa thể hiện bạn hiểu chi tiết này."}

    # Chỉ đọc lại nguyên văn đoạn đã nộp = chưa giải thích gì
    if SequenceMatcher(None, normalize(answer), normalize(target_excerpt)).ratio() > 0.85:
        flags.append("repeats_excerpt")

    prompt = (
        f"CÂU HỎI XOÁY: {question}\nĐOẠN BỊ HỎI: {target_excerpt}\n"
        + (f"Ý CẦN CÓ: {expected_points}\n" if expected_points else "")
        + f"CÂU TRẢ LỜI CỦA SINH VIÊN: {answer}\n\n"
        "Chấm 0-10 mức độ sinh viên thể hiện hiểu đúng và cụ thể chi tiết này. "
        "Trừ điểm nếu trả lời chung chung, lặp lại nguyên văn, hoặc sai bản chất.\n"
        'Trả về JSON: {"score": số, "feedback": "nhận xét 1-2 câu"}'
    )
    data = ask_json(prompt, system=_SYSTEM, temperature=0.1, max_tokens=250)

    if isinstance(data, dict) and isinstance(data.get("score"), (int, float)):
        score = max(0.0, min(10.0, float(data["score"])))
        feedback = str(data.get("feedback", "")).strip()
    else:
        # Dự phòng khi LLM lỗi: chỉ đo độ khớp từ khóa nên dễ bị lặp từ để qua mặt.
        # Vì vậy giới hạn điểm tối đa (không bao giờ đạt) và gắn cờ để giảng viên xem lại.
        ref = set(tokenize(target_excerpt + " " + " ".join(map(str, expected_points or []))))
        ans = set(tokenize(answer))
        overlap = len(ref & ans) / max(1, len(ref))
        score = min(HEURISTIC_MAX_SCORE, overlap * 8 + min(len(answer.split()), 40) / 20)
        feedback = "Chấm tạm bằng độ khớp từ khóa (LLM không khả dụng), cần giảng viên xem lại."
        flags += ["heuristic_grading", "needs_review"]

    if "repeats_excerpt" in flags:
        score = min(score, 4.0)
        feedback = (feedback + " Bạn mới đọc lại đoạn đã nộp, hãy giải thích bằng lời của mình.").strip()
    return {"score": round(score, 1), "passed": score >= PASS_SCORE, "feedback": feedback, "flags": flags}
