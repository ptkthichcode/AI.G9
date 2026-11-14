import sqlite3
import hashlib
import json
import os
import datetime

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
        deadline_date TEXT,
        daily_time_budget REAL DEFAULT 2.0,
        sections_json TEXT,
        schedule_json TEXT,
        simulated_overdue INTEGER DEFAULT 0,
        step TEXT DEFAULT '1_input',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    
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
        
        default_sections = json.dumps(get_default_sections(), ensure_ascii=False)
        default_schedule = json.dumps(get_default_schedule(), ensure_ascii=False)
        deadline_str = (datetime.date.today() + datetime.timedelta(days=3)).strftime("%Y-%m-%d")
        
        cursor.execute("""
        INSERT INTO user_learning_data (user_id, streak_days, streak_lit, target_tier, deadline_date, daily_time_budget, sections_json, schedule_json, simulated_overdue, step)
        VALUES (?, 5, 1, 'tier_1', ?, 2.5, ?, ?, 0, '3_workspace')
        """, (admin_id, deadline_str, default_sections, default_schedule))
    
    conn.commit()
    conn.close()

def get_default_sections():
    return [
        {"id": 1, "title": "Khái niệm Mạng Nơ-ron & Perceptron", "pages": "Trang 1-20", "difficulty": "Dễ", "duration": 30, "deducted": False},
        {"id": 2, "title": "Mạng nhiều tầng MLP & Forward Propagation", "pages": "Trang 21-45", "difficulty": "Trung bình", "duration": 60, "deducted": False},
        {"id": 3, "title": "Thuật toán Lan truyền ngược Backpropagation", "pages": "Trang 46-75", "difficulty": "Khó", "duration": 90, "deducted": False},
        {"id": 4, "title": "Kỹ thuật Regularization & Dropout chống Overfitting", "pages": "Trang 76-95", "difficulty": "Trung bình", "duration": 45, "deducted": False},
        {"id": 5, "title": "Kiến trúc Mạng Tích chập CNN cho Thị giác máy", "pages": "Trang 96-130", "difficulty": "Khó", "duration": 105, "deducted": False}
    ]

def get_default_schedule():
    return [
        {
            "id": "task_1",
            "day": 1,
            "date": "Hôm nay",
            "title": "Chương 2: Mạng Nơ-ron Nhiều Tầng MLP & Forward Propagation",
            "pages": "Trang 21 - 45 (Slide 15-30)",
            "duration": 60,
            "focus": "Hiểu cấu trúc tầng ẩn (hidden layer), phép nhân ma trận trọng số W và vector bias b.",
            "status": "pending",
            "checkout_verified": False
        },
        {
            "id": "task_2",
            "day": 2,
            "date": "Ngày mai",
            "title": "Chương 3: Thuật toán Lan truyền ngược Backpropagation",
            "pages": "Trang 46 - 75 (Slide 31-50)",
            "duration": 75,
            "focus": "Nắm vững cách tính sai số delta tầng ra và lan truyền ngược gradient về từng tầng ẩn.",
            "status": "pending",
            "checkout_verified": False
        },
        {
            "id": "task_3",
            "day": 3,
            "date": "Ngày 3",
            "title": "Chương 4: Regularization & Tối ưu hóa SGD/Adam",
            "pages": "Trang 76 - 95",
            "duration": 45,
            "focus": "Hiểu kỹ thuật L2 Regularization, cơ chế Dropout và phương pháp giảm thiểu Overfitting.",
            "status": "pending",
            "checkout_verified": False
        }
    ]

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
        
        default_sections = json.dumps(get_default_sections(), ensure_ascii=False)
        default_schedule = json.dumps(get_default_schedule(), ensure_ascii=False)
        deadline_str = (datetime.date.today() + datetime.timedelta(days=3)).strftime("%Y-%m-%d")
        
        cursor.execute("""
        INSERT INTO user_learning_data (user_id, streak_days, streak_lit, target_tier, deadline_date, daily_time_budget, sections_json, schedule_json, simulated_overdue, step)
        VALUES (?, 0, 0, 'tier_2', ?, 2.0, ?, ?, 0, '1_input')
        """, (user_id, deadline_str, default_sections, default_schedule))
        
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
    
    try:
        data["deadline_date"] = datetime.datetime.strptime(data["deadline_date"], "%Y-%m-%d").date()
    except Exception:
        data["deadline_date"] = datetime.date.today() + datetime.timedelta(days=3)
        
    return data

def save_user_data(user_id: int, streak_days: int, streak_lit: bool, target_tier: str, 
                   deadline_date: datetime.date, daily_time_budget: float, 
                   sections: list, schedule: list, simulated_overdue: bool, step: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    sections_json = json.dumps(sections, ensure_ascii=False)
    schedule_json = json.dumps(schedule, ensure_ascii=False)
    deadline_str = deadline_date.strftime("%Y-%m-%d")
    
    cursor.execute("""
    UPDATE user_learning_data
    SET streak_days = ?,
        streak_lit = ?,
        target_tier = ?,
        deadline_date = ?,
        daily_time_budget = ?,
        sections_json = ?,
        schedule_json = ?,
        simulated_overdue = ?,
        step = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE user_id = ?
    """, (streak_days, 1 if streak_lit else 0, target_tier, deadline_str, 
          daily_time_budget, sections_json, schedule_json, 
          1 if simulated_overdue else 0, step, user_id))
    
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
