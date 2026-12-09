"""Pure-Python orchestration for the TV1/TV2 services."""

from ai.tv1_parsing_quiz.file_reader import DocumentReadError, read_document
from ai.tv1_parsing_quiz.roadmap import build_draft_plan, build_roadmap, document_from_text
from ai.tv2_rag_checkout.checkout_verifier import run_checkout
from ai.tv2_rag_checkout.rag_assistant import answer_lookup


def parse_document(path):
    try:
        document_path = str(path)
        if document_path.lower().endswith((".csv", ".py", ".json")):
            from pathlib import Path

            source_path = Path(path)
            text = source_path.read_text(encoding="utf-8-sig")
            document = document_from_text(source_path.name, text)
        else:
            document = read_document(path)
        document["document_title"] = document.get("filename", "Tài liệu")
        return build_roadmap(document)
    except DocumentReadError as error:
        return {"error": str(error)}
    except Exception as error:
        return {"error": "Không thể đọc hoặc phân tích tài liệu."}


def parse_text(title, text):
    try:
        if not str(text or "").strip():
            return {"error": "Vui lòng nhập nội dung tài liệu trước."}
        document = document_from_text(title, text)
        document["document_title"] = str(title or "Tài liệu nhập trực tiếp")
        return build_roadmap(document)
    except Exception as error:
        return {"error": "Không thể phân tích nội dung tài liệu."}


def scan_draft(assignment_text, draft_text):
    try:
        if not str(assignment_text or "").strip():
            return {"error": "Vui lòng nhập đề bài trước."}
        result = build_draft_plan(assignment_text, draft_text)
        if not result.get("sections"):
            result["error"] = result.get("message") or "Chưa thể phân tích bản nháp."
        return result
    except Exception as error:
        return {"error": "Không thể phân tích đề bài và bản nháp."}


def ask_assistant(question, sections, assignment_text=None, history=None):
    try:
        result = answer_lookup(
            question,
            sections=sections or [],
            assignment_text=assignment_text,
            history=history,
        )
        result = dict(result or {})
        source_section = result.get("source_section")
        source = next(
            (
                section for section in sections or []
                if str(section.get("id")) == str(source_section)
            ),
            {},
        )
        result["source_pages"] = str(source.get("pages") or "")
        result.setdefault("word_count", len(str(result.get("answer", "")).split()))
        result.setdefault("mode", "lookup")
        result.setdefault("refused", False)
        result.setdefault("reason", "none")
        result.setdefault("found", False)
        result.setdefault("sources", [])
        return result
    except Exception:
        return {"error": "Trợ lý tạm thời chưa phản hồi, thử lại sau"}


def checkout_generate(branch, **kwargs):
    try:
        return run_checkout(branch, "generate", **kwargs)
    except Exception:
        return {"error": "Chưa thể tạo câu hỏi nghiệm thu lúc này. Vui lòng thử lại sau."}


def checkout_grade(branch, **kwargs):
    try:
        return run_checkout(branch, "grade", **kwargs)
    except Exception:
        return {"error": "Chưa thể chấm câu trả lời lúc này. Vui lòng thử lại sau."}


def verbal_generate(**kwargs):
    return checkout_generate("B", **kwargs)


def verbal_grade(**kwargs):
    return checkout_grade("B", **kwargs)
