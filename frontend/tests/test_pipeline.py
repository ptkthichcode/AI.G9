import importlib
import datetime

from ai.tv1_parsing_quiz import roadmap
from core import pipeline
from ai.tv2_rag_checkout import checkout_verifier, rag_assistant
from core.adapters import (
    branch_to_wire,
    difficulty_to_canonical,
    difficulty_to_display,
    input_state_to_wire,
    normalize_quiz,
    to_backend_quiz_items,
    to_backend_sections,
)
from frontend.feasibility_logic import calculate_feasibility
from frontend.schedule_logic import build_schedule


def test_ai2_modules_import_with_shared_llm_adapter():
    for module_name in (
        "ai.tv2_rag_checkout.guardrail",
        "ai.tv2_rag_checkout.rag_assistant",
        "ai.tv2_rag_checkout.checkout_verifier",
        "ai.tv2_rag_checkout.verbal_check",
    ):
        assert importlib.import_module(module_name)


def test_ai2_llm_adapter_routes_default_provider_to_ai2(monkeypatch):
    from ai.tv2_rag_checkout import _llm

    calls = []
    monkeypatch.setattr(_llm, "provider_for", lambda module: "openai" if module == "ai2" else None)
    monkeypatch.setattr(_llm, "_ask_llm", lambda *args, **kwargs: calls.append(kwargs) or "ok")
    assert _llm.ask_llm("prompt") == "ok"
    assert calls[-1]["provider"] == "openai"


def test_document_from_text_builds_read_document_shape():
    result = roadmap.document_from_text("notes.md", "Alpha beta.\n\nGamma delta.")
    assert set(result) == {
        "filename", "ext", "text", "pages", "page_count", "pages_estimated", "word_count"
    }
    assert result["filename"] == "notes.md"
    assert result["pages_estimated"] is True
    assert result["page_count"] == 1


def test_build_roadmap_normalizes_sections_quizzes_and_explicit_provider(monkeypatch):
    calls = []

    def fake_map(text, page_count, provider):
        calls.append(("map", provider, page_count))
        return {
            "sections": [{
                "id": "SEC_01", "title": "Khái niệm", "pages": "0-5",
                "difficulty": "UNKNOWN", "minutes": "12", "key_points": ["Ý một"],
            }]
        }

    def fake_quiz(text, knowledge_map, num_questions, provider):
        calls.append(("quiz", provider, num_questions))
        return {"quiz": [{
            "section_id": "SEC_01", "question": "Câu hỏi?",
            "options": {"A": "Đúng", "B": "Sai", "C": "Sai nữa", "D": "Khác"},
            "correct_answer": "D", "explanation": "Giải thích",
        }]}

    monkeypatch.setattr(roadmap, "generate_knowledge_map", fake_map)
    monkeypatch.setattr(roadmap, "generate_diagnostic_quiz", fake_quiz)
    document = roadmap.document_from_text(
        "tài liệu.txt",
        " ".join(f"word{i}" for i in range(250))
        + "\n"
        + " ".join(f"word{i}" for i in range(250, 500))
        + "\n"
        + " ".join(f"word{i}" for i in range(500, 750)),
    )
    result = roadmap.build_roadmap(document, provider="openai")

    section = result["sections"][0]
    assert result["source"] == "llm"
    assert section["pages"] == "1-2"
    assert section["difficulty"] == "MEDIUM"
    assert section["minutes"] == 12
    assert section["passed"] is False
    assert len(section["key_points"]) >= 3
    assert section["quiz"][0]["correct_answer"] == "D"
    assert len(section["quiz"][0]["options"]) == 4
    assert calls == [("map", "openai", 2), ("quiz", "openai", 1)]


def test_empty_llm_roadmap_uses_three_way_page_fallback(monkeypatch):
    monkeypatch.setattr(roadmap, "generate_knowledge_map", lambda *args, **kwargs: {"sections": []})
    document = roadmap.document_from_text(
        "text.txt",
        "\n".join(f"line {i} " + "word " * 400 for i in range(3)),
    )
    result = roadmap.build_roadmap(document)
    assert result["source"] == "fallback"
    assert len(result["sections"]) == 3
    assert result["sections"][0]["title"].startswith("Phần 1 (trang")
    assert all(not section["quiz"] for section in result["sections"])


def test_roadmap_adds_grounded_fallback_quiz_when_quiz_llm_is_empty(monkeypatch):
    monkeypatch.setattr(
        roadmap,
        "generate_knowledge_map",
        lambda *args, **kwargs: {
            "sections": [{
                "id": "SEC_01",
                "title": "Khái niệm",
                "pages": "1",
                "difficulty": "EASY",
                "minutes": 10,
                "key_points": ["Máy học học mẫu từ dữ liệu."],
            }]
        },
    )
    monkeypatch.setattr(
        roadmap,
        "generate_diagnostic_quiz",
        lambda *args, **kwargs: {"quiz": []},
    )

    result = roadmap.build_roadmap(
        roadmap.document_from_text("notes.txt", "Máy học học mẫu từ dữ liệu.")
    )

    quiz = result["sections"][0]["quiz"][0]
    assert quiz["source_kind"] == "automatic"
    assert quiz["correct_answer"] == "A"
    assert quiz["options"]["A"] == "Máy học học mẫu từ dữ liệu."


def test_draft_plan_maps_completed_requirements_without_fake_rows(monkeypatch):
    monkeypatch.setattr(
        roadmap,
        "scan_draft_progress",
        lambda *args, **kwargs: {
            "draft_analysis": [{
                "id": "REQ_01", "title": "Yêu cầu đầu", "difficulty": "HARD",
                "minutes": 30, "is_completed": True, "feedback": "Đã làm",
            }]
        },
    )
    result = roadmap.build_draft_plan("assignment", "draft", provider="openai")
    assert result["source"] == "llm"
    assert result["sections"] == [{
        "id": "REQ_01", "title": "Yêu cầu đầu", "pages": "Yêu cầu",
        "difficulty": "HARD", "minutes": 30, "passed": True,
        "feedback": "Đã làm", "content": "", "quiz": [],
    }]

    monkeypatch.setattr(roadmap, "scan_draft_progress", lambda *args, **kwargs: {"draft_analysis": []})
    empty = roadmap.build_draft_plan("assignment", "draft")
    assert empty["source"] == "fallback"
    assert empty["sections"] == []
    assert empty["message"]


def test_core_pipeline_and_frontend_data_contracts(monkeypatch):
    monkeypatch.setattr(
        roadmap,
        "generate_knowledge_map",
        lambda text, page_count, provider: {
            "sections": [{
                "id": "SEC_01", "title": "Định nghĩa", "pages": "1",
                "difficulty": "EASY", "minutes": 20, "key_points": ["Khái niệm"],
            }]
        },
    )
    monkeypatch.setattr(roadmap, "generate_diagnostic_quiz", lambda *args, **kwargs: {"quiz": []})
    parsed = pipeline.parse_text("Bài học", "Định nghĩa khái niệm và công thức là nội dung trọng tâm.")
    assert parsed["sections"][0]["id"] == "SEC_01"
    sections = [
        {
            **parsed["sections"][0],
            "duration": parsed["sections"][0]["minutes"],
            "deducted": parsed["sections"][0]["passed"],
        }
    ]
    feasibility = calculate_feasibility(
        sections,
        deadline_at=datetime.datetime.now() + datetime.timedelta(hours=23),
        daily_minutes=90,
    )
    schedule = build_schedule(sections, feasibility["default_selected_tier"], 90)
    assert schedule[0]["section_id"] == sections[0]["id"]

    monkeypatch.setattr(
        rag_assistant,
        "ask_llm",
        lambda *args, **kwargs: "Định nghĩa mô tả khái niệm và thuộc tính cốt lõi.",
    )
    assistant = pipeline.ask_assistant("Định nghĩa là gì?", parsed["sections"])
    assert assistant["source_pages"] == "1"
    assert assistant["found"] is True

    def fake_checkout_json(prompt, **kwargs):
        if "Đặt 1 câu hỏi ngắn" in prompt:
            return {"questions": [{
                "question": "Hãy giải thích định nghĩa.",
                "reference_answer": "Mô tả khái niệm.",
                "section_id": "SEC_01",
            }]}
        return {"score": 8, "feedback": "Nêu đúng ý chính."}

    monkeypatch.setattr(checkout_verifier, "ask_json", fake_checkout_json)
    generated = pipeline.checkout_generate("A", sections=parsed["sections"], n=1)
    assert generated["questions"][0]["section_id"] == "SEC_01"
    checkout = pipeline.checkout_grade(
        "A",
        question=generated["questions"][0]["question"],
        reference_answer=generated["questions"][0]["reference_answer"],
        student_answer="Mô tả khái niệm và đặc điểm.",
    )
    assert checkout["passed"] is True
    assert schedule[0]["plan_minutes"] > 0


def test_adapters_map_difficulty_and_legacy_backend_shape():
    assert difficulty_to_display("EASY") == "Dễ"
    assert difficulty_to_display("Khó") == "Khó"
    assert difficulty_to_canonical("Trung bình") == "MEDIUM"
    assert to_backend_sections([{
        "title": "Mục", "pages": "2-4", "difficulty": "HARD", "minutes": 30
    }]) == [{
        "section_name": "Mục",
        "page_count": 3,
        "difficulty": "Khó",
        "estimated_minutes": 30,
    }]
    assert to_backend_quiz_items([{
        "question": "Câu hỏi?",
        "options": {"A": "Một", "B": "Hai", "C": "Ba", "D": "Bốn"},
        "correct_answer": "C",
    }]) == [{
        "question_text": "Câu hỏi?",
        "options": ["Một", "Hai", "Ba", "Bốn"],
        "correct_answer": "Ba",
    }]
    assert branch_to_wire("deadline") == "BRANCH_B_DEADLINE"
    assert input_state_to_wire("STATE_2_CONTINUE") == "STATE_2_CONTINUE"
    legacy_quiz = normalize_quiz({
        "question_text": "Câu hỏi cũ?",
        "options": ["A. Một", "B. Hai", "C. Ba"],
        "correct_answer": "Ba",
    })
    assert legacy_quiz["question"] == "Câu hỏi cũ?"
    assert legacy_quiz["options"] == {"A": "Một", "B": "Hai", "C": "Ba"}
    assert legacy_quiz["correct_answer"] == "C"


def test_backend_uses_shared_minute_feasibility_and_schedule():
    from backend.app.schemas import DocumentSection
    from backend.app.services.feasibility_scheduler import evaluate_feasibility
    from backend.app.services.matrix_4x3 import generate_matrix_schedule

    section = DocumentSection(
        section_name="Mục khó",
        page_count=3,
        difficulty="Khó",
        estimated_minutes=30,
    )
    feasibility = evaluate_feasibility([section], 0.5, 1)
    assert feasibility.is_tier_1_locked is False
    assert feasibility.is_tier_1_locked is False

    schedule = generate_matrix_schedule([section], days_left=2)
    tasks = [task for day in schedule for task in day.tasks]
    assert sum(task.duration_minutes for task in tasks) == 30
    assert max(task.duration_minutes for task in tasks) <= 25


def test_backend_routes_register_without_creating_mongo_client():
    from backend.app.db import database
    from backend.app.main import app

    paths = set(app.openapi()["paths"])
    assert "/api/v1/parse/text" in paths
    assert "/api/v1/parse/document" in paths
    assert "/api/v1/assistant/ask" in paths
    assert "/api/v1/plan/draft" in paths
    assert "/api/v1/checkout" in paths
    assert "/api/v1/schedule/generate" in paths
    assert database._client is None


def test_compact_text_for_llm_preserves_short_text_and_compacts_long_pages():
    from core.text import compact_text_for_llm

    short = "Nội dung ngắn."
    assert compact_text_for_llm(short, max_chars=100) == short

    pages = [
        {"page": idx, "text": f"Chủ đề trang {idx}. " + ("nội dung " * 80)}
        for idx in range(1, 21)
    ]
    full_text = "\n\n".join(page["text"] for page in pages)
    compacted = compact_text_for_llm(full_text, pages=pages, max_chars=2500)
    assert len(compacted) <= 2500
    assert "[Trang 1]" in compacted
    assert "[Trang 20]" in compacted

    unpaged = compact_text_for_llm(full_text, pages=None, max_chars=1200)
    assert len(unpaged) <= 1200
    assert "..." in unpaged
