from ai.tv1_parsing_quiz import section_translator
from frontend import reader_logic


def test_language_detection_and_translation_eligibility():
    assert reader_logic.looks_vietnamese("Đây là một đoạn tiếng Việt có dấu.")
    assert not reader_logic.looks_vietnamese(
        "This is an English paragraph about machine learning."
    )
    assert reader_logic.looks_vietnamese(
        "Mô hình machine learning dùng dữ liệu để dự đoán kết quả."
    )
    section = {"content": "This is an English section about data."}
    assert reader_logic.can_translate(section, "lesson.pdf")
    assert not reader_logic.can_translate({"content": "Đây là tiếng Việt."}, "lesson.pdf")
    assert not reader_logic.can_translate(section, "script.py")
    assert not reader_logic.can_translate({"content": ""}, "lesson.pdf")


def test_translation_splits_paragraphs_and_joins_in_order(monkeypatch):
    calls = []

    def fake_call(**kwargs):
        calls.append(kwargs["prompt"])
        return '{"translation": "T' + str(len(calls)) + '"}'

    monkeypatch.setattr(section_translator, "provider_for", lambda _: "mock")
    monkeypatch.setattr(section_translator, "call_llm_json", fake_call)
    text = "Đoạn một.\n\nĐoạn hai.\n" + ("English content. " * 250)

    result = section_translator.translate_text(text)

    assert "translation" in result
    assert result["translation"] == "".join(f"T{i}" for i in range(1, len(calls) + 1))
    assert len(calls) >= 2
    assert all(len(prompt) <= section_translator.MAX_CHUNK_LENGTH for prompt in calls)


def test_translation_returns_no_partial_result_when_one_chunk_fails(monkeypatch):
    calls = 0

    def fake_call(**kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("provider failed")
        return '{"translation": "partial"}'

    monkeypatch.setattr(section_translator, "provider_for", lambda _: "mock")
    monkeypatch.setattr(section_translator, "call_llm_json", fake_call)

    result = section_translator.translate_text("First paragraph.\n\n" + ("Second. " * 500))

    assert "error" in result
    assert "translation" not in result
