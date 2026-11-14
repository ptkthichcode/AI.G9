import datetime

from frontend import gateway


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


def test_gateway_uses_backend_http_for_text_assistant_and_checkout(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse({"ok": True})

    monkeypatch.setenv("BACKEND_URL", "http://localhost:8000/")
    monkeypatch.setattr(gateway.requests, "post", fake_post)

    assert gateway.parse_text("Title", "Text") == {"ok": True}
    assert gateway.ask_assistant("Question", [], None) == {"ok": True}
    assert gateway.checkout_generate("A", sections=[], n=1) == {"ok": True}

    assert [call[0] for call in calls] == [
        "http://localhost:8000/api/v1/parse/text",
        "http://localhost:8000/api/v1/assistant/ask",
        "http://localhost:8000/api/v1/checkout",
    ]
    assert calls[-1][1]["json"] == {
        "branch": "A",
        "stage": "generate",
        "payload": {"sections": [], "n": 1},
    }


def test_gateway_defaults_to_in_process_services(monkeypatch):
    monkeypatch.delenv("BACKEND_URL", raising=False)
    monkeypatch.setattr(gateway, "_parse_text", lambda title, text: {"title": title})

    assert gateway.parse_text("Local", "Text") == {"title": "Local"}


def test_review_gateway_uses_same_generation_and_grading_contract(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        payload = (
            {"questions": [], "automatic_fallback": True}
            if url.endswith("/review/generate")
            else {"correct": True}
        )
        return FakeResponse(payload)

    monkeypatch.setenv("BACKEND_URL", "http://localhost:8000")
    monkeypatch.setattr(gateway.requests, "post", fake_post)
    sections = [{"id": "SEC_01", "content": "Source"}]

    assert gateway.generate_review_questions(sections, 5) == {
        "questions": [], "automatic_fallback": True
    }
    assert gateway.grade_review({"type": "fill_blank"}, "answer") == {"correct": True}
    assert [call[0] for call in calls] == [
        "http://localhost:8000/api/v1/review/generate",
        "http://localhost:8000/api/v1/review/grade",
    ]


def test_plan_gateway_transmits_start_and_end_dates_over_http(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse([] if url.endswith("/build-plan") else {"start_date": "2026-11-21"})

    monkeypatch.setenv("BACKEND_URL", "http://localhost:8000")
    monkeypatch.setattr(gateway.requests, "post", fake_post)
    start = datetime.date(2026, 11, 21)
    deadline = datetime.datetime(2026, 11, 23, 23, 59)

    assert gateway.validate_plan_dates(start, deadline) == {"start_date": "2026-11-21"}
    assert gateway.build_plan_schedule(
        [{"id": "s1", "duration": 30}],
        "tier_1",
        60,
        start_date=start,
        deadline_at=deadline,
    ) == []
    assert calls[0][1]["json"]["start_date"] == "2026-11-21"
    assert calls[1][1]["json"]["start_date"] == "2026-11-21"
    assert calls[1][1]["json"]["deadline_at"] == "2026-11-23T23:59:00"
