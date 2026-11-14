import datetime

from frontend import auth_db


def test_learning_state_round_trips_through_sqlite_without_losing_checkout_status(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(auth_db, "DB_PATH", str(tmp_path / "test.db"))
    auth_db.init_db()
    success, message = auth_db.register_user("learner", "secret1", "Learner")
    assert success, message
    success, user = auth_db.login_user("learner", "secret1")
    assert success

    schedule = [{
        "id": "task-1",
        "day": 1,
        "scheduled_date": "2026-11-14",
        "status": "completed",
        "checkout_verified": True,
    }, {
        "id": "review_day_01",
        "day": 2,
        "scheduled_date": "2026-11-15",
        "task_type": "review",
        "review_questions": [{
            "id": "fill_SEC_01_01",
            "type": "fill_blank",
            "question": "Học máy ____.",
            "accepted_answers": ["tự động"],
            "source": "Trang 1 · Học máy",
        }],
        "checkout_verified": False,
    }]
    auth_db.save_user_data(
        user_id=user["id"],
        streak_days=1,
        streak_lit=True,
        target_tier="tier_2",
        deadline_date=datetime.date(2026, 11, 17),
        daily_time_budget=1.5,
        sections=[{"id": "SEC_01", "duration": 30, "deducted": False}],
        schedule=schedule,
        simulated_overdue=False,
        step="4_discipline",
        streak_last_credited_day="2026-11-14",
        plan_confirmed=True,
        start_date=datetime.date(2026, 11, 14),
    )

    restored = auth_db.load_user_data(user["id"])
    assert restored["schedule"] == schedule
    assert restored["streak_days"] == 1
    assert restored["streak_lit"] is True
    assert restored["streak_last_credited_day"] == "2026-11-14"
    assert restored["step"] == "4_discipline"
    assert restored["plan_confirmed"] is True
    assert restored["start_date"] == datetime.date(2026, 11, 14)


def test_legacy_start_date_migration_is_repeatable_and_preserves_active_plan(
    monkeypatch, tmp_path
):
    database_path = tmp_path / "legacy.db"
    monkeypatch.setattr(auth_db, "DB_PATH", str(database_path))
    connection = auth_db.get_connection()
    connection.executescript(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            password_hash TEXT,
            full_name TEXT,
            role TEXT,
            created_at TEXT
        );
        INSERT INTO users VALUES
            (7, 'legacy', 'hash', 'Legacy', 'student', '2025-01-02 12:00:00');
        CREATE TABLE user_learning_data (
            user_id INTEGER PRIMARY KEY,
            streak_days INTEGER DEFAULT 0,
            streak_lit INTEGER DEFAULT 0,
            target_tier TEXT DEFAULT 'tier_2',
            deadline_date TEXT,
            deadline_time TEXT DEFAULT '23:59',
            daily_time_budget REAL DEFAULT 2.0,
            sections_json TEXT,
            schedule_json TEXT,
            simulated_overdue INTEGER DEFAULT 0,
            step TEXT DEFAULT '1_input',
            study_branch TEXT DEFAULT 'theory',
            study_status TEXT DEFAULT 'new',
            document_text TEXT DEFAULT '',
            timer_state_json TEXT DEFAULT '{}',
            streak_last_credited_day TEXT,
            document_title TEXT DEFAULT '',
            assignment_text TEXT DEFAULT '',
            plan_confirmed INTEGER DEFAULT 0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO user_learning_data (
            user_id, streak_days, streak_lit, target_tier, deadline_date,
            sections_json, schedule_json, plan_confirmed, streak_last_credited_day
        ) VALUES (
            7, 5, 1, 'tier_2', '2026-12-01',
            '[{"id":"s1","duration":30}]',
            '[{"id":"task-1","day":1,"scheduled_date":"2026-11-20","checkout_verified":true}]',
            1, '2026-11-20'
        );
        """
    )
    connection.commit()
    connection.close()

    auth_db.init_db()
    migrated = auth_db.load_user_data(7)
    assert migrated["start_date"] == datetime.date(2026, 11, 20)
    snapshot = {
        key: migrated[key]
        for key in ("schedule", "streak_days", "streak_lit", "plan_confirmed", "streak_last_credited_day")
    }

    auth_db.init_db()
    rerun = auth_db.load_user_data(7)
    assert rerun["start_date"] == datetime.date(2026, 11, 20)
    assert {
        key: rerun[key]
        for key in ("schedule", "streak_days", "streak_lit", "plan_confirmed", "streak_last_credited_day")
    } == snapshot
