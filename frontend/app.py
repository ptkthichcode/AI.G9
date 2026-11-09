import streamlit as st
import datetime
import time
import os
import sys

# Thêm thư mục hiện tại vào đường dẫn import
sys.path.append(os.path.dirname(__file__))
from auth_db import (
    init_db, register_user, login_user, 
    load_user_data, save_user_data,
    get_all_users_for_admin, delete_user_by_admin, reset_all_test_data_by_admin
)

# Khởi tạo cơ sở dữ liệu SQLite cục bộ (kèm tài khoản admin mặc định: admin / admin123)
init_db()

# ==============================================================================
# HỆ THỐNG LẬP LỊCH THÍCH ỨNG & CHỐNG TRÌ HOÃN TÍCH HỢP AI (PLANPULSE AI)
# ==============================================================================

st.set_page_config(
    page_title="PlanPulse AI - Lập Lịch Thích Ứng & Chống Trì Hoãn",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------------------------
# GIAO DIỆN HIỆN ĐẠI (CUSTOM DESIGN SYSTEM & CSS)
# ------------------------------------------------------------------------------
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
* { font-family: 'Plus Jakarta Sans', sans-serif; }

.hero-banner {
    background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 50%, #312E81 100%);
    padding: 22px 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px -5px rgba(30, 27, 75, 0.3);
}
.hero-title {
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.5px;
    margin: 0;
}
.hero-subtitle {
    font-size: 13px;
    color: #C7D2FE;
    margin-top: 4px;
    font-weight: 400;
}

/* User Profile Badge */
.user-profile-card {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.user-avatar {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    background: #4F46E5;
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 16px;
}

/* HUY HIỆU CHUỖI LỬA */
.streak-badge-active {
    background: linear-gradient(135deg, #FF6B00 0%, #FF3D00 100%);
    color: white;
    padding: 10px 18px;
    border-radius: 30px;
    font-weight: 800;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    box-shadow: 0 0 18px rgba(255, 107, 0, 0.5);
    border: 2px solid #FFA726;
    animation: pulseFire 2s infinite;
}
.streak-badge-zero {
    background: #F1F5F9;
    color: #475569;
    padding: 10px 18px;
    border-radius: 30px;
    font-weight: 700;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    border: 1px solid #CBD5E1;
}
.streak-badge-dead {
    background: #334155;
    color: #F87171;
    padding: 10px 18px;
    border-radius: 30px;
    font-weight: 700;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    border: 2px dashed #EF4444;
}

@keyframes pulseFire {
    0% { transform: scale(1); box-shadow: 0 0 12px rgba(255, 107, 0, 0.4); }
    50% { transform: scale(1.03); box-shadow: 0 0 22px rgba(255, 61, 0, 0.7); }
    100% { transform: scale(1); box-shadow: 0 0 12px rgba(255, 107, 0, 0.4); }
}

/* Thẻ gói mục tiêu */
.tier-card {
    border-radius: 16px;
    padding: 22px;
    background: #FFFFFF;
    border: 2px solid #E2E8F0;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.tier-card-active {
    border-color: #4F46E5 !important;
    background: #F5F3FF !important;
    box-shadow: 0 10px 20px -3px rgba(79, 70, 229, 0.15);
}
.tier-card-locked {
    background: #F8FAFC !important;
    border: 2px dashed #94A3B8 !important;
    color: #94A3B8 !important;
    cursor: not-allowed;
}

/* Huy hiệu */
.badge {
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    display: inline-block;
}
.badge-diff-hard { background: #FEE2E2; color: #991B1B; }
.badge-diff-med { background: #FEF3C7; color: #92400E; }
.badge-diff-easy { background: #DCFCE7; color: #166534; }
.badge-locked { background: #F1F5F9; color: #64748B; border: 1px solid #CBD5E1; }

/* Trạng thái task */
.task-pending {
    background: #FFFFFF;
    border-left: 5px solid #6366F1;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
    border-top: 1px solid #F1F5F9;
    border-right: 1px solid #F1F5F9;
    border-bottom: 1px solid #F1F5F9;
    box-shadow: 0 2px 4px rgba(0,0,0,0.03);
}
.task-completed {
    background: #F0FDF4;
    border-left: 5px solid #10B981;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
    border-top: 1px solid #BBF7D0;
    border-right: 1px solid #BBF7D0;
    border-bottom: 1px solid #BBF7D0;
}
.task-dead {
    background: #334155 !important;
    color: #E2E8F0 !important;
    border-left: 5px solid #EF4444 !important;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

/* Đồng hồ Pomodoro */
.timer-display {
    font-size: 56px;
    font-weight: 800;
    text-align: center;
    color: #4F46E5;
    letter-spacing: -1px;
    margin: 12px 0;
    font-feature-settings: "tnum";
    font-variant-numeric: tabular-nums;
}

/* Tra cứu */
.search-box {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #6366F1;
    border-radius: 12px;
    padding: 16px;
    margin-top: 12px;
}
</style>""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# QUẢN LÝ PHIÊN ĐĂNG NHẬP (USER SESSION)
# ------------------------------------------------------------------------------
if "current_user" not in st.session_state:
    st.session_state.current_user = None

def persist_current_user_state():
    """Hàm tự động lưu toàn bộ dữ liệu phiên của user vào Database SQLite"""
    if st.session_state.current_user:
        save_user_data(
            user_id=st.session_state.current_user["id"],
            streak_days=st.session_state.streak_days,
            streak_lit=st.session_state.streak_lit,
            target_tier=st.session_state.target_tier,
            deadline_date=st.session_state.deadline_date,
            daily_time_budget=st.session_state.daily_time_budget,
            sections=st.session_state.sections,
            schedule=st.session_state.schedule,
            simulated_overdue=st.session_state.simulated_overdue,
            step=st.session_state.step
        )

# ==============================================================================
# MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ (NẾU CHƯA ĐĂNG NHẬP)
# ==============================================================================
if st.session_state.current_user is None:
    st.markdown("""
    <div style="text-align:center; margin-top:20px; margin-bottom:30px;">
        <div style="background:#4F46E5; color:white; width:54px; height:54px; border-radius:16px; display:inline-flex; align-items:center; justify-content:center; font-weight:800; font-size:28px; box-shadow:0 8px 20px rgba(79,70,229,0.35);">⚡</div>
        <h1 style="color:#1E1B4B; margin-top:12px; margin-bottom:4px; font-weight:800;">PlanPulse AI</h1>
        <p style="color:#64748B; font-size:15px;">Hệ thống Lập lịch Thích ứng & Chống Trì hoãn Tích hợp AI</p>
    </div>
    """, unsafe_allow_html=True)

    c_auth1, c_auth2, c_auth3 = st.columns([1, 1.2, 1])
    with c_auth2:
        with st.container(border=True):
            tab_login, tab_register = st.tabs(["🔑 Đăng Nhập", "📝 Đăng Ký Tài Khoản"])
            
            with tab_login:
                st.markdown("#### Đăng nhập vào không gian học tập của bạn")
                with st.form("login_form"):
                    login_username = st.text_input("Tên đăng nhập:", placeholder="VD: admin hoặc sinhvien_01")
                    login_password = st.text_input("Mật khẩu:", type="password", placeholder="Nhập mật khẩu...")
                    submit_login = st.form_submit_button("Đăng nhập ngay ➔", type="primary", use_container_width=True)
                    
                    if submit_login:
                        success, res = login_user(login_username, login_password)
                        if success:
                            st.session_state.current_user = res
                            user_data = load_user_data(res["id"])
                            if user_data:
                                st.session_state.streak_days = user_data["streak_days"]
                                st.session_state.streak_lit = user_data["streak_lit"]
                                st.session_state.target_tier = user_data["target_tier"]
                                st.session_state.deadline_date = user_data["deadline_date"]
                                st.session_state.daily_time_budget = user_data["daily_time_budget"]
                                st.session_state.sections = user_data["sections"]
                                st.session_state.schedule = user_data["schedule"]
                                st.session_state.simulated_overdue = user_data["simulated_overdue"]
                                st.session_state.step = user_data["step"]
                            st.success(f"Chào mừng bạn trở lại, **{res['full_name']}**!")
                            time.sleep(0.8)
                            st.rerun()
                        else:
                            st.error(res)
                            
                st.caption("💡 *Tài khoản Quản trị viên mẫu:* Tên đăng nhập `admin` | Mật khẩu `admin123`")

            with tab_register:
                st.markdown("#### Tạo tài khoản mới để cá nhân hóa dữ liệu")
                with st.form("register_form"):
                    reg_fullname = st.text_input("Họ và tên:", placeholder="VD: Nguyễn Văn A")
                    reg_username = st.text_input("Tên đăng nhập mới:", placeholder="VD: sinhvien_01")
                    reg_pwd = st.text_input("Mật khẩu:", type="password", placeholder="Tối thiểu 6 ký tự")
                    reg_pwd_confirm = st.text_input("Xác nhận mật khẩu:", type="password", placeholder="Nhập lại mật khẩu")
                    submit_reg = st.form_submit_button("Tạo tài khoản mới ➔", type="primary", use_container_width=True)
                    
                    if submit_reg:
                        if reg_pwd != reg_pwd_confirm:
                            st.error("Mật khẩu xác nhận không trùng khớp!")
                        else:
                            success, msg = register_user(reg_username, reg_pwd, reg_fullname)
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)

        st.markdown("""
        <div style="background:#F8FAFC; border:1px solid #E2E8F0; padding:16px; border-radius:12px; margin-top:20px; font-size:13px; color:#475569;">
            🔒 <b>Bảo mật & Phân quyền dữ liệu:</b> Mỗi tài khoản sở hữu cơ sở dữ liệu riêng. Chuỗi lửa, bài tập và lịch trình được mã hóa và lưu trữ độc lập 100%.
        </div>
        """, unsafe_allow_html=True)
    st.stop()


# ==============================================================================
# PHẦN GIAO DIỆN CHÍNH KHI ĐÃ ĐĂNG NHẬP
# ==============================================================================

if "diagnostic_questions" not in st.session_state:
    st.session_state.diagnostic_questions = [
        {
            "id": 1, "sec_id": 1,
            "q": "Một Perceptron đơn tầng (Single-layer) KHÔNG THỂ phân loại được bài toán logic nào?",
            "options": ["Cổng AND", "Cổng OR", "Cổng XOR", "Cổng NAND"],
            "correct": 2
        },
        {
            "id": 2, "sec_id": 2,
            "q": "Hàm kích hoạt nào dưới đây giúp giải quyết triệt để hiện tượng triệt tiêu Gradient (Vanishing Gradient) ở miền dương?",
            "options": ["Sigmoid", "Tanh", "ReLU", "Step function"],
            "correct": 2
        },
        {
            "id": 3, "sec_id": 3,
            "q": "Trong thuật toán Backpropagation, việc tính toán Gradient của hàm mất mát theo từng trọng số dựa trên nguyên lý giải tích nào?",
            "options": ["Quy tắc chuỗi (Chain rule)", "Khai triển Taylor", "Tích phân Riemann", "Ma trận nghịch đảo"],
            "correct": 0
        }
    ]

def get_streak_html():
    if st.session_state.simulated_overdue:
        return '<div class="streak-badge-dead"><span style="font-size:22px;">💨</span><div><div style="font-size:14px; font-weight:800; line-height:1.1;">0 NGÀY (MẤT CHUỖI)</div><div style="font-size:10px; color:#CBD5E1;">ĐÃ BỊ DẬP TẮT (CHUYỂN XÁM)</div></div></div>'
    elif st.session_state.streak_lit and st.session_state.streak_days > 0:
        if st.session_state.streak_days == 1:
            title_text = "NGÀY 1: THẮP CHUỖI"
            sub_text = "ĐÃ KHỞI ĐẦU CHUỖI LỬA"
        else:
            title_text = f"{st.session_state.streak_days} NGÀY LIÊN TIẾP"
            sub_text = "LỬA ĐANG CHÁY RỰC"
            
        return f'<div class="streak-badge-active"><span style="font-size:22px;">🔥</span><div><div style="font-size:14px; font-weight:800; line-height:1.1;">{title_text}</div><div style="font-size:10px; opacity:0.95; font-weight:700;">{sub_text}</div></div></div>'
    else:
        return '<div class="streak-badge-zero"><span style="font-size:22px;">⚪</span><div><div style="font-size:14px; font-weight:800; line-height:1.1;">0 NGÀY (CHƯA THẮP LỬA)</div><div style="font-size:10px; color:#64748B;">HỌC XONG ĐỂ LÊN NGÀY 1</div></div></div>'

def render_top_banner(title, subtitle):
    html = f'<div class="hero-banner"><div class="hero-title">{title}</div><div class="hero-subtitle">{subtitle}</div></div>'
    st.markdown(html, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# THANH BÊN (SIDEBAR) VỚI QUYỀN ADMIN PORTAL
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""<div style="display:flex; align-items:center; gap:10px; margin-bottom:12px;">
<div style="background:#4F46E5; color:white; width:36px; height:36px; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:20px;">⚡</div>
<div><div style="font-weight:800; font-size:18px; color:#1E1B4B; line-height:1.2;">PlanPulse AI</div><div style="font-size:12px; color:#64748B;">Lập lịch thích ứng & Chống trì hoãn</div></div>
</div>""", unsafe_allow_html=True)
    
    current_u = st.session_state.current_user
    first_letter = current_u["full_name"][:1].upper() if current_u else "U"
    is_admin = (current_u.get("role") == "admin")
    
    role_badge = '<span class="badge" style="background:#FEF3C7; color:#B45309; margin-left:6px;">ADMIN</span>' if is_admin else '<span class="badge" style="background:#E0E7FF; color:#4338CA; margin-left:6px;">HỌC VIÊN</span>'
    
    st.markdown(f"""
    <div class="user-profile-card">
        <div class="user-avatar">{first_letter}</div>
        <div style="flex-grow:1; overflow:hidden;">
            <div style="font-weight:700; font-size:13px; color:#1E293B; display:flex; align-items:center;">
                {current_u['full_name']} {role_badge}
            </div>
            <div style="font-size:11px; color:#64748B;">@{current_u['username']}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚪 Đăng xuất tài khoản", use_container_width=True):
        persist_current_user_state()
        st.session_state.current_user = None
        st.rerun()

    st.markdown(get_streak_html(), unsafe_allow_html=True)
    st.write("---")

    nav_options = {
        "1_input": "📥 Bước 1: Nạp Tài Liệu & Đánh Giá",
        "2_feasibility": "⚖️ Bước 2: Cổng Khả Thi & Mục Tiêu",
        "3_workspace": "🎯 Bước 3: Không Gian Làm Việc",
        "4_discipline": "🛡️ Bước 4: Nghiệm Thu & Thích Ứng"
    }
    
    # NẾU LÀ ADMIN: THÊM TAB QUẢN TRỊ VIÊN
    if is_admin:
        nav_options["admin_portal"] = "👑 Quản Trị Hệ Thống (Admin)"

    if st.session_state.step not in nav_options:
        st.session_state.step = "1_input"

    current_idx = list(nav_options.keys()).index(st.session_state.step)
    choice = st.radio(
        "Quy trình làm việc:",
        options=list(nav_options.keys()),
        format_func=lambda x: nav_options[x],
        index=current_idx
    )
    if choice != st.session_state.step:
        st.session_state.step = choice
        persist_current_user_state()
        st.rerun()

    st.write("---")
    st.markdown("##### 🧪 Thử Nghiệm Chuỗi Lửa (Test Nhanh)")

    if st.button("⏩ Giả lập học tiếp (Tăng ngày 2, 3...)", use_container_width=True):
        st.session_state.streak_days += 1
        st.session_state.streak_lit = True
        st.session_state.simulated_overdue = False
        persist_current_user_state()
        st.rerun()

    if st.button("🚨 Giả lập Trì hoãn 24h (Dập tắt lửa)", use_container_width=True, type="secondary"):
        st.session_state.simulated_overdue = True
        st.session_state.streak_lit = False
        st.session_state.streak_days = 0
        for t in st.session_state.schedule:
            if t["day"] == 1 and t["status"] != "completed":
                t["status"] = "dead"
        st.session_state.step = "4_discipline"
        persist_current_user_state()
        st.rerun()

    if st.button("🔄 Đặt lại Ban đầu (0 ngày)", use_container_width=True):
        st.session_state.simulated_overdue = False
        st.session_state.streak_lit = False
        st.session_state.streak_days = 0
        for s in st.session_state.sections:
            s["deducted"] = False
        for t in st.session_state.schedule:
            t["status"] = "pending"
            t["checkout_verified"] = False
        st.session_state.target_tier = "tier_2"
        st.session_state.step = "1_input"
        persist_current_user_state()
        st.rerun()


# ==============================================================================
# TRANG DÀNH CHO ADMIN: QUẢN LÝ TẤT CẢ TÀI KHOẢN & DỮ LIỆU
# ==============================================================================
if st.session_state.step == "admin_portal" and is_admin:
    render_top_banner("👑 Bảng Điều Khiển Quản Trị Hệ Thống (Admin Portal)", "Giám sát toàn bộ học viên, quản lý tiến độ và xóa dữ liệu thử nghiệm sau khi kiểm thử xong.")

    all_users = get_all_users_for_admin()
    total_u = len(all_users)
    active_streak_count = sum(1 for u in all_users if (u.get("streak_days") or 0) > 0 and not u.get("simulated_overdue"))
    dead_streak_count = sum(1 for u in all_users if u.get("simulated_overdue"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tổng số tài khoản", f"{total_u}")
    m2.metric("Đang giữ Chuỗi Lửa 🔥", f"{active_streak_count}")
    m3.metric("Bị Chuyển Xám 💨", f"{dead_streak_count}")
    m4.metric("Tỷ lệ kỷ luật", f"{(active_streak_count/total_u*100 if total_u>0 else 0):.0f}%")

    st.write("---")
    st.markdown("#### 👥 Danh Sách Học Viên & Trạng Thái Học Tập")
    
    for u in all_users:
        u_streak = u.get("streak_days") or 0
        u_tier = u.get("target_tier") or "Chưa chọn"
        is_dead = u.get("simulated_overdue", 0)
        
        status_badge = '<span class="badge" style="background:#FEE2E2; color:#991B1B;">QUÁ HẠN 24H (CHUYỂN XÁM)</span>' if is_dead else (f'<span class="badge" style="background:#FEF3C7; color:#92400E;">🔥 CHUỖI {u_streak} NGÀY</span>' if u_streak > 0 else '<span class="badge badge-locked">CHƯA THẮP LỬA (0 NGÀY)</span>')
        
        with st.container(border=True):
            cu1, cu2, cu3, cu4 = st.columns([2, 1.5, 1.5, 1])
            with cu1:
                st.markdown(f"**{u['full_name']}** (`@{u['username']}`)")
                st.caption(f"ID #{u['id']} • Ngày tạo: {u['created_at']} • Quyền: `{u['role']}`")
            with cu2:
                st.markdown(f"**Chuỗi học tập:** {status_badge}", unsafe_allow_html=True)
            with cu3:
                st.markdown(f"**Mục tiêu:** `{u_tier}`")
            with cu4:
                if u["username"] != "admin":
                    if st.button("🗑️ Xóa", key=f"del_u_{u['id']}", use_container_width=True, type="secondary"):
                        ok, msg = delete_user_by_admin(u["id"])
                        if ok:
                            st.success(msg)
                            time.sleep(0.8)
                            st.rerun()
                        else:
                            st.error(msg)
                else:
                    st.caption("🔒 *Master Admin*")

    st.write("---")
    st.markdown("#### 🧹 Dọn Dẹp Dữ Liệu Thử Nghiệm (Cleanup & Reset)")
    st.caption("Sau khi kiểm thử xong hoặc trước khi bảo vệ trước giảng viên, bạn có thể xóa toàn bộ các tài khoản thử nghiệm để đưa cơ sở dữ liệu về trạng thái sạch sẽ ban đầu:")
    
    if st.button("⚠️ XÓA SẠCH TẤT CẢ TÀI KHOẢN THỬ NGHIỆM (CHỈ GIỮ LẠI ADMIN)", type="primary"):
        ok, msg = reset_all_test_data_by_admin()
        if ok:
            st.success(msg)
            time.sleep(1)
            st.rerun()


# ==============================================================================
# BƯỚC 1: NẠP TÀI LIỆU, BÓC TÁCH KNOWLEDGE MAP & QUIZ KHẤU TRỪ
# ==============================================================================
elif st.session_state.step == "1_input":
    render_top_banner("📥 Nạp Tài Liệu & Đánh Giá Năng Lực Ban Đầu", f"Xin chào {current_u['full_name']}, hãy thiết lập lộ trình học tập cá nhân hóa của bạn.")

    c_left, c_right = st.columns([1.1, 1], gap="large")

    with c_left:
        st.markdown("#### 1. Thiết lập Nhiệm vụ & Quỹ Thời Gian")
        
        mode_choice = st.segmented_control(
            "Mục tiêu hiện tại của bạn:",
            options=["Học & Ôn tập lý thuyết", "Chạy Deadline Dự án / Bài tập lớn"],
            default="Học & Ôn tập lý thuyết"
        )

        st.session_state.study_status = st.radio(
            "Trạng thái tiến độ bài học:",
            [
                "Mới bắt đầu (0%) - Chưa học gì, bắt đầu từ con số 0",
                "Đã có tiến độ một phần - Muốn kiểm tra để bỏ qua phần đã nắm vững",
                "Ôn tập lại - Tìm lỗ hổng kiến thức để tập trung vào phần còn yếu"
            ],
            index=1
        )

        st.markdown("##### 📁 Tài liệu học tập / Đề bài")
        uploaded = st.file_uploader("Kéo thả file PDF, Word hoặc Text vào đây:", type=["pdf", "docx", "txt", "md"])
        if uploaded:
            st.success(f" Đã phân tích thành công: **{uploaded.name}** ({uploaded.size // 1024} KB)")
        else:
            st.info("💡 Đang sử dụng giáo trình mẫu: **Trí Tuệ Nhân Tạo: Từ Perceptron Đến Mạng Nơ-ron Sâu (UET)**")

        c_d1, c_d2 = st.columns(2)
        with c_d1:
            st.session_state.deadline_date = st.date_input(
                "Hạn chót hoàn thành (Deadline):", 
                value=st.session_state.deadline_date,
                min_value=datetime.date.today()
            )
        with c_d2:
            st.session_state.daily_time_budget = st.slider(
                "Thời gian bạn có thể học mỗi ngày:", 
                min_value=0.5, max_value=8.0, value=st.session_state.daily_time_budget, step=0.5, format="%.1f giờ"
            )
        persist_current_user_state()

    with c_right:
        st.markdown("#### 2. Bản Đồ Cấu Trúc Bóc Tách (Knowledge Map)")
        st.caption("AI đã tự động chia nhỏ tài liệu thành các học phần độc lập kèm ước lượng thời gian:")

        total_mins = sum(s["duration"] for s in st.session_state.sections)
        rem_mins = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])

        for sec in st.session_state.sections:
            diff_class = "badge-diff-hard" if sec["difficulty"] == "Khó" else ("badge-diff-med" if sec["difficulty"] == "Trung bình" else "badge-diff-easy")
            is_done = sec["deducted"]

            st.markdown(f"""<div style="background:{'#F8FAFC' if is_done else '#FFFFFF'}; border:1px solid {'#CBD5E1' if is_done else '#E2E8F0'}; border-radius:12px; padding:12px 16px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">
<div>
<div style="font-weight:600; font-size:14px; color:{'#94A3B8; text-decoration:line-through;' if is_done else '#1E293B;'}">{sec['title']}</div>
<div style="font-size:12px; color:#64748B; margin-top:3px;">{sec['pages']} • ⏱️ {sec['duration']} phút đọc hiểu {'• ✅ <b style="color:#10B981">Đã khấu trừ</b>' if is_done else ''}</div>
</div>
<span class="badge {diff_class}">{sec['difficulty']}</span>
</div>""", unsafe_allow_html=True)

        m1, m2 = st.columns(2)
        m1.metric("Tổng dung lượng kiến thức", f"{total_mins} phút")
        m2.metric("Thời gian cần học thực tế", f"{rem_mins} phút", delta=f"-{total_mins - rem_mins} phút đã khấu trừ" if total_mins > rem_mins else None)

    st.write("---")

    if "Mới bắt đầu" in st.session_state.study_status:
        st.info("💡 Bạn đang ở chế độ **Mới bắt đầu**: Hệ thống giữ nguyên 100% tài liệu để xây dựng lộ trình đầy đủ từ nền tảng.")
        if st.button("Tiếp tục sang Bước 2: Kiểm tra Cổng Khả Thi ➔", type="primary", use_container_width=True):
            st.session_state.step = "2_feasibility"
            persist_current_user_state()
            st.rerun()
    else:
        st.markdown("### 📝 Quiz Chẩn Đoán Khấu Trừ (Diagnostic Assessment)")
        st.write("Hãy trả lời 3 câu hỏi nhanh dưới đây. **Nếu trả lời đúng, AI sẽ tự động gạch bỏ những chương bạn đã vững**, giúp bạn tiết kiệm thời gian học tập!")

        with st.form("quiz_form"):
            user_answers = {}
            for q in st.session_state.diagnostic_questions:
                st.markdown(f"**Câu {q['id']}:** {q['q']}")
                user_answers[q["id"]] = st.radio(
                    f"Chọn đáp án cho câu {q['id']}:",
                    range(len(q["options"])),
                    format_func=lambda i, opt=q["options"]: opt[i],
                    key=f"user_q_{q['id']}",
                    label_visibility="collapsed"
                )
                st.write("")

            submit_quiz = st.form_submit_button("Nộp bài Đánh giá & Cập nhật Lộ trình ➔", type="primary", use_container_width=True)
            if submit_quiz:
                passed_count = 0
                for q in st.session_state.diagnostic_questions:
                    if user_answers[q["id"]] == q["correct"]:
                        passed_count += 1
                        for sec in st.session_state.sections:
                            if sec["id"] == q["sec_id"]:
                                sec["deducted"] = True
                
                st.success(f"🎉 Xuất sắc! Bạn đã vượt qua {passed_count}/{len(st.session_state.diagnostic_questions)} câu. Các phần tương ứng đã được tự động khấu trừ khỏi lịch học.")
                persist_current_user_state()
                time.sleep(1)
                st.session_state.step = "2_feasibility"
                st.rerun()


# ==============================================================================
# BƯỚC 2: CỔNG THỰC TẾ & LỰA CHỌN GÓI MỤC TIÊU (FEASIBILITY GATE)
# ==============================================================================
elif st.session_state.step == "2_feasibility":
    render_top_banner("⚖️ Cổng Thực Tế & Lựa Chọn Mục Tiêu Phù Hợp", "Ngăn chặn việc đặt mục tiêu ảo tưởng dẫn đến dồn việc và bỏ cuộc. Bảo vệ chuỗi tập trung của bạn.")

    days_left = max(1, (st.session_state.deadline_date - datetime.date.today()).days)
    T_avail = days_left * st.session_state.daily_time_budget * 60
    T_min = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])
    load_ratio = (T_min / T_avail * 100) if T_avail > 0 else 100
    is_locked = (T_min > T_avail)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Thời gian cần học (Tmin)", f"{T_min} phút")
    c2.metric("Quỹ thời gian có sẵn (Tavail)", f"{T_avail:.0f} phút")
    c3.metric("Số ngày còn lại", f"{days_left} ngày")
    c4.metric(
        "Tải nhận thức", 
        f"{load_ratio:.0f}%", 
        delta="Quá tải!" if is_locked else "Vừa sức", 
        delta_color="inverse" if is_locked else "normal"
    )

    st.write("---")

    if is_locked:
        st.error(f"""
        ⚠️ **CẢNH BÁO VƯỢT TẢI NHẬN THỨC (FEASIBILITY GATE):**  
        Tổng thời gian tối thiểu ({T_min} phút) đã **vượt quá quỹ thời gian bạn có** ({T_avail:.0f} phút).  
        👉 **Hệ thống tự động khóa gói Mức 1 (A/A+)** để chống học dồn, bảo vệ chuỗi học tập không bị đứt đoạn. Bạn có thể chọn gói **Mức 2 (Pareto)** hoặc **Mức 3 (MVP)**.
        """)
    else:
        st.success("✅ **ĐIỀU KIỆN KHẢ THI HOÀN TOÀN TỐT:** Bạn có đủ thời gian để chinh phục mọi thang điểm mục tiêu!")

    st.markdown("#### Chọn Gói Lộ Trình Mục Tiêu:")

    t1, t2, t3 = st.columns(3, gap="medium")

    # MỨC 1
    with t1:
        if is_locked:
            st.markdown(f"""<div class="tier-card tier-card-locked">
<div>
<span class="badge badge-locked">ĐÃ KHÓA CỨNG</span>
<h3 style="color:#94A3B8; margin-top:8px;">🏆 Mức 1: Xuất Sắc (A / A+)</h3>
<p style="font-size:13px; color:#94A3B8;">Yêu cầu tối thiểu {T_min} phút. Quỹ thời gian hiện tại không đủ an toàn.</p>
<hr style="border-color:#E2E8F0;">
<ul style="font-size:12px; color:#94A3B8; padding-left:18px;">
<li>Học 100% giáo trình & chứng minh toán học</li>
<li>Luyện tập toàn bộ bài tập nâng cao</li>
<li>Lịch ôn ngắt quãng (Spaced Repetition)</li>
</ul>
</div>
</div>""", unsafe_allow_html=True)
            st.button("Không thể chọn (Quá tải)", disabled=True, key="btn_lock1", use_container_width=True)
        else:
            is_active = (st.session_state.target_tier == "tier_1")
            st.markdown(f"""<div class="tier-card {'tier-card-active' if is_active else ''}">
<div>
<span class="badge badge-diff-easy">KHẢ THI 100%</span>
<h3 style="color:#1E1B4B; margin-top:8px;">🏆 Mức 1: Xuất Sắc (A / A+)</h3>
<p style="font-size:13px; color:#475569;">Dành cho mục tiêu điểm 9.0–10.0, nắm vững toàn diện bản chất tri thức.</p>
<hr>
<ul style="font-size:13px; color:#334155; padding-left:18px;">
<li>Học 100% lý thuyết và chi tiết chứng minh</li>
<li>Làm toàn bộ bài tập lớn và case-study nâng cao</li>
<li>Ôn tập ngắt quãng giữ trí nhớ dài hạn</li>
</ul>
</div>
</div>""", unsafe_allow_html=True)
            if st.button("Chọn Gói Mức 1 (A/A+)", type="primary" if is_active else "secondary", use_container_width=True):
                st.session_state.target_tier = "tier_1"
                persist_current_user_state()
                st.rerun()

    # MỨC 2: PARETO
    with t2:
        is_active = (st.session_state.target_tier == "tier_2")
        st.markdown(f"""<div class="tier-card {'tier-card-active' if is_active else ''}">
<div>
<span class="badge" style="background:#E0E7FF; color:#4338CA;">KHUYÊN DÙNG NHẤT</span>
<h3 style="color:#1E1B4B; margin-top:8px;">⚖️ Mức 2: Tối Ưu (B / Khá - Giỏi)</h3>
<p style="font-size:13px; color:#475569;">Áp dụng nguyên lý Pareto 80/20: Dành 70% thời gian cho các mục quan trọng nhất.</p>
<hr>
<ul style="font-size:13px; color:#334155; padding-left:18px;">
<li>Tập trung vào phần chiếm 70–80% điểm đề thi</li>
<li>Lược bỏ các chứng minh toán rườm rà không bắt buộc</li>
<li>Tiến độ chuẩn: 45–60 phút tập trung mỗi ngày</li>
</ul>
</div>
</div>""", unsafe_allow_html=True)
        if st.button("Chọn Gói Mức 2 (Pareto)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_2"
            persist_current_user_state()
            st.rerun()

    # MỨC 3: MVP
    with t3:
        is_active = (st.session_state.target_tier == "tier_3")
        st.markdown(f"""<div class="tier-card {'tier-card-active' if is_active else ''}">
<div>
<span class="badge badge-diff-med">TỐC CHIẾN</span>
<h3 style="color:#1E1B4B; margin-top:8px;">🛡️ Mức 3: Chống Cháy (MVP / Qua Môn)</h3>
<p style="font-size:13px; color:#475569;">Giải pháp cứu cánh khi quỹ thời gian quá hạn hẹp, đảm bảo chắc chắn qua môn.</p>
<hr>
<ul style="font-size:13px; color:#334155; padding-left:18px;">
<li>Cheat-sheet tóm tắt nhanh công thức & từ khóa then chốt</li>
<li>Lộ trình đọc rút gọn: chỉ 20–30 phút/ngày</li>
<li>Tối ưu hóa điểm số để không bị điểm liệt</li>
</ul>
</div>
</div>""", unsafe_allow_html=True)
        if st.button("Chọn Gói Mức 3 (MVP)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_3"
            persist_current_user_state()
            st.rerun()

    st.write("---")
    c_back, c_forward = st.columns([1, 1])
    with c_back:
        if st.button("⬅️ Quay lại Bước 1: Nạp tài liệu"):
            st.session_state.step = "1_input"
            persist_current_user_state()
            st.rerun()
    with c_forward:
        if st.button("Bắt đầu Không Gian Học Tập ➔", type="primary", use_container_width=True):
            st.session_state.step = "3_workspace"
            persist_current_user_state()
            st.rerun()


# ==============================================================================
# BƯỚC 3: KHÔNG GIAN HỌC TẬP TẬP TRUNG (ZERO-DISTRACTION WORKSPACE)
# ==============================================================================
elif st.session_state.step == "3_workspace":
    render_top_banner("🎯 Không Gian Làm Việc Tập Trung (Zero-Distraction)", "Hoàn thành bài học hôm nay và vượt qua kiểm tra nghiệm thu để chính thức thắp sáng chuỗi lửa!")

    col_tasks, col_tools = st.columns([1.1, 0.9], gap="large")

    with col_tasks:
        st.markdown("#### 📋 Lộ Trình Công Việc Theo Ngày")
        
        for task in st.session_state.schedule:
            status = task.get("status", "pending")
            if status == "dead":
                card_class = "task-dead"
                status_icon = "🛑 [BỎ DỞ QUÁ HẠN 24H - ĐÃ ĐÓNG BĂNG]"
            elif status == "completed":
                card_class = "task-completed"
                day_label = "NGÀY 1 (THẮP CHUỖI)" if st.session_state.streak_days == 1 else f"{st.session_state.streak_days} NGÀY LIÊN TIẾP"
                status_icon = f"🔥 [ĐÃ HOÀN THÀNH - {day_label}]"
            else:
                card_class = "task-pending"
                if st.session_state.streak_days == 0:
                    status_icon = f"📌 [{task['date'].upper()}] - HOÀN THÀNH ĐỂ THẮP SÁNG NGÀY 1"
                else:
                    status_icon = f"📌 [{task['date'].upper()}] - HOÀN THÀNH ĐỂ NÂNG LÊN {st.session_state.streak_days + 1} NGÀY"

            st.markdown(f"""<div class="{card_class}">
<div style="font-size:12px; font-weight:700; color:{'#FCA5A5' if status=='dead' else ('#059669' if status=='completed' else '#4F46E5')};">{status_icon}</div>
<div style="font-size:16px; font-weight:700; margin:4px 0;">{task['title']}</div>
<div style="font-size:13px; color:#475569; margin-bottom:6px;">📖 <b>Phạm vi:</b> {task['pages']} | ⏱️ <b>Thời lượng:</b> {task['duration']} phút</div>
<div style="font-size:13px; background:rgba(0,0,0,0.02); padding:8px; border-radius:8px;">🎯 <b>Trọng tâm:</b> {task['focus']}</div>
</div>""", unsafe_allow_html=True)

        st.write("")
        if st.button("Đi tới Nghiệm thu Chấm công để thắp lửa ➔", type="primary", use_container_width=True):
            st.session_state.step = "4_discipline"
            persist_current_user_state()
            st.rerun()

    with col_tools:
        st.markdown("#### ⏱️ Đồng Hồ Pomodoro 25 Phút")
        with st.container(border=True):
            st.markdown('<div class="timer-display">25:00</div>', unsafe_allow_html=True)
            st.caption("<div style='text-align:center;'>Chu kỳ tiêu chuẩn: 25 phút tập trung sâu + 5 phút giải lao.</div>", unsafe_allow_html=True)
            
            p_cols = st.columns(3)
            with p_cols[0]:
                start_pomo = st.button("▶️ Bắt đầu", use_container_width=True, type="primary")
            with p_cols[1]:
                pause_pomo = st.button("⏸️ Tạm dừng", use_container_width=True)
            with p_cols[2]:
                reset_pomo = st.button("🔄 Đặt lại", use_container_width=True)

            if start_pomo:
                p_bar = st.progress(0)
                status_msg = st.empty()
                status_msg.info("Đang đếm ngược phiên làm việc... Hãy tập trung để chuẩn bị thắp lửa!")
                for i in range(1, 101, 20):
                    time.sleep(0.1)
                    p_bar.progress(i)
                status_msg.success("🎉 Xuất sắc! Bạn vừa hoàn thành 1 phiên Pomodoro tập trung sâu!")
                st.balloons()

        st.write("")
        st.markdown("#### 🔍 Tra Cứu Nhanh Tại Chỗ (Zero-Distraction Search)")
        st.caption("Gõ từ khóa bạn chưa hiểu rõ. AI sẽ trích xuất định nghĩa cô đọng dưới 80 từ ngay từ tài liệu:")

        query_term = st.text_input("Gõ thuật ngữ (Ví dụ: ReLU, Backpropagation, Overfitting, Gradient):", placeholder="Nhập từ khóa...")
        
        definitions = {
            "relu": "<b>Hàm kích hoạt ReLU (Rectified Linear Unit):</b> Công thức f(x) = max(0, x). Cho phép nơ-ron học phi tuyến với tốc độ tính toán cực nhanh, đồng thời triệt tiêu hoàn toàn vấn đề suy giảm đạo hàm (Vanishing Gradient) ở miền dương.",
            "backpropagation": "<b>Thuật toán Lan truyền ngược (Backpropagation):</b> Cơ chế cập nhật trọng số dựa trên Quy tắc chuỗi (Chain Rule). Tính gradient của hàm mất mát đối với từng trọng số từ tầng ra ngược về các tầng ẩn để cực tiểu hóa sai số.",
            "overfitting": "<b>Hiện tượng Quá khớp (Overfitting):</b> Mô hình học quá sát nhiễu của tập huấn luyện (training set), dẫn tới độ chính xác cực cao trên tập train nhưng sai số lớn khi dự đoán dữ liệu mới (test set). Khắc phục bằng Dropout hoặc Regularization.",
            "gradient": "<b>Gradient Descent (Hạ độ dốc):</b> Thuật toán tối ưu hóa điều chỉnh trọng số W theo hướng ngược với vector đạo hàm riêng của hàm mất mát: W = W - alpha * dL/dW (với alpha là learning rate)."
        }

        if query_term:
            q_clean = query_term.strip().lower()
            found = False
            for key, desc in definitions.items():
                if key in q_clean:
                    st.markdown(f"""<div class="search-box">
<div style="font-weight:700; color:#1E1B4B; margin-bottom:4px;">📖 Trích xuất cô đọng (&lt; 80 từ):</div>
<div style="font-size:13px; color:#334155; line-height:1.5;">{desc}</div>
</div>""", unsafe_allow_html=True)
                    found = True
                    break
            if not found:
                st.markdown(f"""<div class="search-box">
<div style="font-weight:700; color:#1E1B4B; margin-bottom:4px;">📖 Trích xuất cô đọng:</div>
<div style="font-size:13px; color:#334155;"><b>{query_term}:</b> Khái niệm thuộc học phần AI. AI khuyến nghị đọc thêm tại mục tương ứng trong tài liệu để nắm chắc nguyên lý.</div>
</div>""", unsafe_allow_html=True)


# ==============================================================================
# BƯỚC 4: NGHIỆM THU KỶ LUẬT & CƠ CHẾ CHUYỂN XÁM THÍCH ỨNG
# ==============================================================================
elif st.session_state.step == "4_discipline":
    render_top_banner("🛡️ Nghiệm Thu Kỷ Luật & Chuỗi Lửa Học Tập", "Vượt qua bài kiểm tra để thắp lửa. Nếu trì hoãn, ngọn lửa sẽ chuyển xám và tái lập lịch an toàn.")

    has_dead_tasks = any(t.get("status") == "dead" for t in st.session_state.schedule)

    # KỊCH BẢN TRÌ HOÃN: CHUỖI LỬA BỊ DẬP TẮT (CHUYỂN XÁM)
    if has_dead_tasks or st.session_state.simulated_overdue or (not st.session_state.streak_lit and st.session_state.simulated_overdue):
        st.markdown("""<div style="background:#1E293B; border-left:6px solid #EF4444; border-radius:16px; padding:22px; color:white; margin-bottom:20px;">
<div style="display:flex; align-items:center; gap:12px;">
<span style="font-size:36px;">💨</span>
<div>
<h3 style="margin:0; font-size:20px; color:#F87171;">CHUỖI LỬA ĐÃ BỊ DẬP TẮT (CHUYỂN XÁM)!</h3>
<p style="margin:4px 0 0 0; font-size:13px; color:#CBD5E1;">Bạn đã trì hoãn quá 24 giờ không hoàn thành nhiệm vụ. Chuỗi lửa đã rơi về <b>0 NGÀY</b> và toàn bộ lộ trình cũ đã bị đóng băng!</p>
</div>
</div>
</div>""", unsafe_allow_html=True)

        col_freeze, col_adapt = st.columns([1, 1], gap="large")

        with col_freeze:
            st.markdown("#### 💀 Nhiệm vụ bị đóng băng (Dead Task):")
            for t in st.session_state.schedule:
                if t.get("status") == "dead":
                    st.markdown(f"""<div class="task-dead">
<div style="font-weight:700; font-size:15px; color:#FCA5A5;">❌ {t['title']}</div>
<div style="font-size:13px; margin-top:4px;">Phạm vi: {t['pages']} | Trạng thái: <b>ĐÃ ĐÓNG BĂNG TRO TÀN</b></div>
</div>""", unsafe_allow_html=True)

            st.warning("⚠️ **Hệ quả trì hoãn:** Bỏ lỡ 1 ngày làm mất chuỗi lửa tích lũy và thu hẹp quỹ thời gian còn lại.")

        with col_adapt:
            st.markdown("#### 🔄 Cơ Chế Tái Lập Lịch & Cơ Hội Thắp Lại Lửa:")
            st.write("Thay vì dồn việc Ngày 1 sang Ngày 2 làm bạn ngợp bỏ cuộc, AI sẽ tự động:")
            st.markdown("""
            1. **Ép hạ bậc mục tiêu:** Tự động điều chỉnh về **Mức 2 (Pareto)** hoặc **Mức 3 (MVP Tốc Chiến)**.
            2. **Gọt tỉa kiến thức:** Giữ lại 60% phần cốt lõi nhất để đảm bảo qua môn an toàn.
            3. **Khởi động lại chuỗi:** Chuỗi về 0 ngày. Bạn sẽ **học buổi đầu tiên và vượt qua kiểm tra để thắp lại Ngày 1!**
            """)

            if st.button("🚀 KÍCH HOẠT TÁI LẬP LỊCH THÍCH ỨNG (BẮT ĐẦU LẠI CHUỖI)", type="primary", use_container_width=True):
                for t in st.session_state.schedule:
                    if t.get("status") == "dead":
                        t["status"] = "pending"
                        t["title"] = f"{t['title']} (Đã rút gọn Pareto)"
                        t["duration"] = 35
                st.session_state.simulated_overdue = False
                st.session_state.streak_lit = False
                st.session_state.streak_days = 0
                st.session_state.target_tier = "tier_3"
                persist_current_user_state()
                st.success("✅ ĐÃ TÁI CẤU TRÚC LỘ TRÌNH THÀNH CÔNG! Mục tiêu điều chỉnh về Mức 3 (MVP). Hãy học xong bài học để thắp lại ngọn lửa Ngày 1!")
                time.sleep(1.5)
                st.session_state.step = "3_workspace"
                st.rerun()

    else:
        target_next_day = st.session_state.streak_days + 1
        st.markdown(f"""<div style="background:#FFF7ED; border:1px solid #FFEDD5; border-left:5px solid #F97316; border-radius:12px; padding:16px; margin-bottom:20px;">
<div style="font-weight:700; color:#C2410C; font-size:16px;">🔥 THẮP SÁNG NGỌN LỬA HỌC TẬP HÔM NAY</div>
<div style="font-size:13px; color:#9A3412; margin-top:2px;">
{'Bạn chưa có chuỗi lửa (0 ngày). Vượt qua bài kiểm tra hôm nay để <b>chính thức thắp sáng ngọn lửa NGÀY 1!</b>' if st.session_state.streak_days == 0 else f'Bạn đang duy trì chuỗi <b>{st.session_state.streak_days} ngày</b>. Trả lời đúng để nâng chuỗi lên <b>{target_next_day} ngày liên tiếp!</b>'}
</div>
</div>""", unsafe_allow_html=True)

        task_today = st.session_state.schedule[0]

        with st.container(border=True):
            st.markdown(f"**Nhiệm vụ cần nghiệm thu:** `{task_today['title']}` ({task_today['pages']})")
            
            with st.form("checkout_verification"):
                st.markdown("**Câu hỏi kiểm chứng (AI Verification Question):**")
                st.write("Nếu khởi tạo tất cả các trọng số $W$ bằng 0 trong mạng nơ-ron nhiều tầng, hiện tượng gì sẽ xảy ra?")

                ans_user = st.radio(
                    "Chọn câu trả lời đúng:",
                    [
                        "A. Mô hình sẽ hội tụ nhanh hơn gấp đôi",
                        "B. Hiện tượng đối xứng (Symmetry Problem): Mọi nơ-ron trong cùng một tầng ẩn sẽ học đặc trưng giống hệt nhau",
                        "C. Hàm mất mát sẽ luôn tiến về giá trị âm vô cùng",
                        "D. Không có ảnh hưởng gì, đây là chuẩn thực hành tốt"
                    ]
                )

                btn_label = "🔥 Xác thực & Bắt Đầu Thắp Chuỗi Ngày 1 ➔" if st.session_state.streak_days == 0 else f"🔥 Xác thực & Tăng Chuỗi Lên {target_next_day} Ngày Liên Tiếp ➔"
                btn_confirm = st.form_submit_button(btn_label, type="primary", use_container_width=True)
                if btn_confirm:
                    if "B. Hiện tượng đối xứng" in ans_user:
                        task_today["status"] = "completed"
                        task_today["checkout_verified"] = True
                        st.session_state.streak_days += 1
                        st.session_state.streak_lit = True
                        persist_current_user_state()
                        if st.session_state.streak_days == 1:
                            st.success("🎉 CHÚC MỪNG! Đáp án chính xác 100%. Bạn đã chính thức thắp sáng NGÀY 1: THẮP CHUỖI! 🔥")
                        else:
                            st.success(f"🎉 CHÚC MỪNG! Đáp án chính xác 100%. Bạn đã nâng chuỗi lửa lên {st.session_state.streak_days} NGÀY LIÊN TIẾP! 🔥🔥🔥")
                        st.balloons()
                    else:
                        st.error("❌ Câu trả lời chưa chính xác. AI phát hiện bạn chưa nắm vững phần này. Vui lòng đọc lại trước khi nghiệm thu!")

        if task_today.get("status") == "completed":
            header_text = "🔥 NGÀY 1: THẮP CHUỖI THÀNH CÔNG!" if st.session_state.streak_days == 1 else f"🔥 CHUỖI LỬA ĐẠT MỐC {st.session_state.streak_days} NGÀY LIÊN TIẾP!"
            st.markdown(f"""<div class="task-completed">
<div style="font-weight:800; color:#059669; font-size:17px;">{header_text}</div>
<div style="font-size:13px; color:#065F46; margin-top:4px;">Bạn đã hoàn thành xuất sắc bài học hôm nay. Hãy duy trì ngọn lửa này vào ngày mai nhé!</div>
</div>""", unsafe_allow_html=True)
            
            if st.button("Quay lại Không Gian Học Tập ➔"):
                st.session_state.step = "3_workspace"
                persist_current_user_state()
                st.rerun()
