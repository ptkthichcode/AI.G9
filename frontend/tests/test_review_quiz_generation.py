from ai.tv1_parsing_quiz import review_quiz


def test_review_quiz_excludes_saved_diagnostic_mcq_and_generates_unique_rounds(
    monkeypatch,
):
    monkeypatch.setattr(review_quiz, "provider_for", lambda _: None)
    monkeypatch.setattr(
        review_quiz,
        "generate_diagnostic_quiz",
        lambda *args, **kwargs: {
            "quiz": [
                {
                    "question": f"Câu ôn khác {index}?",
                    "options": {"A": "Đúng", "B": "Sai", "C": "Khác"},
                    "correct_answer": "A",
                    "section_id": "SEC_01",
                }
                for index in range(1, kwargs["num_questions"] + 1)
            ]
        },
    )
    sections = [{
        "id": "SEC_01",
        "title": "Học máy",
        "pages": "1-2",
        "content": (
            "Học máy sử dụng dữ liệu để dự đoán kết quả. "
            "Mô hình học từ dữ liệu và cải thiện dự đoán theo thời gian."
        ),
        "key_points": [
            "Học máy sử dụng dữ liệu.",
            "Mô hình cải thiện dự đoán theo thời gian.",
            "Dữ liệu giúp mô hình dự đoán kết quả.",
            "Mô hình học từ ví dụ.",
        ],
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

    questions = review_quiz.generate_review_questions(sections, 5)

    assert len(questions) == 5
    assert len({question["id"] for question in questions}) == 5
    assert all(
        question["question"] != sections[0]["quizzes"][0]["question"]
        for question in questions
    )
    assert sum(question["type"] == "multiple_choice" for question in questions) == 3
    assert sum(question["type"] == "fill_blank" for question in questions) == 2
    assert all(
        question["question"].count("____") == 1
        for question in questions
        if question["type"] == "fill_blank"
    )


def test_fallback_questions_are_filtered_across_rounds(monkeypatch):
    monkeypatch.setattr(review_quiz, "provider_for", lambda _: None)
    monkeypatch.setattr(
        review_quiz,
        "generate_diagnostic_quiz",
        lambda *args, **kwargs: {"quiz": []},
    )
    sections = [{
        "id": "SEC_01",
        "title": "Nền tảng",
        "pages": "1",
        "content": (
            "Thuật toán học từ dữ liệu để dự đoán kết quả. "
            "Thuật toán tối ưu tham số bằng cách giảm sai số."
        ),
        "key_points": [
            "Thuật toán học từ dữ liệu.",
            "Thuật toán dự đoán kết quả.",
            "Thuật toán tối ưu tham số.",
            "Thuật toán giảm sai số.",
            "Dữ liệu tạo ra mô hình.",
            "Mô hình đánh giá kết quả.",
        ],
        "quiz": {
            "question": "Thuật toán học từ gì?",
            "options": {"A": "Dữ liệu", "B": "Âm thanh", "C": "Màu sắc"},
            "correct_answer": "A",
        },
    }]

    questions = review_quiz.generate_review_questions(sections, 10)

    assert len({question["id"] for question in questions}) == len(questions)
    normalized = {
        review_quiz._normalize_question(question["question"])
        for question in questions
    }
    assert len(normalized) == len(questions)
    assert review_quiz._normalize_question(sections[0]["quiz"]["question"]) not in normalized
    assert questions.warning == "Tài liệu không đủ nội dung để tạo thêm câu khác nhau"
