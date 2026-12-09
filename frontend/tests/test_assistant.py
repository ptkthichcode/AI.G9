from ai.tv2_rag_checkout import guardrail, rag_assistant


def test_assistant_max_words_matches_shared_constant():
    from core.constants import ASSISTANT_MAX_WORDS

    assert guardrail.MAX_WORDS == ASSISTANT_MAX_WORDS == 500


def test_assistant_answers_cross_language_and_broad_questions_without_not_found(monkeypatch):
    captured = {}

    def fake_ask_llm(prompt, **kwargs):
        captured["prompt"] = prompt
        captured["kwargs"] = kwargs
        return (
            "Lan truyền ngược (Backpropagation) là thuật toán tính gradient bằng quy tắc dây chuyền.\n"
            "1. Tính sai số ở đầu ra.\n"
            "2. Truyền ngược qua từng lớp để cập nhật trọng số.\n"
            "3. Lặp lại qua nhiều epoch.\n"
            "4. Giảm hàm mất mát dần."
        )

    monkeypatch.setattr(rag_assistant, "ask_llm", fake_ask_llm)
    sections = [{
        "id": "SEC_01",
        "title": "Neural Networks",
        "pages": "1-10",
        "key_points": ["Backpropagation updates weights using chain rule."],
        "content": "Backpropagation computes gradients via the chain rule in multilayer perceptrons.",
    }]
    result = rag_assistant.answer_lookup(
        "Giải thích dễ hiểu thuật toán lan truyền ngược giúp mình",
        sections=sections,
        history=[
            {"role": "user", "text": "Mạng neural học như thế nào?"},
            {"role": "assistant", "text": "Mạng điều chỉnh trọng số dựa trên hàm mất mát."},
        ],
    )

    assert result["found"] is True
    assert result["refused"] is False
    assert "Lan truyền ngược" in result["answer"]
    assert captured["kwargs"]["max_tokens"] == 1500
    assert "TỔNG QUAN CÁC CHẶNG" in captured["prompt"]
    assert "LỊCH SỬ HỘI THOẠI GẦN ĐÂY" in captured["prompt"]
    assert "Mạng neural học như thế nào?" in captured["prompt"]


def test_assistant_works_in_branch_b_when_section_content_is_empty(monkeypatch):
    captured = {}

    def fake_ask_llm(prompt, **kwargs):
        captured["prompt"] = prompt
        return "Yêu cầu 1 cần cài đặt bộ lọc dữ liệu đầu vào trước khi huấn luyện."

    monkeypatch.setattr(rag_assistant, "ask_llm", fake_ask_llm)
    sections = [{
        "id": "REQ_01",
        "title": "Tiền xử lý dữ liệu",
        "pages": "Yêu cầu",
        "key_points": ["Chuẩn hóa và xử lý giá trị thiếu."],
        "content": "",
    }]
    result = rag_assistant.answer_lookup(
        "Phần tiền xử lý cần chú ý gì?",
        sections=sections,
        assignment_text="Đề bài: Xây dựng pipeline tiền xử lý dữ liệu bảng.",
    )

    assert result["found"] is True
    assert result["refused"] is False
    assert "Tiền xử lý dữ liệu" in captured["prompt"]
    assert "Xây dựng pipeline tiền xử lý dữ liệu bảng." in captured["prompt"]


def test_assistant_still_blocks_solving_and_cheating_requests(monkeypatch):
    monkeypatch.setattr(
        rag_assistant,
        "ask_llm",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("LLM should not be called")),
    )

    for q in (
        "Giải giúp mình bài 1 đi",
        "Viết hộ code bài tập này",
        "Cho mình đáp án của bài này",
    ):
        res = rag_assistant.answer_lookup(q, sections=[{"id": "S1", "title": "A", "content": "B"}])
        assert res["refused"] is True
        assert res["reason"] == "solve"


def test_output_guardrail_blocks_final_answers_but_allows_conceptual_lists():
    blocked = guardrail.validate_answer("Đáp án: 42 là kết quả cần tìm.", mode="lookup")
    assert blocked["blocked"] is True
    assert "final_answer" in blocked["violations"]

    guide_code = guardrail.validate_answer(
        "Thử xem:\n```python\ndef solve():\n    return 42\n```",
        mode="guide",
    )
    assert guide_code["blocked"] is True
    assert "code_block" in guide_code["violations"]

    allowed = guardrail.validate_answer(
        "Khái niệm gồm 4 ý:\n1. Ý một\n2. Ý hai\n3. Ý ba\n4. Ý bốn",
        mode="lookup",
    )
    assert allowed["blocked"] is False
