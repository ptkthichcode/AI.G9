import datetime
import pytest

from core import plans
from frontend import auth_db


def _setup(monkeypatch, tmp_path):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "plans.db"))
    auth_db.init_db()
    ok, message = auth_db.register_user("planner", "secret1", "Planner")
    assert ok, message
    ok, user = auth_db.login_user("planner", "secret1")
    assert ok
    return user


def test_migration_is_idempotent_and_preserves_legacy_state(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    schedule = [{"id": "a", "scheduled_date": "2026-11-15", "checkout_verified": True}]
    auth_db.save_user_data(
        user["id"], 3, True, "tier_2", datetime.date(2026, 11, 20), 2,
        [{"id": "section"}], schedule, False, "4_discipline",
        plan_confirmed=True, start_date=datetime.date(2026, 11, 15),
    )
    auth_db.init_db()
    auth_db.init_db()
    items = plans.list_plans(user, db_path=auth_db.DB_PATH)
    assert len(items) == 1
    restored = auth_db.load_user_data(user["id"])
    assert restored["schedule"] == schedule
    assert restored["plan_id"] == items[0]["id"]
    assert restored["streak_days"] == 3


def test_plan_crud_validates_names_and_switches_active_plan(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    second = plans.create_plan(user, "Kế hoạch 2", db_path=auth_db.DB_PATH)
    assert len(plans.list_plans(user, db_path=auth_db.DB_PATH)) == 2
    plans.set_active_plan(user, second["id"], db_path=auth_db.DB_PATH)
    assert plans.get_active_plan(user, db_path=auth_db.DB_PATH)["id"] == second["id"]
    plans.rename_plan(second["id"], "Ôn thi", db_path=auth_db.DB_PATH)
    assert plans.get_active_plan(user, db_path=auth_db.DB_PATH)["name"] == "Ôn thi"
    with pytest.raises(ValueError, match="không được để trống"):
        plans.rename_plan(second["id"], " ", db_path=auth_db.DB_PATH)
    with pytest.raises(ValueError, match="tối đa 40"):
        plans.create_plan(user, "x" * 41, db_path=auth_db.DB_PATH)
    with pytest.raises(ValueError, match="đã tồn tại"):
        plans.create_plan(user, "Kế hoạch 1", db_path=auth_db.DB_PATH)
    plans.delete_plan(user, second["id"], db_path=auth_db.DB_PATH)
    assert plans.get_active_plan(user, db_path=auth_db.DB_PATH)["name"] == "Kế hoạch 1"
    plans.delete_plan(user, plans.get_active_plan(user, db_path=auth_db.DB_PATH)["id"], db_path=auth_db.DB_PATH)
    assert plans.get_active_plan(user, db_path=auth_db.DB_PATH) is None


@pytest.mark.parametrize(
    ("plan", "expected"),
    [
        ({"start_date": "2026-11-16", "schedule": []}, "chưa bắt đầu"),
        ({"start_date": "2026-11-15", "schedule": [{"checkout_verified": True}]}, "hoàn thành"),
        ({"start_date": "2026-11-15", "schedule": [{"status": "dead"}]}, "bị dừng"),
        ({"start_date": "2026-11-15", "schedule": [{"checkout_verified": False}]}, "đang chạy"),
    ],
)
def test_plan_status(plan, expected):
    assert plans.plan_status(plan, datetime.date(2026, 11, 15)) == expected


def test_plan_state_is_independent(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    second = plans.create_plan(user, "Khác", db_path=auth_db.DB_PATH)
    active = plans.get_active_plan(user, db_path=auth_db.DB_PATH)
    plans.save_plan_state(active["id"], {"schedule": [{"id": "one"}], "streak_days": 4}, db_path=auth_db.DB_PATH)
    plans.save_plan_state(second["id"], {"schedule": [{"id": "two"}], "streak_days": 1}, db_path=auth_db.DB_PATH)
    assert plans.get_plan(active["id"], db_path=auth_db.DB_PATH)["schedule_json"] != plans.get_plan(second["id"], db_path=auth_db.DB_PATH)["schedule_json"]


def test_switching_active_plan_restores_each_plan_state(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    first = plans.get_active_plan(user, db_path=auth_db.DB_PATH)
    second = plans.create_plan(user, "Kế hoạch B", db_path=auth_db.DB_PATH)
    plans.save_plan_state(
        first["id"],
        {"schedule": [{"id": "a"}], "document_text": "Nội dung A", "step": "3_workspace"},
        db_path=auth_db.DB_PATH,
    )
    plans.save_plan_state(
        second["id"],
        {"schedule": [{"id": "b"}], "document_text": "Nội dung B", "step": "1_input"},
        db_path=auth_db.DB_PATH,
    )
    plans.set_active_plan(user, second["id"], db_path=auth_db.DB_PATH)
    assert plans.load_plan_state(user, db_path=auth_db.DB_PATH)["document_text"] == "Nội dung B"
    plans.set_active_plan(user, first["id"], db_path=auth_db.DB_PATH)
    restored = plans.load_plan_state(user, db_path=auth_db.DB_PATH)
    assert restored["document_text"] == "Nội dung A"
    assert restored["step"] == "3_workspace"


def test_admin_delete_preserves_plans_and_restore_recovers_access(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    plans.create_plan(user, "Khác", db_path=auth_db.DB_PATH)
    token = auth_db.create_auth_session(user["id"])
    ok, _ = auth_db.delete_user_by_admin(user["id"])
    assert ok
    conn = auth_db.get_connection()
    assert conn.execute("SELECT COUNT(*) FROM plans WHERE user_id = ?", (user["id"],)).fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM active_plans WHERE user_id = ?", (user["id"],)).fetchone()[0] == 1
    conn.close()
    assert auth_db.login_user("planner", "secret1")[0] is False
    assert auth_db.get_user_by_session(token) is None
    assert any(item["id"] == user["id"] for item in auth_db.get_deleted_users_for_admin())

    ok, _ = auth_db.restore_user_by_admin(user["id"])
    assert ok
    assert auth_db.login_user("planner", "secret1")[0] is True
    assert all(item["id"] != user["id"] for item in auth_db.get_deleted_users_for_admin())


def test_daily_quota_boundaries_and_non_overlapping_ranges():
    plans_data = [
        {
            "id": 1,
            "start_date": "2026-11-15",
            "deadline": "2026-11-15",
            "daily_time_budget": 4,
            "schedule": [{"checkout_verified": False}],
        },
        {
            "id": 2,
            "start_date": "2026-11-16",
            "deadline": "2026-11-16",
            "daily_time_budget": 6,
            "schedule": [{"checkout_verified": False}],
        },
    ]
    assert plans.daily_load(plans_data, datetime.date(2026, 11, 15)) == 240
    assert plans.daily_load(plans_data, datetime.date(2026, 11, 16)) == 360
    assert plans.max_quota_for(
        plans_data, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15)
    ) == 180
    assert plans.daily_load(
        plans_data, datetime.date(2026, 11, 15)
    ) in {239, 240}
    assert not plans.quota_error_for(
        plans_data, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 240
    )
    assert plans.quota_error_for(
        plans_data, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 241
    )
    assert not plans.quota_error_for(
        plans_data, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 239
    )
    boundary = [{
        "id": 9,
        "start_date": "2026-11-15",
        "deadline": "2026-11-15",
        "daily_time_budget": 479 / 60,
        "schedule": [{"checkout_verified": False}],
    }]
    assert plans.daily_load(boundary, datetime.date(2026, 11, 15)) == 479
    assert not plans.quota_error_for(
        boundary, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 1
    )
    assert plans.quota_error_for(
        boundary, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 2
    )


def test_daily_quota_partial_overlap_and_completed_exclusion():
    existing = [
        {
            "id": 1,
            "start_date": "2026-11-15",
            "deadline": "2026-11-16",
            "daily_time_budget": 7,
            "schedule": [{"checkout_verified": False}],
        },
        {
            "id": 2,
            "start_date": "2026-11-15",
            "deadline": "2026-11-15",
            "daily_time_budget": 1,
            "schedule": [{"checkout_verified": True}],
        },
    ]
    assert plans.quota_error_for(
        existing, datetime.date(2026, 11, 16), datetime.date(2026, 11, 16), 61
    )
    assert not plans.quota_error_for(
        existing, datetime.date(2026, 11, 15), datetime.date(2026, 11, 15), 60
    )


def test_create_plan_rejects_overlapping_quota(monkeypatch, tmp_path):
    user = _setup(monkeypatch, tmp_path)
    active = plans.get_active_plan(user, db_path=auth_db.DB_PATH)
    plans.save_plan_state(
        active["id"],
        {
            "start_date": datetime.date(2026, 11, 15),
            "deadline_date": datetime.date(2026, 11, 15),
            "daily_time_budget": 6,
        },
        db_path=auth_db.DB_PATH,
    )
    with pytest.raises(ValueError, match="Ngày"):
        plans.create_plan(
            user,
            "Quá tải",
            db_path=auth_db.DB_PATH,
            start_date=datetime.date(2026, 11, 15),
            deadline=datetime.date(2026, 11, 15),
            daily_time_budget=3,
        )
