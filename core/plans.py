"""Plan-scoped persistence and lifecycle helpers.

The frontend SQLite database remains the source of truth. This module owns the
plan schema and CRUD rules while callers provide the database connection.
"""

import datetime
import json
import os
import sqlite3

from core.constants import MAX_DAILY_MINUTES_ALL_PLANS
from core.schedule_logic import current_study_date


PLAN_COLUMNS = (
    "user_id", "name", "created_at", "start_date", "deadline", "deadline_time",
    "daily_time_budget", "target_tier", "sections_json", "schedule_json",
    "streak_days", "streak_lit", "streak_last_credited_day",
    "simulated_overdue", "step", "study_branch", "study_status",
    "document_text", "timer_state_json", "document_title", "assignment_text",
    "plan_confirmed", "updated_at",
)


def _db_path():
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "app_data.db")


def _connection(connection=None, db_path=None):
    if connection is not None:
        return connection, False
    conn = sqlite3.connect(db_path or _db_path(), timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn, True


def _user_id(user):
    value = user.get("id") if isinstance(user, dict) else user
    try:
        return int(value)
    except (TypeError, ValueError) as error:
        raise ValueError("Tài khoản không hợp lệ.") from error


def _date_text(value):
    if isinstance(value, datetime.datetime):
        value = value.date()
    if isinstance(value, datetime.date):
        return value.isoformat()
    return str(value) if value else None


def _time_text(value):
    if isinstance(value, datetime.time):
        return value.strftime("%H:%M")
    return str(value or "23:59")


def _default_name(conn, user_id):
    row = conn.execute(
        "SELECT 1 FROM plans WHERE user_id = ? AND name = ?",
        (user_id, "Kế hoạch 1"),
    ).fetchone()
    return "Kế hoạch 2" if row else "Kế hoạch 1"


def ensure_schema(conn):
    """Create plan tables and migrate legacy rows in the caller's transaction."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            start_date TEXT,
            deadline TEXT,
            deadline_time TEXT DEFAULT '23:59',
            daily_time_budget REAL DEFAULT 2.0,
            target_tier TEXT DEFAULT 'tier_2',
            sections_json TEXT DEFAULT '[]',
            schedule_json TEXT DEFAULT '[]',
            streak_days INTEGER DEFAULT 0,
            streak_lit INTEGER DEFAULT 0,
            streak_last_credited_day TEXT,
            simulated_overdue INTEGER DEFAULT 0,
            step TEXT DEFAULT '1_input',
            study_branch TEXT DEFAULT 'theory',
            study_status TEXT DEFAULT 'new',
            document_text TEXT DEFAULT '',
            timer_state_json TEXT DEFAULT '{}',
            document_title TEXT DEFAULT '',
            assignment_text TEXT DEFAULT '',
            plan_confirmed INTEGER DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, name),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS active_plans (
            user_id INTEGER PRIMARY KEY,
            plan_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (plan_id) REFERENCES plans(id) ON DELETE CASCADE
        )
        """
    )
    legacy_rows = conn.execute(
        "SELECT learning.*, users.created_at AS user_created_at "
        "FROM user_learning_data AS learning "
        "LEFT JOIN users ON users.id = learning.user_id"
    ).fetchall()
    for row in legacy_rows:
        existing = conn.execute(
            "SELECT id FROM plans WHERE user_id = ? ORDER BY id LIMIT 1",
            (row["user_id"],),
        ).fetchone()
        if existing:
            conn.execute(
                "INSERT OR IGNORE INTO active_plans(user_id, plan_id) VALUES (?, ?)",
                (row["user_id"], existing["id"]),
            )
            continue
        start_date = row["start_date"] if "start_date" in row.keys() else None
        if not start_date:
            try:
                tasks = json.loads(row["schedule_json"] or "[]")
                dates = [
                    datetime.date.fromisoformat(str(task["scheduled_date"]))
                    for task in tasks
                    if isinstance(task, dict) and task.get("scheduled_date")
                ]
                start_date = min(dates).isoformat() if dates else None
            except (TypeError, ValueError, json.JSONDecodeError):
                start_date = None
        if not start_date:
            try:
                start_date = datetime.datetime.fromisoformat(
                    str(row["user_created_at"])
                ).date().isoformat()
            except (TypeError, ValueError):
                start_date = current_study_date().isoformat()
        values = {
            "user_id": row["user_id"], "name": "Kế hoạch 1",
            "created_at": row["user_created_at"] or datetime.datetime.now().isoformat(),
            "start_date": start_date, "deadline": row["deadline_date"],
            "deadline_time": row["deadline_time"] or "23:59",
            "daily_time_budget": row["daily_time_budget"] or 2.0,
            "target_tier": row["target_tier"] or "tier_2",
            "sections_json": row["sections_json"] or "[]",
            "schedule_json": row["schedule_json"] or "[]",
            "streak_days": row["streak_days"] or 0, "streak_lit": row["streak_lit"] or 0,
            "streak_last_credited_day": row["streak_last_credited_day"],
            "simulated_overdue": row["simulated_overdue"] or 0,
            "step": row["step"] or "1_input", "study_branch": row["study_branch"] or "theory",
            "study_status": row["study_status"] or "new", "document_text": row["document_text"] or "",
            "timer_state_json": row["timer_state_json"] or "{}", "document_title": row["document_title"] or "",
            "assignment_text": row["assignment_text"] or "", "plan_confirmed": row["plan_confirmed"] or 0,
        }
        columns = list(values)
        cursor = conn.execute(
            f"INSERT INTO plans ({', '.join(columns)}) VALUES ({', '.join('?' for _ in columns)})",
            [values[column] for column in columns],
        )
        conn.execute(
            "INSERT OR IGNORE INTO active_plans(user_id, plan_id) VALUES (?, ?)",
            (row["user_id"], cursor.lastrowid),
        )


def list_plans(user, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM plans WHERE user_id = ? ORDER BY id", (_user_id(user),)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        if close:
            conn.close()


def create_plan(user, name, connection=None, db_path=None, **state):
    user_id = _user_id(user)
    name = str(name or "").strip()
    if not name:
        raise ValueError("Tên kế hoạch không được để trống.")
    if len(name) > 40:
        raise ValueError("Tên kế hoạch tối đa 40 ký tự.")
    conn, close = _connection(connection, db_path)
    try:
        ensure_schema(conn)
        if conn.execute(
            "SELECT 1 FROM plans WHERE user_id = ? AND name = ?", (user_id, name)
        ).fetchone():
            raise ValueError("Tên kế hoạch đã tồn tại trong tài khoản.")
        start_value = state.get("start_date") or current_study_date()
        start_date = _as_date(start_value)
        deadline_value = state.get("deadline") or state.get("deadline_date")
        deadline = _as_date(deadline_value) if deadline_value else start_date + datetime.timedelta(days=3)
        minutes = float(state.get("daily_time_budget", 1.5) or 0) * 60
        quota_error = quota_error_for(
            user_id, start_date, deadline, minutes, connection=conn
        )
        if quota_error:
            raise ValueError(quota_error)
        values = {
            "user_id": user_id, "name": name,
            "start_date": _date_text(start_date),
            "deadline": _date_text(deadline),
            "deadline_time": _time_text(state.get("deadline_time", "23:59")),
            "daily_time_budget": state.get("daily_time_budget", 2.0),
            "target_tier": state.get("target_tier", "tier_2"),
            "sections_json": json.dumps(state.get("sections", []), ensure_ascii=False),
            "schedule_json": json.dumps(state.get("schedule", []), ensure_ascii=False),
            "timer_state_json": json.dumps(state.get("timer_state", {}), ensure_ascii=False),
            "document_text": state.get("document_text", ""),
            "document_title": state.get("document_title", ""),
            "assignment_text": state.get("assignment_text", ""),
        }
        cursor = conn.execute(
            f"INSERT INTO plans ({', '.join(values)}) VALUES ({', '.join('?' for _ in values)})",
            list(values.values()),
        )
        plan_id = cursor.lastrowid
        if not conn.execute("SELECT 1 FROM active_plans WHERE user_id = ?", (user_id,)).fetchone():
            conn.execute("INSERT INTO active_plans(user_id, plan_id) VALUES (?, ?)", (user_id, plan_id))
        if close:
            conn.commit()
        return get_plan(plan_id, connection=conn)
    finally:
        if close:
            conn.close()


def get_plan(plan_id, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        row = conn.execute("SELECT * FROM plans WHERE id = ?", (int(plan_id),)).fetchone()
        return dict(row) if row else None
    finally:
        if close:
            conn.close()


def _active_plan_id(user, conn):
    row = conn.execute(
        "SELECT plan_id FROM active_plans WHERE user_id = ?", (_user_id(user),)
    ).fetchone()
    return row["plan_id"] if row else None


def get_active_plan(user, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        plan_id = _active_plan_id(user, conn)
        return get_plan(plan_id, connection=conn) if plan_id else None
    finally:
        if close:
            conn.close()


def ensure_user_plan(user, connection=None, db_path=None):
    """Ensure legacy and new users always have a usable active plan."""
    conn, close = _connection(connection, db_path)
    try:
        ensure_schema(conn)
        if not conn.execute("SELECT 1 FROM users WHERE id = ?", (_user_id(user),)).fetchone():
            return None
        active = get_active_plan(user, connection=conn)
        if active:
            return active
        return create_plan(user, _default_name(conn, _user_id(user)), connection=conn)
    finally:
        if close:
            conn.commit()
            conn.close()


def set_active_plan(user, plan_id, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        user_id = _user_id(user)
        if not conn.execute(
            "SELECT 1 FROM plans WHERE id = ? AND user_id = ?", (plan_id, user_id)
        ).fetchone():
            raise ValueError("Kế hoạch không thuộc tài khoản này.")
        conn.execute(
            "INSERT INTO active_plans(user_id, plan_id) VALUES (?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET plan_id = excluded.plan_id",
            (user_id, plan_id),
        )
        if close:
            conn.commit()
        return get_plan(plan_id, connection=conn)
    finally:
        if close:
            conn.close()


def rename_plan(plan_id, name, connection=None, db_path=None):
    name = str(name or "").strip()
    if not name:
        raise ValueError("Tên kế hoạch không được để trống.")
    if len(name) > 40:
        raise ValueError("Tên kế hoạch tối đa 40 ký tự.")
    conn, close = _connection(connection, db_path)
    try:
        plan = get_plan(plan_id, connection=conn)
        if not plan:
            raise ValueError("Không tìm thấy kế hoạch.")
        if conn.execute(
            "SELECT 1 FROM plans WHERE user_id = ? AND name = ? AND id != ?",
            (plan["user_id"], name, plan_id),
        ).fetchone():
            raise ValueError("Tên kế hoạch đã tồn tại trong tài khoản.")
        conn.execute("UPDATE plans SET name = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (name, plan_id))
        if close:
            conn.commit()
        return get_plan(plan_id, connection=conn)
    finally:
        if close:
            conn.close()


def delete_plan(user, plan_id, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        user_id = _user_id(user)
        plan = conn.execute(
            "SELECT id FROM plans WHERE id = ? AND user_id = ?", (plan_id, user_id)
        ).fetchone()
        if not plan:
            raise ValueError("Không tìm thấy kế hoạch.")
        was_active = _active_plan_id(user, conn) == int(plan_id)
        conn.execute("DELETE FROM plans WHERE id = ?", (plan_id,))
        if was_active:
            replacement = conn.execute(
                "SELECT id FROM plans WHERE user_id = ? ORDER BY id LIMIT 1", (user_id,)
            ).fetchone()
            if replacement:
                conn.execute(
                    "UPDATE active_plans SET plan_id = ? WHERE user_id = ?",
                    (replacement["id"], user_id),
                )
            else:
                conn.execute("DELETE FROM active_plans WHERE user_id = ?", (user_id,))
        if close:
            conn.commit()
        return True
    finally:
        if close:
            conn.close()


def load_plan_state(user, connection=None, db_path=None):
    plan = get_active_plan(user, connection=connection, db_path=db_path)
    if not plan:
        return None
    data = dict(plan)
    data["id"] = plan["id"]
    data["plan_id"] = plan["id"]
    data["deadline_date"] = plan["deadline"]
    for key, default in (("sections_json", "[]"), ("schedule_json", "[]"), ("timer_state_json", "{}")):
        try:
            data[key[:-5] if key.endswith("_json") else key] = json.loads(plan[key] or default)
        except (TypeError, json.JSONDecodeError):
            data[key[:-5] if key.endswith("_json") else key] = json.loads(default)
    data["streak_lit"] = bool(plan["streak_lit"])
    data["simulated_overdue"] = bool(plan["simulated_overdue"])
    data["plan_confirmed"] = bool(plan["plan_confirmed"])
    for field in ("deadline_date", "start_date"):
        try:
            data[field] = datetime.date.fromisoformat(data[field])
        except (TypeError, ValueError):
            data[field] = current_study_date()
    return data


def save_plan_state(plan_id, state, connection=None, db_path=None):
    conn, close = _connection(connection, db_path)
    try:
        plan = get_plan(plan_id, connection=conn)
        if not plan:
            raise ValueError("Không tìm thấy kế hoạch.")
        start = state.get("start_date") or plan.get("start_date")
        deadline = state.get("deadline_date", state.get("deadline")) or plan.get("deadline")
        minutes = float(state.get("daily_time_budget", 2.0) or 0) * 60
        quota_error = quota_error_for(
            plan["user_id"],
            start,
            deadline,
            minutes,
            exclude_plan_id=plan_id,
            connection=conn,
        )
        if quota_error:
            raise ValueError(quota_error)
        values = {
            "streak_days": state.get("streak_days", 0), "streak_lit": int(bool(state.get("streak_lit"))),
            "target_tier": state.get("target_tier", "tier_2"),
            "start_date": _date_text(state.get("start_date")), "deadline": _date_text(state.get("deadline_date", state.get("deadline"))),
            "deadline_time": _time_text(state.get("deadline_time", "23:59")),
            "daily_time_budget": state.get("daily_time_budget", 2.0),
            "sections_json": json.dumps(state.get("sections", []), ensure_ascii=False),
            "schedule_json": json.dumps(state.get("schedule", []), ensure_ascii=False),
            "simulated_overdue": int(bool(state.get("simulated_overdue"))), "step": state.get("step", "1_input"),
            "study_branch": state.get("study_branch", "theory"), "study_status": state.get("study_status", "new"),
            "document_text": state.get("document_text", ""), "timer_state_json": json.dumps(state.get("timer_state", {}), ensure_ascii=False),
            "streak_last_credited_day": state.get("streak_last_credited_day"), "document_title": state.get("document_title", ""),
            "assignment_text": state.get("assignment_text", ""), "plan_confirmed": int(bool(state.get("plan_confirmed"))),
        }
        assignments = ", ".join(f"{key} = ?" for key in values)
        conn.execute(f"UPDATE plans SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", [*values.values(), plan_id])
        if close:
            conn.commit()
    finally:
        if close:
            conn.close()


def plan_status(plan, today=None):
    today = current_study_date(today)
    start = plan.get("start_date") if isinstance(plan, dict) else None
    if isinstance(start, str):
        start = datetime.date.fromisoformat(start)
    if start and today < start:
        return "chưa bắt đầu"
    tasks = [task for task in (plan.get("schedule") or []) if isinstance(task, dict) and task.get("task_type") != "free"]
    if tasks and all(task.get("checkout_verified") or task.get("status") in {"completed", "done"} for task in tasks):
        return "hoàn thành"
    if any(
        task.get("status") == "dead"
        and not task.get("rescheduled")
        and not task.get("rescheduled_date")
        and not task.get("rescheduled_to")
        for task in tasks
    ):
        return "bị dừng"
    return "đang chạy"


def can_add_plan(user_id, today, *, connection=None, db_path=None):
    today = _as_date(today)
    load = daily_load(user_id, today, connection=connection, db_path=db_path)
    remaining = MAX_DAILY_MINUTES_ALL_PLANS - load
    if remaining < 15:
        return (
            False,
            "Hôm nay đã đủ 8 giờ. Xóa bớt kế hoạch hoặc chờ kế hoạch kết thúc để thêm",
        )
    return True, ""


def _as_date(value):
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    return datetime.date.fromisoformat(str(value))


def _plan_minutes(plan):
    try:
        return float(plan.get("daily_time_budget", 0) or 0) * 60
    except (TypeError, ValueError):
        return 0


def _plan_dates(plan):
    start = plan.get("start_date")
    deadline = plan.get("deadline") or plan.get("deadline_date")
    if not start or not deadline:
        return None, None
    try:
        return _as_date(start), _as_date(deadline)
    except (TypeError, ValueError):
        return None, None


def _plan_records(user, connection=None, db_path=None):
    if isinstance(user, (list, tuple)):
        return [dict(plan) for plan in user if isinstance(plan, dict)]
    return list_plans(user, connection=connection, db_path=db_path)


def daily_load(user, day, exclude_plan_id=None, *, connection=None, db_path=None):
    """Return minutes allocated by active, non-completed plans on one date."""
    day = _as_date(day)
    total = 0.0
    for plan in _plan_records(user, connection=connection, db_path=db_path):
        if exclude_plan_id is not None and int(plan["id"]) == int(exclude_plan_id):
            continue
        schedule = (
            json.loads(plan.get("schedule_json") or "[]")
            if isinstance(plan.get("schedule_json"), str)
            else plan.get("schedule", [])
        )
        if schedule and all(
            task.get("checkout_verified") or task.get("status") in {"completed", "done"}
            for task in schedule
            if isinstance(task, dict) and task.get("task_type") != "free"
        ):
            continue
        start, deadline = _plan_dates(plan)
        if start and deadline and start <= day <= deadline:
            total += _plan_minutes(plan)
    return int(round(total))


def peak_load_in_range(
    user, start, end, exclude_plan_id=None, *, connection=None, db_path=None
):
    start, end = _as_date(start), _as_date(end)
    if end < start:
        return 0
    return max(
        (
            daily_load(
                user,
                start + datetime.timedelta(days=offset),
                exclude_plan_id,
                connection=connection,
                db_path=db_path,
            )
            for offset in range((end - start).days + 1)
        ),
        default=0,
    )


def max_quota_for(
    user, start, end, exclude_plan_id=None, *, connection=None, db_path=None
):
    return max(
        0,
        min(
            180,
            MAX_DAILY_MINUTES_ALL_PLANS
            - peak_load_in_range(
                user,
                start,
                end,
                exclude_plan_id,
                connection=connection,
                db_path=db_path,
            ),
        ),
    )


def quota_error_for(
    user, start, end, minutes, exclude_plan_id=None, *, connection=None, db_path=None
):
    start, end = _as_date(start), _as_date(end)
    if end < start:
        return "Khoảng ngày của kế hoạch không hợp lệ."
    for offset in range((end - start).days + 1):
        day = start + datetime.timedelta(days=offset)
        used = daily_load(
            user,
            day,
            exclude_plan_id,
            connection=connection,
            db_path=db_path,
        )
        if used + minutes > MAX_DAILY_MINUTES_ALL_PLANS:
            return (
                f"Ngày {day:%d/%m} đã dùng {used}/{MAX_DAILY_MINUTES_ALL_PLANS} phút, "
                f"còn {max(0, MAX_DAILY_MINUTES_ALL_PLANS - used)} phút."
            )
    return ""
