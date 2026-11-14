import datetime

from backend.app.schemas import DocumentSection
from backend.app.services.matrix_4x3 import generate_matrix_schedule


def test_legacy_backend_schedule_uses_core_review_builder_and_excludes_deducted_work(
    monkeypatch,
):
    fixed_now = datetime.datetime(2026, 11, 14, 12, 0)
    monkeypatch.setattr(
        "backend.app.services.matrix_4x3.current_study_datetime",
        lambda: fixed_now,
    )

    schedule = generate_matrix_schedule(
        [
            DocumentSection(
                section_name="Kiến thức đã biết",
                page_count=1,
                difficulty="Dễ",
                estimated_minutes=30,
                deducted=True,
                content="Nội dung đã khấu trừ.",
            ),
            DocumentSection(
                section_name="Nội dung cần học",
                page_count=2,
                difficulty="Khó",
                estimated_minutes=15,
                content="Nội dung cần học.",
            ),
        ],
        days_left=3,
    )

    study_tasks = [
        task for day in schedule for task in day.tasks
        if task.task_type == "study"
    ]
    review_tasks = [
        task for day in schedule for task in day.tasks
        if task.task_type == "review"
    ]
    assert [task.task_name for task in study_tasks] == ["Nội dung cần học"]
    assert len(review_tasks) == 2
