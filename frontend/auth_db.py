import sqlite3
import hashlib
import json
import os
import datetime
import secrets
from core.schedule_logic import current_study_date
from core import plans

DB_PATH = os.path.join(os.path.dirname(__file__), "app_data.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password: str) -> str:
    salt = "PlanPulseAI_2026_SecureSalt"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()


def init_db():
    conn = get_connection()
    conn.execute("BEGIN")
    cursor = conn.cursor()
    
    # Bảng người dùng (có thêm role: 'admin' hoặc 'student')
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT DEFAULT 'student',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        deleted_at TIMESTAMP
    );
    """)
    
    # Kiểm tra xem cột role đã có chưa (cho trường hợp db cũ)
    cursor.execute("PRAGMA table_info(users)")
    columns = [col["name"] for col in cursor.fetchall()]
    if "role" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'student';")
    if "deleted_at" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN deleted_at TIMESTAMP;")
    
    # Bảng dữ liệu học tập riêng tư của từng người dùng
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS user_learning_data (
        user_id INTEGER PRIMARY KEY,
        streak_days INTEGER DEFAULT 0,
        streak_lit INTEGER DEFAULT 0,
        target_tier TEXT DEFAULT 'tier_2',
        start_date TEXT,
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
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS auth_sessions (
        token_hash TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        expires_at TIMESTAMP NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    cursor.execute("PRAGMA table_info(user_learning_data)")
    learning_columns = [col["name"] for col in cursor.fetchall()]
    for column, definition in (
        ("deadline_time", "TEXT DEFAULT '23:59'"),
        ("study_branch", "TEXT DEFAULT 'theory'"),
        ("study_status", "TEXT DEFAULT 'new'"),
        ("document_text", "TEXT DEFAULT ''"),
        ("timer_state_json", "TEXT DEFAULT '{}'"),
        ("streak_last_credited_day", "TEXT"),
        ("document_title", "TEXT DEFAULT ''"),
        ("assignment_text", "TEXT DEFAULT ''"),
        ("plan_confirmed", "INTEGER DEFAULT 0"),
        ("start_date", "TEXT"),
    ):
        if column not in learning_columns:
            cursor.execute(
                f"ALTER TABLE user_learning_data ADD COLUMN {column} {definition}"
            )

    cursor.execute(
        """SELECT learning.user_id, learning.schedule_json, users.created_at,
                  learning.start_date
           FROM user_learning_data AS learning
           LEFT JOIN users ON users.id = learning.user_id"""
    )
    for row in cursor.fetchall():
        if row["start_date"]:
            continue
        scheduled_start = None
        try:
            tasks = json.loads(row["schedule_json"] or "[]")
            dates = [
                datetime.date.fromisoformat(str(task["scheduled_date"]))
                for task in tasks
                if isinstance(task, dict) and task.get("scheduled_date")
            ]
            if dates:
                scheduled_start = min(dates)
        except (TypeError, ValueError, json.JSONDecodeError):
            scheduled_start = None
        if scheduled_start is None:
            try:
                scheduled_start = datetime.datetime.fromisoformat(
                    str(row["created_at"])
                ).date()
            except (TypeError, ValueError):
                scheduled_start = current_study_date()
        cursor.execute(
            "UPDATE user_learning_data SET start_date = ? WHERE user_id = ? AND start_date IS NULL",
            (scheduled_start.isoformat(), row["user_id"]),
        )

    plans.ensure_schema(conn)
    
    # Tạo sẵn tài khoản ADMIN mặc định nếu chưa tồn tại
    cursor.execute("SELECT id FROM users WHERE username = 'admin' AND deleted_at IS NULL")
    admin_user = cursor.fetchone()
    if not admin_user:
        admin_password = os.getenv("ADMIN_DEFAULT_PASSWORD", "").strip()
        if admin_password:
            admin_hash = hash_password(admin_password)
            cursor.execute("""
            INSERT INTO users (username, password_hash, full_name, role)
            VALUES ('admin', ?, 'Quản Trị Hệ Thống (Master Admin)', 'admin')
            """, (admin_hash,))
            admin_id = cursor.lastrowid

            deadline_str = (current_study_date() + datetime.timedelta(days=3)).strftime("%Y-%m-%d")

            cursor.execute("""
            INSERT INTO user_learning_data (user_id, streak_days, streak_lit, target_tier, start_date, deadline_date, daily_time_budget, sections_json, schedule_json, simulated_overdue, step)
            VALUES (?, 0, 0, 'tier_1', ?, ?, 2.0, '[]', '[]', 0, '1_input')
            """, (admin_id, current_study_date().isoformat(), deadline_str))
            plans.ensure_schema(conn)
    
    conn.commit()
    conn.close()

def register_user(username: str, password: str, full_name: str, role: str = "student"):
    username = username.strip().lower()
    full_name = full_name.strip()
    if not username or not password or not full_name:
        return False, "Vui lòng nhập đầy đủ họ tên, tên đăng nhập và mật khẩu!"
    
    if len(password) < 6:
        return False, "Mật khẩu phải có độ dài tối thiểu từ 6 ký tự trở lên!"

    conn = get_connection()
    cursor = conn.cursor()
    try:
        pwd_hash = hash_password(password)
        cursor.execute("INSERT INTO users (username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
                       (username, pwd_hash, full_name, role))
        user_id = cursor.lastrowid
        
        deadline_str = (current_study_date() + datetime.timedelta(days=3)).strftime("%Y-%m-%d")
        
        cursor.execute("""
        INSERT INTO user_learning_data (user_id, streak_days, streak_lit, target_tier, start_date, deadline_date, daily_time_budget, sections_json, schedule_json, simulated_overdue, step)
        VALUES (?, 0, 0, 'tier_1', ?, ?, 2.0, '[]', '[]', 0, '1_input')
        """, (user_id, current_study_date().isoformat(), deadline_str))
        plans.ensure_schema(conn)
        
        conn.commit()
        return True, "Đăng ký tài khoản thành công! Bạn có thể đăng nhập ngay bây giờ."
    except sqlite3.IntegrityError:
        return False, f"Tên đăng nhập '{username}' đã tồn tại! Vui lòng chọn tên khác."
    finally:
        conn.close()

def login_user(username: str, password: str):
    username = username.strip().lower()
    conn = get_connection()
    cursor = conn.cursor()
    pwd_hash = hash_password(password)
    
    cursor.execute("""SELECT id, username, full_name, role
                      FROM users
                      WHERE username = ? AND password_hash = ? AND deleted_at IS NULL""",
                   (username, pwd_hash))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return True, dict(user)
    return False, "Tên đăng nhập hoặc mật khẩu không chính xác!"


def create_auth_session(user_id: int, lifetime_days: int = 30) -> str:
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    expires_at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=lifetime_days)
    conn = get_connection()
    conn.execute("DELETE FROM auth_sessions WHERE expires_at <= CURRENT_TIMESTAMP")
    conn.execute(
        "INSERT INTO auth_sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
        (token_hash, user_id, expires_at.isoformat()),
    )
    conn.commit()
    conn.close()
    return token


def get_user_by_session(token: str):
    if not token:
        return None
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    conn = get_connection()
    row = conn.execute(
        """SELECT u.id, u.username, u.full_name, u.role
           FROM auth_sessions AS s
           JOIN users AS u ON u.id = s.user_id
           WHERE s.token_hash = ? AND s.expires_at > CURRENT_TIMESTAMP
             AND u.deleted_at IS NULL""",
        (token_hash,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def revoke_auth_session(token: str):
    if not token:
        return
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    conn = get_connection()
    conn.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))
    conn.commit()
    conn.close()

def load_user_data(user_id: int):
    conn = get_connection()
    try:
        plans.ensure_user_plan(user_id, connection=conn)
        state = plans.load_plan_state(user_id, connection=conn)
        if state is not None:
            return state
        return None
    finally:
        conn.close()

def save_user_data(user_id: int, streak_days: int, streak_lit: bool, target_tier: str, 
                   deadline_date: datetime.date, daily_time_budget: float, 
                   sections: list, schedule: list, simulated_overdue: bool, step: str,
                   deadline_time: datetime.time = datetime.time(23, 59),
                   study_branch: str = "theory", study_status: str = "new",
                   document_text: str = "", timer_state: dict = None,
                   streak_last_credited_day: str = None, document_title: str = "",
                   assignment_text: str = "", plan_confirmed: bool = False,
                   start_date: datetime.date = None):
    conn = get_connection()
    try:
        state = {
            "streak_days": streak_days, "streak_lit": streak_lit,
            "target_tier": target_tier, "deadline_date": deadline_date,
            "daily_time_budget": daily_time_budget, "sections": sections,
            "schedule": schedule, "simulated_overdue": simulated_overdue,
            "step": step, "deadline_time": deadline_time,
            "study_branch": study_branch, "study_status": study_status,
            "document_text": document_text, "timer_state": timer_state or {},
            "streak_last_credited_day": streak_last_credited_day,
            "document_title": document_title, "assignment_text": assignment_text,
            "plan_confirmed": plan_confirmed, "start_date": start_date,
        }
        active = plans.get_active_plan(user_id, connection=conn)
        if active is None:
            plans.ensure_user_plan(user_id, connection=conn)
            active = plans.get_active_plan(user_id, connection=conn)
        if active is None:
            return
        plans.save_plan_state(active["id"], state, connection=conn)
        conn.commit()
    finally:
        conn.close()

# ------------------------------------------------------------------------------
# CÁC HÀM DÀNH RIÊNG CHO QUẢN TRỊ VIÊN (ADMIN FUNCTIONS)
# ------------------------------------------------------------------------------
def get_all_users_for_admin():
    """Lấy danh sách tất cả học viên và trạng thái học tập của họ"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT u.id, u.username, u.full_name, u.role, u.created_at,
           p.streak_days, p.streak_lit, p.target_tier, p.simulated_overdue, p.step,
           (SELECT COUNT(*) FROM plans WHERE user_id = u.id) AS plan_count,
           (SELECT COALESCE(SUM(daily_time_budget), 0) FROM plans WHERE user_id = u.id) AS plan_daily_budget_hours
    FROM users u
    LEFT JOIN active_plans ap ON u.id = ap.user_id
    LEFT JOIN plans p ON p.id = ap.plan_id
    WHERE u.deleted_at IS NULL
    ORDER BY u.id DESC
    """)
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return users

def delete_user_by_admin(user_id: int):
    """Move one account to the recycle bin while preserving its learning data."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT username, full_name, deleted_at FROM users WHERE id = ?",
        (user_id,),
    )
    u = cursor.fetchone()
    if not u:
        conn.close()
        return False, "Không tìm thấy tài khoản cần xóa."
    if u["username"] == "admin":
        conn.close()
        return False, "Không thể xóa tài khoản Quản trị viên gốc (admin)!"
    if u["deleted_at"]:
        conn.close()
        return False, "Tài khoản này đã nằm trong thùng rác."

    cursor.execute(
        "UPDATE users SET deleted_at = CURRENT_TIMESTAMP WHERE id = ?",
        (user_id,),
    )
    cursor.execute("DELETE FROM auth_sessions WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, f"Đã chuyển {u['full_name']} vào thùng rác. Dữ liệu vẫn được giữ nguyên."


def get_deleted_users_for_admin():
    """Return soft-deleted accounts that an admin can restore."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT u.id, u.username, u.full_name, u.role, u.created_at, u.deleted_at,
                  (SELECT COUNT(*) FROM plans WHERE user_id = u.id) AS plan_count
           FROM users AS u
           WHERE u.deleted_at IS NOT NULL AND u.username != 'admin'
           ORDER BY u.deleted_at DESC, u.id DESC"""
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def restore_user_by_admin(user_id: int):
    """Restore one account and all data preserved by soft deletion."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT full_name, deleted_at FROM users WHERE id = ? AND username != 'admin'",
        (user_id,),
    )
    user = cursor.fetchone()
    if not user:
        conn.close()
        return False, "Không tìm thấy tài khoản trong thùng rác."
    if not user["deleted_at"]:
        conn.close()
        return False, "Tài khoản này đang hoạt động, không cần khôi phục."
    cursor.execute("UPDATE users SET deleted_at = NULL WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, f"Đã khôi phục {user['full_name']} cùng toàn bộ dữ liệu học tập."

def reset_all_test_data_by_admin():
    """Xóa toàn bộ người dùng thử nghiệm, đưa hệ thống về trạng thái ban đầu sạch sẽ"""
    conn = get_connection()
    cursor = conn.cursor()
    # Giữ lại chỉ tài khoản admin
    cursor.execute("DELETE FROM plans WHERE user_id IN (SELECT id FROM users WHERE username != 'admin');")
    cursor.execute("DELETE FROM active_plans WHERE user_id IN (SELECT id FROM users WHERE username != 'admin');")
    cursor.execute("DELETE FROM user_learning_data WHERE user_id IN (SELECT id FROM users WHERE username != 'admin');")
    cursor.execute("DELETE FROM users WHERE username != 'admin';")
    conn.commit()
    conn.close()
    return True, "Đã dọn dẹp sạch toàn bộ tài khoản thử nghiệm thành công!"
