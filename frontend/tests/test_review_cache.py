from frontend import review_cache


def _sections(content="English source"):
    return [{
        "id": "SEC_01",
        "title": "Section",
        "content": content,
        "deducted": False,
        "diagnostic_result": {"correct": False},
        "quiz": {"question": "Known?", "correct_answer": "A"},
    }]


def setup_function():
    review_cache._CACHE.clear()


def test_cache_hit_and_state_fields_do_not_change_key():
    sections = _sections()
    questions = [{"id": f"q{i}"} for i in range(10)]
    review_cache.put_review_questions(sections, questions)

    sections[0]["deducted"] = True
    sections[0]["diagnostic_result"] = {"correct": True}
    assert review_cache.get_review_questions(sections, 5) == questions[:5]


def test_cache_misses_when_source_changes_and_does_not_store_fallback_or_empty():
    sections = _sections()
    review_cache.put_review_questions(sections, [{"id": "fallback"}], automatic_fallback=True)
    assert review_cache.get_review_questions(sections, 1) is None
    review_cache.put_review_questions(sections, [], warning=None)
    assert review_cache.get_review_questions(sections, 1) is None
    review_cache.put_review_questions(sections, [{"id": "q"}])
    assert review_cache.get_review_questions(_sections("Changed"), 1) is None
