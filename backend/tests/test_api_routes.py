from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.routes import assistant, checkout, parse, plan, review


def test_ai_workflow_routes_accept_the_documented_contract(monkeypatch):
    monkeypatch.setattr(
        parse,
        "parse_text",
        lambda title, text: {"document_title": title, "sections": [{"id": "SEC_01"}]},
    )
    monkeypatch.setattr(
        parse,
        "parse_document",
        lambda path: {"filename": "notes.pdf", "sections": [{"id": "SEC_01"}]},
    )
    monkeypatch.setattr(
        plan,
        "scan_draft",
        lambda assignment, draft: {"sections": [{"id": "SEC_01"}]},
    )
    monkeypatch.setattr(
        assistant,
        "ask_assistant",
        lambda question, sections, assignment_text=None: {
            "answer": "A short answer",
            "word_count": 3,
            "sections": sections,
        },
    )
    monkeypatch.setattr(
        checkout,
        "checkout_generate",
        lambda branch, **payload: {"branch": branch, "stage": "generate", "questions": []},
    )

    client = TestClient(app)
    assert client.post(
        "/api/v1/parse/text", json={"title": "Notes", "text": "Text"}
    ).json()["document_title"] == "Notes"
    assert client.post(
        "/api/v1/parse/document",
        files={"file": ("notes.pdf", b"pdf bytes", "application/pdf")},
    ).json()["filename"] == "notes.pdf"
    assert client.post(
        "/api/v1/plan/draft",
        json={"assignment_text": "Requirements", "draft_text": "Draft"},
    ).json()["sections"][0]["id"] == "SEC_01"
    assistant_response = client.post(
        "/api/v1/assistant/ask",
        json={"question": "Question", "sections": [{"id": "SEC_01"}]},
    ).json()
    assert assistant_response["word_count"] == 3
    assert client.post(
        "/api/v1/checkout",
        json={"branch": "A", "stage": "generate", "payload": {"n": 1}},
    ).json()["branch"] == "A"
    assert client.post(
        "/api/v1/checkout",
        json={"branch": "invalid", "stage": "generate", "payload": {}},
    ).status_code == 400


def test_review_routes_generate_document_grounded_questions_and_grade_locally(monkeypatch):
    question = {
        "id": "fill_SEC_01_01",
        "type": "fill_blank",
        "section_id": "SEC_01",
        "question": "Học máy ____.",
        "accepted_answers": ["tự động"],
        "source": "Trang 1 · Học máy",
        "source_kind": "automatic",
    }
    monkeypatch.setattr(
        review,
        "generate_review_questions",
        lambda sections, count: [question],
    )
    client = TestClient(app)
    generated = client.post(
        "/api/v1/review/generate",
        json={"sections": [{"id": "SEC_01", "content": "Học máy tự động."}], "count": 1},
    ).json()

    assert generated == {
        "questions": [question],
        "automatic_fallback": True,
    }
    assert client.post(
        "/api/v1/review/grade",
        json={"question": question, "answer": "  TỰ   ĐỘNG "},
    ).json() == {"correct": True}


def test_plan_date_validation_and_shared_schedule_builder_endpoint():
    client = TestClient(app)
    validated = client.post(
        "/api/v1/schedule/validate-dates",
        json={
            "start_date": "2026-11-21",
            "deadline_at": "2026-11-21T23:59:00",
            "now": "2026-11-14T12:00:00",
        },
    )
    assert validated.status_code == 200
    assert validated.json()["start_date"] == "2026-11-21"

    invalid = client.post(
        "/api/v1/schedule/validate-dates",
        json={
            "start_date": "2026-11-13",
            "deadline_at": "2026-11-21T23:59:00",
            "now": "2026-11-14T12:00:00",
        },
    )
    assert invalid.status_code == 400
    assert "không được ở quá khứ" in invalid.json()["detail"]

    result = client.post(
        "/api/v1/schedule/build-plan",
        json={
            "sections": [{"id": "s1", "title": "Bài học", "duration": 30}],
            "target_tier": "tier_1",
            "daily_minutes": 60,
            "start_date": "2026-11-21",
            "deadline_at": "2026-11-23T23:59:00",
            "now": "2026-11-14T12:00:00",
        },
    )
    assert result.status_code == 200
    assert result.json()[0]["scheduled_date"] == "2026-11-21"
