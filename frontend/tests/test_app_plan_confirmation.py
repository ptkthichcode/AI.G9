import datetime
import re

from streamlit.testing.v1 import AppTest

from core.schedule_logic import build_plan_schedule
from frontend import auth_db


def _app_test(
    step, deadline, schedule, plan_confirmed, dark_mode=False, start_date=None,
    diagnostic=False,
):
    sections = [{
        "id": "SEC_01",
        "title": "Học máy",
        "pages": "Trang 1-3",
        "duration": 30,
        "difficulty": "MEDIUM",
        "deducted": False,
        "content": "Học máy sử dụng dữ liệu để dự đoán kết quả.",
        "key_points": ["Học máy sử dụng dữ liệu."],
        "quiz": {},
        "quizzes": [],
    }]
    if diagnostic:
        sections[0]["quiz"] = {
            "question": "Học máy sử dụng gì?",
            "options": {"A": "Dữ liệu", "B": "May mắn", "C": "Không gì cả"},
            "correct_answer": "A",
            "explanation": "Mô hình học từ dữ liệu.",
        }
        sections[0]["quizzes"] = [sections[0]["quiz"]]
    app = AppTest.from_file("../app.py", default_timeout=30)
    state = app.session_state
    start_date = start_date or deadline.date()
    initial = {
        "current_user": {
            "id": 987654, "username": "plan-test",
            "full_name": "Plan test", "role": "student",
        },
        "dark_mode": dark_mode,
        "step": step,
        "sections": sections,
        "schedule": schedule,
        "plan_confirmed": plan_confirmed,
        "deadline_date": deadline.date(),
        "start_date": start_date,
        "start_date_ui": start_date,
        "deadline_time": deadline.time(),
        "deadline_date_ui": deadline.date(),
        "deadline_time_ui": deadline.time(),
        "daily_time_budget": 1.5,
        "daily_time_budget_minutes": 90,
        "budget_minutes_ui": 90,
        "target_tier": "TIER_1_FULL_30_MIN",
        "study_branch": "theory",
        "study_status": "continue",
        "study_status_selector": "Học tiếp",
        "study_branch_selector": "Nhánh A: học lý thuyết",
        "document_text": sections[0]["content"],
        "document_title": "Học máy",
        "document_title_input": "Học máy",
        "document_text_input": sections[0]["content"],
        "assignment_text": "",
        "assignment_text_input": "",
        "streak_days": 0,
        "streak_lit": False,
        "streak_last_credited_day": None,
        "simulated_overdue": False,
        "feasibility_gate": {},
        "timer_state": {
            "mode": "daily_budget",
            "status": "idle",
            "total_seconds": 5400,
            "remaining_seconds": 5400,
            "end_ts": None,
            "credited_seconds": 0,
        },
        "timer_mode_selector": "Theo quỹ ngày",
        "assistant_messages": [],
        "early_review_task_id": None,
    }
    for key, value in initial.items():
        state[key] = value
    app.run()
    return app


def test_all_steps_and_themes_render_before_future_start_date(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "future-start.db"))
    now = datetime.datetime.now().replace(second=0, microsecond=0)
    start_date = now.date() + datetime.timedelta(days=3)
    deadline = datetime.datetime.combine(
        start_date + datetime.timedelta(days=4), datetime.time(23, 59)
    )
    sections = [{
        "id": "SEC_01",
        "title": "Học máy",
        "pages": "Trang 1-3",
        "duration": 30,
        "difficulty": "MEDIUM",
        "deducted": False,
        "content": "Học máy sử dụng dữ liệu để dự đoán kết quả.",
        "key_points": ["Học máy sử dụng dữ liệu."],
    }]
    schedule = build_plan_schedule(
        sections, "tier_1", 90, deadline, start_date=start_date, now=now
    )
    for step in ("1_input", "2_feasibility", "3_workspace", "4_discipline"):
        for dark_mode in (False, True):
            app = _app_test(
                step,
                deadline,
                schedule,
                step != "1_input",
                dark_mode=dark_mode,
                start_date=start_date,
            )
            assert not app.exception, (step, dark_mode, app.exception)
            if step in {"3_workspace", "4_discipline"}:
                assert any(
                    "Kế hoạch bắt đầu từ ngày" in element.value
                    for element in app.markdown
                )
                assert not any(
                    button.label in {"Chấm công", "Xác nhận nghiệm thu"}
                    for button in app.button
                )


def test_unconfirmed_goal_shows_three_selectable_cards(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "plan-test.db"))
    deadline = datetime.datetime.now() + datetime.timedelta(days=4)

    app = _app_test("2_feasibility", deadline, [], False)

    assert not app.exception
    rendered = "\n".join(element.value for element in app.markdown)
    assert len(re.findall(r'<div class="asf-tier-card(?:\s|")', rendered)) == 3
    assert "Xác nhận mục tiêu" in [button.label for button in app.button]
    assert any(
        slider.label.startswith("Quỹ thời gian rảnh mỗi ngày")
        for slider in app.slider
    )
    app.slider[0].set_value(60).run()
    assert not app.exception
    assert app.session_state.daily_time_budget == 1


def test_daily_study_budget_selector_is_not_on_step_one(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "step-one-budget.db"))
    deadline = datetime.datetime.now() + datetime.timedelta(days=4)

    app = _app_test("1_input", deadline, [], False)

    assert not app.exception
    assert "Quỹ thời gian rảnh mỗi ngày" not in [
        slider.label for slider in app.slider
    ]


def test_daily_study_budget_can_be_changed_after_diagnostic(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "diagnostic-budget.db"))
    deadline = datetime.datetime.now() + datetime.timedelta(days=4)

    app = _app_test("2_feasibility", deadline, [], False)
    app.session_state.sections[0]["diagnostic_result"] = {"correct": True}
    app.run()

    assert not app.exception, app.exception
    budget_slider = next(
        slider for slider in app.slider
        if slider.label.startswith("Quỹ thời gian rảnh mỗi ngày")
    )
    assert budget_slider.max == 180
    budget_slider.set_value(180).run()

    assert not app.exception, app.exception
    assert app.session_state.daily_time_budget == 3
    assert app.session_state.daily_time_budget_minutes == 180


def test_stale_saved_date_widgets_are_clamped_to_today(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "stale-date.db"))
    now = datetime.datetime.now().replace(second=0, microsecond=0)
    deadline = now + datetime.timedelta(days=2)

    app = _app_test(
        "1_input",
        deadline,
        [],
        False,
        start_date=now.date() - datetime.timedelta(days=1),
    )

    assert not app.exception, app.exception


def test_diagnostic_questions_render_in_one_submission_form(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "diagnostic-form.db"))
    deadline = datetime.datetime.now() + datetime.timedelta(days=4)

    app = _app_test(
        "1_input", deadline, [], False, diagnostic=True
    )

    assert not app.exception, app.exception
    assert [form.key for form in app.form] == ["diagnostic_test_form"]
    assert "Nộp bài" in [button.label for button in app.form_submit_button]
    assert not any(
        button.label == "Kiểm tra đáp án & xác nhận kiến thức"
        for button in app.button
    )


def test_confirming_goal_locks_plan_shows_schedule_then_opens_workspace(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "confirm-goal.db"))
    deadline = datetime.datetime.now() + datetime.timedelta(days=4)

    app = _app_test("2_feasibility", deadline, [], False)
    app.button(key="confirm_study_goal").click().run()

    assert not app.exception
    assert app.session_state.plan_confirmed is True
    assert app.session_state.step == "2_feasibility"
    assert app.session_state.schedule
    rendered = "\n".join(element.value for element in app.markdown)
    assert "Lịch học theo ngày" in rendered
    assert "Ngày <span class=\"mono\">1</span>" in rendered
    assert app.slider[0].disabled is True

    app.button(key="confirmed_plan_to_workspace").click().run()
    assert not app.exception
    assert app.session_state.step == "3_workspace"


def test_confirmed_goal_is_locked_and_table_includes_review_days(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "plan-test.db"))
    now = datetime.datetime.now().replace(second=0, microsecond=0)
    deadline = now + datetime.timedelta(days=4)
    sections = [{
        "id": "SEC_01",
        "title": "Học máy",
        "pages": "Trang 1-3",
        "duration": 30,
        "difficulty": "MEDIUM",
        "deducted": False,
        "content": "Học máy sử dụng dữ liệu để dự đoán kết quả.",
        "key_points": ["Học máy sử dụng dữ liệu."],
    }]
    schedule = build_plan_schedule(
        sections,
        "tier_1",
        90,
        deadline,
        review_questions=[{
            "id": "q1",
            "type": "fill_blank",
            "section_id": "SEC_01",
            "question": "Học máy sử dụng ____.",
            "accepted_answers": ["dữ liệu"],
            "source": "Trang 1-3 · Học máy",
        }],
        now=now,
    )

    app = _app_test("2_feasibility", deadline, schedule, True, dark_mode=True)

    assert not app.exception
    rendered = "\n".join(element.value for element in app.markdown)
    assert len(re.findall(r'<div class="asf-tier-card(?:\s|")', rendered)) == 1
    assert "Đã chốt" in rendered
    assert 'Ngày <span class="mono">1</span> · <span class="mono">' in rendered
    assert "Ôn tập toàn bộ tài liệu (trắc nghiệm + điền từ)" in rendered
    assert "Học" in rendered and "ôn" in rendered
