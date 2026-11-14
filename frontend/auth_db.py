import sqlite3
import hashlib
import json
import os
import datetime
import secrets
from core.schedule_logic import current_study_date

DB_PATH = os.path.join(os.path.dirname(__file__), "app_data.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str) -> str:
    salt = "PlanPulseAI_2026_SecureSalt"
    return hashlib.sha256((password + salt).encode('utf-8')).hexdigest()

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Bảng người dùng (có thêm role: 'admin' hoặc 'student')
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT DEFAULT 'student',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # Kiểm tra xem cột role đã có chưa (cho trường hợp db cũ)
    cursor.execute("PRAGMA table_info(users)")
    columns = [col["name"] for col in cursor.fetchall()]
    if "role" not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'student';")
    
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
    
    # Tạo sẵn tài khoản ADMIN mặc định nếu chưa tồn tại
    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    admin_user = cursor.fetchone()
    if not admin_user:
        admin_hash = hash_password("admin123")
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
    
    cursor.execute("SELECT id, username, full_name, role FROM users WHERE username = ? AND password_hash = ?",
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
           WHERE s.token_hash = ? AND s.expires_at > CURRENT_TIMESTAMP""",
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
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_learning_data WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    
    data = dict(row)
    data["sections"] = json.loads(data["sections_json"])
    data["schedule"] = json.loads(data["schedule_json"])
    data["streak_lit"] = bool(data["streak_lit"])
    data["simulated_overdue"] = bool(data["simulated_overdue"])
    data["plan_confirmed"] = bool(data.get("plan_confirmed", False))
    data.setdefault("deadline_time", "23:59")
    data.setdefault("study_branch", "theory")
    data.setdefault("study_status", "new")
    data.setdefault("document_text", "")
    data.setdefault("document_title", "")
    data.setdefault("assignment_text", "")
    data.setdefault("streak_last_credited_day", None)
    try:
        data["timer_state"] = json.loads(data.get("timer_state_json") or "{}")
    except (TypeError, json.JSONDecodeError):
        data["timer_state"] = {}
    
    try:
        data["deadline_date"] = datetime.datetime.strptime(data["deadline_date"], "%Y-%m-%d").date()
    except Exception:
        data["deadline_date"] = current_study_date() + datetime.timedelta(days=3)
    try:
        data["start_date"] = datetime.date.fromisoformat(data.get("start_date") or "")
    except (TypeError, ValueError):
        data["start_date"] = next(
            (
                datetime.date.fromisoformat(str(task["scheduled_date"]))
                for task in data["schedule"]
                if isinstance(task, dict) and task.get("scheduled_date")
            ),
            current_study_date(),
        )
        
    return data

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
    cursor = conn.cursor()
    
    sections_json = json.dumps(sections, ensure_ascii=False)
    schedule_json = json.dumps(schedule, ensure_ascii=False)
    deadline_str = deadline_date.strftime("%Y-%m-%d")
    start_date_str = (
        start_date.strftime("%Y-%m-%d") if start_date is not None else None
    )
    deadline_time_str = deadline_time.strftime("%H:%M")
    timer_state_json = json.dumps(timer_state or {}, ensure_ascii=False)
    
    cursor.execute("""
    UPDATE user_learning_data
    SET streak_days = ?,
        streak_lit = ?,
        target_tier = ?,
        start_date = COALESCE(?, start_date),
        deadline_date = ?,
        deadline_time = ?,
        daily_time_budget = ?,
        sections_json = ?,
        schedule_json = ?,
        simulated_overdue = ?,
        step = ?,
        study_branch = ?,
        study_status = ?,
        document_text = ?,
        timer_state_json = ?,
        streak_last_credited_day = ?,
        document_title = ?,
        assignment_text = ?,
        plan_confirmed = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE user_id = ?
    """, (streak_days, 1 if streak_lit else 0, target_tier, start_date_str, deadline_str,
          deadline_time_str, daily_time_budget, sections_json, schedule_json,
          1 if simulated_overdue else 0, step, study_branch, study_status,
          document_text, timer_state_json, streak_last_credited_day, document_title,
          assignment_text, 1 if plan_confirmed else 0, user_id))
    
    conn.commit()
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
           d.streak_days, d.streak_lit, d.target_tier, d.simulated_overdue, d.step
    FROM users u
    LEFT JOIN user_learning_data d ON u.id = d.user_id
    ORDER BY u.id DESC
    """)
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return users

def delete_user_by_admin(user_id: int):
    """Xóa 1 người dùng và toàn bộ dữ liệu học tập của họ"""
    conn = get_connection()
    cursor = conn.cursor()
    # Kiểm tra không cho xóa tài khoản master admin
    cursor.execute("SELECT username FROM users WHERE id = ?", (user_id,))
    u = cursor.fetchone()
    if u and u["username"] == "admin":
        conn.close()
        return False, "Không thể xóa tài khoản Quản trị viên gốc (admin)!"
    
    cursor.execute("DELETE FROM user_learning_data WHERE user_id = ?", (user_id,))
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, f"Đã xóa vĩnh viễn người dùng ID #{user_id} thành công!"

def reset_all_test_data_by_admin():
    """Xóa toàn bộ người dùng thử nghiệm, đưa hệ thống về trạng thái ban đầu sạch sẽ"""
    conn = get_connection()
    cursor = conn.cursor()
    # Giữ lại chỉ tài khoản admin
    cursor.execute("DELETE FROM user_learning_data WHERE user_id IN (SELECT id FROM users WHERE username != 'admin');")
    cursor.execute("DELETE FROM users WHERE username != 'admin';")
    conn.commit()
    conn.close()
    return True, "Đã dọn dẹp sạch toàn bộ tài khoản thử nghiệm thành công!"
