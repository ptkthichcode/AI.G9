from frontend.reader_logic import (
    clamp_reader_index,
    default_reader_index,
    reader_label,
)


SECTIONS = [
    {"id": "SEC_01", "title": "Nền tảng", "pages": "Trang 1-3"},
    {"id": "SEC_02", "title": "Mô hình", "pages": "4-6"},
]


def test_default_reader_index_follows_regular_task_section():
    assert default_reader_index(SECTIONS, {"section_id": "SEC_02"}) == 1


def test_default_reader_index_falls_back_for_review_or_unknown_task():
    assert default_reader_index(SECTIONS, {"section_id": "REVIEW"}) == 0
    assert default_reader_index(SECTIONS, {}) == 0
    assert default_reader_index(SECTIONS, {"section_id": "missing"}) == 0


def test_reader_helpers_handle_empty_sections_and_out_of_range_indexes():
    assert default_reader_index([], {"section_id": "SEC_01"}) == 0
    assert clamp_reader_index(-2, 2) == 0
    assert clamp_reader_index(8, 2) == 1
    assert clamp_reader_index(8, 0) == 0


def test_reader_label_normalizes_existing_page_prefix():
    assert reader_label(SECTIONS[0], 0) == "Chặng 1 · trang 1-3 · Nền tảng"
    assert reader_label(SECTIONS[1], 1) == "Chặng 2 · trang 4-6 · Mô hình"
