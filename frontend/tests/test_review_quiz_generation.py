from ai.tv1_parsing_quiz import review_quiz


def test_review_quiz_reuses_saved_diagnostic_mcq_and_masks_source_for_fill(
    monkeypatch,
):
    monkeypatch.setattr(review_quiz, "provider_for", lambda _: None)
    monkeypatch.setattr(
        review_quiz,
        "generate_diagnostic_quiz",
        lambda *args, **kwargs: {"quiz": []},
    )
    sections = [{
        "id": "SEC_01",
        "title": "Học máy",
        "pages": "1-2",
        "content": "Học máy sử dụng dữ liệu để dự đoán kết quả.",
        "quizzes": [{
            "question": "Học máy sử dụng gì để dự đoán kết quả?",
            "options": {
                "A": "Dữ liệu",
                "B": "Màu sắc",
                "C": "Âm thanh",
                "D": "Vận tốc",
            },
            "correct_answer": "A",
            "explanation": "Dữ liệu được nêu trực tiếp trong tài liệu.",
        }],
    }]

    questions = review_quiz.generate_review_questions(sections, 2)

    assert [question["type"] for question in questions] == [
        "multiple_choice", "fill_blank"
    ]
    assert questions[0]["correct_answer"] == "Dữ liệu"
    assert questions[0]["source_kind"] == "automatic"
    assert questions[1]["question"].count("____") == 1
    assert questions[1]["source"].startswith("Trang 1-2")
