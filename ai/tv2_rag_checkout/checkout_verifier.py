"""
checkout_verifier.py - AI Verification Check-out cuối ngày (điều phối).

Nhánh A (Học bài)     : sinh câu hỏi nghiệm thu từ các mục đã học -> chấm câu trả lời.
Nhánh B (Chạy deadline): sinh 1 câu hỏi xoáy Verbal Check vào bài vừa nộp -> chấm câu trả lời.

Điểm vào duy nhất cho TV3:  run_checkout(branch, stage, **kwargs)
"""
from typing import Dict, List

from ._llm import ask_json
from .chunking import tokenize
from .verbal_check import (HEURISTIC_MAX_SCORE, PASS_SCORE, generate_verbal_question,
                           grade_verbal_answer)

_SYSTEM = "Bạn là giảng viên chấm bài nghiêm túc, công bằng. Chỉ trả về JSON hợp lệ."


# ---------------- NHÁNH A ----------------
def generate_checkout_questions(sections: List[Dict], n: int = 3) -> List[Dict]:
    """Sinh n câu hỏi nghiệm thu từ các mục sinh viên vừa học trong ngày."""
    sections = sections or []
    if not sections:
        return []
    material = "\n\n".join(
        f"[{s.get('id', i)}] {s.get('title', '')}: {(s.get('content') or '')[:1200]}"
        for i, s in enumerate(sections, 1)
    )
    prompt = (
        f"TÀI LIỆU SINH VIÊN VỪA HỌC:\n{material}\n\n"
        f"Đặt {n} câu hỏi ngắn kiểm tra mức hiểu (không hỏi học thuộc lòng), kèm đáp án chuẩn ngắn gọn "
        "chỉ dựa trên tài liệu.\n"
        'Trả về JSON: {"questions": [{"question": "...", "reference_answer": "...", "section_id": "..."}]}'
    )
    data = ask_json(prompt, system=_SYSTEM, temperature=0.3, max_tokens=700)
    questions = []
    if isinstance(data, dict) and isinstance(data.get("questions"), list):
        for i, q in enumerate(data["questions"][:n], 1):
            if isinstance(q, dict) and q.get("question") and q.get("reference_answer"):
                questions.append({"id": f"q{i}", "question": str(q["question"]),
                                  "reference_answer": str(q["reference_answer"]),
                                  "section_id": q.get("section_id")})
    if questions:
        return questions

    # Fallback: mỗi mục 1 câu hỏi mẫu, đáp án = ~60 từ đầu của mục
    for i, s in enumerate(sections[:n], 1):
        questions.append({
            "id": f"q{i}",
            "question": f"Hãy giải thích ngắn gọn nội dung chính của mục «{s.get('title', s.get('id'))}».",
            "reference_answer": " ".join((s.get("content") or "").split()[:60]),
            "section_id": s.get("id"),
        })
    return questions


def public_questions(questions: List[Dict]) -> List[Dict]:
    """Bản câu hỏi AN TOÀN để gửi xuống client: bỏ đáp án chuẩn (server giữ lại để chấm)."""
    return [{k: v for k, v in q.items() if k != "reference_answer"} for q in questions or []]


def grade_branch_a(question: str, reference_answer: str, student_answer: str) -> Dict:
    """Chấm 1 câu trả lời Nhánh A -> {"score","passed","feedback","flags"}"""
    answer = (student_answer or "").strip()
    if not answer:
        return {"score": 0, "passed": False, "feedback": "Bạn chưa nhập câu trả lời.", "flags": ["empty"]}

    prompt = (
        f"CÂU HỎI: {question}\nĐÁP ÁN CHUẨN: {reference_answer}\nCÂU TRẢ LỜI SINH VIÊN: {answer}\n\n"
        "Chấm 0-10 theo mức đúng và đủ ý so với đáp án chuẩn (diễn đạt khác vẫn đúng ý thì được điểm). "
        'Trả về JSON: {"score": số, "feedback": "nhận xét 1-2 câu, nêu ý còn thiếu"}'
    )
    data = ask_json(prompt, system=_SYSTEM, temperature=0.1, max_tokens=250)
    flags: List[str] = []
    if isinstance(data, dict) and isinstance(data.get("score"), (int, float)):
        score = max(0.0, min(10.0, float(data["score"])))
        feedback = str(data.get("feedback", "")).strip()
    else:  # dự phòng: độ bao phủ từ khóa của đáp án chuẩn, giới hạn điểm và gắn cờ xem lại
        ref, ans = set(tokenize(reference_answer)), set(tokenize(answer))
        score = min(HEURISTIC_MAX_SCORE, 10 * len(ref & ans) / max(1, len(ref)) * 1.3)
        feedback = "Chấm tạm bằng độ khớp từ khóa (LLM không khả dụng), cần giảng viên xem lại."
        flags = ["heuristic_grading", "needs_review"]
    return {"score": round(score, 1), "passed": score >= PASS_SCORE, "feedback": feedback, "flags": flags}


def grade_branch_a_batch(items: List[Dict]) -> Dict:
    """items: [{"question","reference_answer","student_answer"}] -> điểm trung bình + chi tiết."""
    results = [grade_branch_a(i.get("question", ""), i.get("reference_answer", ""),
                              i.get("student_answer", "")) for i in items or []]
    if not results:
        return {"score": 0, "passed": False, "feedback": "Không có câu trả lời để chấm.",
                "flags": [], "details": []}
    avg = sum(r["score"] for r in results) / len(results)
    flags = sorted({f for r in results for f in r.get("flags", [])})
    return {"score": round(avg, 1), "passed": avg >= PASS_SCORE,
            "feedback": f"Đạt {sum(r['passed'] for r in results)}/{len(results)} câu.",
            "flags": flags, "details": results}


# ---------------- ĐIỀU PHỐI ----------------
def run_checkout(branch: str, stage: str, **kwargs) -> Dict:
    """
    branch: "A" | "B"        stage: "generate" | "grade"

    A + generate: sections=[...], n=3, for_client=False     -> {"questions": [...]}
    A + grade   : items=[{question, reference_answer, student_answer}]  (hoặc 1 câu đơn lẻ)
    B + generate: submission_text, assignment_text=None, for_client=False -> {"question","target_excerpt",...}
    B + grade   : question, target_excerpt, student_answer, submission_text, expected_points

    for_client=True: bỏ đáp án chuẩn (A) / expected_points (B) khỏi kết quả để gửi thẳng xuống client.
    Server phải giữ bản đầy đủ (for_client=False) để gửi lại ở bước grade.

    Kết quả luôn có thêm "branch" và "stage"; bước grade luôn có "score","passed","feedback".
    """
    branch, stage = str(branch).upper().strip(), str(stage).lower().strip()
    if branch not in ("A", "B") or stage not in ("generate", "grade"):
        return {"branch": branch, "stage": stage, "error": "branch phải là A/B và stage là generate/grade."}
    for_client = bool(kwargs.get("for_client", False))

    if branch == "A" and stage == "generate":
        questions = generate_checkout_questions(kwargs.get("sections", []), kwargs.get("n", 3))
        out = {"questions": public_questions(questions) if for_client else questions}
    elif branch == "A":
        if "items" in kwargs:
            out = grade_branch_a_batch(kwargs["items"])
        else:
            out = grade_branch_a(kwargs.get("question", ""), kwargs.get("reference_answer", ""),
                                 kwargs.get("student_answer", ""))
    elif stage == "generate":
        out = generate_verbal_question(kwargs.get("submission_text", ""), kwargs.get("assignment_text"))
        if for_client:
            out = {k: v for k, v in out.items() if k != "expected_points"}
    else:
        out = grade_verbal_answer(kwargs.get("question", ""), kwargs.get("target_excerpt", ""),
                                  kwargs.get("student_answer", ""), kwargs.get("submission_text", ""),
                                  kwargs.get("expected_points"))
    return {"branch": branch, "stage": stage, **out}
