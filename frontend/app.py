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

# Khởi tạo cơ sở dữ liệu SQLite cục bộ
init_db()

# ==============================================================================
# PLANPULSE AI - NỀN TẢNG LẬP LỊCH THÍCH ỨNG & CHỐNG TRÌ HOÃN
# Giao diện chuẩn mực SaaS tối giản, chuyên nghiệp (Tuân thủ PROJECT_RULES.md)
# ==============================================================================

st.set_page_config(
    page_title="PlanPulse AI",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------------------------
# HỆ THỐNG GIAO DIỆN CHUẨN MỰC TỐI GIẢN (MINIMALIST DESIGN SYSTEM)
# ------------------------------------------------------------------------------
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
* { font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }

/* Tiêu đề trang chính */
.main-banner {
    background: #0F172A;
    border: 1px solid #1E293B;
    padding: 24px 28px;
    border-radius: 12px;
    color: #FFFFFF;
    margin-bottom: 24px;
}
.main-title {
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.3px;
    margin: 0;
    color: #F8FAFC;
}
.main-desc {
    font-size: 13px;
    color: #94A3B8;
    margin-top: 4px;
    line-height: 1.5;
}

/* User Card Sidebar */
.user-info-box {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 14px;
}
.user-name {
    font-weight: 700;
    font-size: 13px;
    color: #0F172A;
}
.user-role {
    font-size: 11px;
    color: #64748B;
    margin-top: 2px;
}

/* Chuỗi học tập tối giản (Không Emoji) */
.streak-pill-active {
    background: #F0FDF4;
    border: 1px solid #86EFAC;
    color: #166534;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.3px;
    display: inline-block;
    text-transform: uppercase;
}
.streak-pill-zero {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    color: #64748B;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    display: inline-block;
}
.streak-pill-dead {
    background: #FEF2F2;
    border: 1px solid #FCA5A5;
    color: #991B1B;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    display: inline-block;
}

/* Thẻ Mục tiêu */
.tier-box {
    border-radius: 12px;
    padding: 20px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    height: 100%;
}
.tier-box-active {
    border: 2px solid #2563EB !important;
    background: #F8FAFC !important;
}
.tier-box-locked {
    background: #F8FAFC !important;
    border: 1px dashed #CBD5E1 !important;
    color: #94A3B8 !important;
}

/* Huy hiệu trạng thái */
.tag {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    display: inline-block;
}
.tag-hard { background: #FEF2F2; color: #991B1B; border: 1px solid #FEE2E2; }
.tag-med { background: #FFFBEB; color: #92400E; border: 1px solid #FEF3C7; }
.tag-easy { background: #F0FDF4; color: #166534; border: 1px solid #DCFCE7; }

/* Thẻ công việc */
.task-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #3B82F6;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}
.task-card-done {
    background: #F0FDF4;
    border: 1px solid #DCFCE7;
    border-left: 4px solid #10B981;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}
.task-card-dead {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-left: 4px solid #EF4444;
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
    color: #64748B;
}

/* Đồng hồ số */
.timer-text {
    font-size: 52px;
    font-weight: 800;
    text-align: center;
    color: #0F172A;
    letter-spacing: -1px;
    margin: 12px 0;
    font-variant-numeric: tabular-nums;
}
</style>""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# QUẢN LÝ PHIÊN NGƯỜI DÙNG
# ------------------------------------------------------------------------------
if "current_user" not in st.session_state:
    st.session_state.current_user = None

def persist_current_user_state():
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
# MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ
# ==============================================================================
if st.session_state.current_user is None:
    st.markdown("""
    <div style="text-align:center; margin-top:30px; margin-bottom:24px;">
        <h2 style="color:#0F172A; font-weight:800; margin-bottom:4px; letter-spacing:-0.5px;">PlanPulse AI</h2>
        <p style="color:#64748B; font-size:14px;">Hệ thống lập lịch thích ứng và chống trì hoãn học tập</p>
    </div>
    """, unsafe_allow_html=True)

    _, c_auth, _ = st.columns([1, 1.1, 1])
    with c_auth:
        with st.container(border=True):
            tab_login, tab_register = st.tabs(["Đăng Nhập", "Đăng Ký Tài Khoản"])
            
            with tab_login:
                with st.form("login_form"):
                    login_username = st.text_input("Tên đăng nhập:", placeholder="Nhập tên đăng nhập...")
                    login_password = st.text_input("Mật khẩu:", type="password", placeholder="Nhập mật khẩu...")
                    submit_login = st.form_submit_button("Đăng nhập", type="primary", use_container_width=True)
                    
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
                            st.success(f"Xác thực thành công: {res['full_name']}")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(res)

            with tab_register:
                with st.form("register_form"):
                    reg_fullname = st.text_input("Họ và tên:", placeholder="Nhập họ và tên...")
                    reg_username = st.text_input("Tên đăng nhập mới:", placeholder="Tên tài khoản không dấu...")
                    reg_pwd = st.text_input("Mật khẩu:", type="password", placeholder="Tối thiểu 6 ký tự...")
                    reg_pwd_confirm = st.text_input("Xác nhận mật khẩu:", type="password", placeholder="Nhập lại mật khẩu...")
                    submit_reg = st.form_submit_button("Tạo tài khoản", type="primary", use_container_width=True)
                    
                    if submit_reg:
                        if reg_pwd != reg_pwd_confirm:
                            st.error("Mật khẩu xác nhận không trùng khớp.")
                        else:
                            success, msg = register_user(reg_username, reg_pwd, reg_fullname)
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
    st.stop()


# ==============================================================================
# GIAO DIỆN CHÍNH KHI ĐÃ ĐĂNG NHẬP
# ==============================================================================

if "diagnostic_questions" not in st.session_state:
    st.session_state.diagnostic_questions = [
        {
            "id": 1, "sec_id": 1,
            "q": "Một Perceptron đơn tầng (Single-layer) không thể giải quyết được bài toán logic nào?",
            "options": ["Cổng AND", "Cổng OR", "Cổng XOR", "Cổng NAND"],
            "correct": 2
        },
        {
            "id": 2, "sec_id": 2,
            "q": "Hàm kích hoạt nào giúp giải quyết vấn đề triệt tiêu Gradient (Vanishing Gradient) ở miền dương?",
            "options": ["Sigmoid", "Tanh", "ReLU", "Step function"],
            "correct": 2
        },
        {
            "id": 3, "sec_id": 3,
            "q": "Thuật toán Backpropagation tính gradient theo từng trọng số dựa trên nguyên lý giải tích nào?",
            "options": ["Quy tắc chuỗi (Chain rule)", "Khai triển Taylor", "Tích phân Riemann", "Ma trận nghịch đảo"],
            "correct": 0
        }
    ]

def get_streak_badge_html():
    if st.session_state.simulated_overdue:
        return '<span class="streak-pill-dead">Chuỗi gián đoạn: 0 ngày</span>'
    elif st.session_state.streak_lit and st.session_state.streak_days > 0:
        if st.session_state.streak_days == 1:
            return '<span class="streak-pill-active">Ngày 1: Thắp chuỗi</span>'
        else:
            return f'<span class="streak-pill-active">Chuỗi kỷ luật: {st.session_state.streak_days} ngày liên tiếp</span>'
    else:
        return '<span class="streak-pill-zero">Chuỗi học tập: 0 ngày</span>'

def render_banner(title, description):
    st.markdown(f"""
    <div class="main-banner">
        <div class="main-title">{title}</div>
        <div class="main-desc">{description}</div>
    </div>
    """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# THANH ĐIỀU HƯỚNG BÊN TRÁI (SIDEBAR)
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="font-weight:800; font-size:18px; color:#0F172A; margin-bottom:12px; letter-spacing:-0.3px;">
        PlanPulse AI
    </div>
    """, unsafe_allow_html=True)
    
    current_u = st.session_state.current_user
    is_admin = (current_u.get("role") == "admin")
    role_label = "Quản trị viên" if is_admin else "Học viên"
    
    st.markdown(f"""
    <div class="user-info-box">
        <div class="user-name">{current_u['full_name']}</div>
        <div class="user-role">@{current_u['username']} • {role_label}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(get_streak_badge_html(), unsafe_allow_html=True)
    st.write("")

    if st.button("Đăng xuất", use_container_width=True):
        persist_current_user_state()
        st.session_state.current_user = None
        st.rerun()

    st.write("---")

    nav_options = {
        "1_input": "1. Đánh giá ban đầu",
        "2_feasibility": "2. Phân tích mục tiêu",
        "3_workspace": "3. Không gian học tập",
        "4_discipline": "4. Nghiệm thu & Lịch trình"
    }
    
    if is_admin:
        nav_options["admin_portal"] = "Quản trị hệ thống"

    if st.session_state.step not in nav_options:
        st.session_state.step = "1_input"

    current_idx = list(nav_options.keys()).index(st.session_state.step)
    choice = st.radio(
        "Điều hướng quy trình:",
        options=list(nav_options.keys()),
        format_func=lambda x: nav_options[x],
        index=current_idx
    )
    if choice != st.session_state.step:
        st.session_state.step = choice
        persist_current_user_state()
        st.rerun()


# ==============================================================================
# TRANG QUẢN TRỊ HỆ THỐNG (CHỈ DÀNH CHO ADMIN)
# ==============================================================================
if st.session_state.step == "admin_portal" and is_admin:
    render_banner("Quản Trị Hệ Thống", "Kiểm soát tài khoản người dùng, giám sát tiến độ và dọn dẹp dữ liệu học tập.")

    all_users = get_all_users_for_admin()
    total_u = len(all_users)
    active_streak_count = sum(1 for u in all_users if (u.get("streak_days") or 0) > 0 and not u.get("simulated_overdue"))
    dead_streak_count = sum(1 for u in all_users if u.get("simulated_overdue"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tổng tài khoản", f"{total_u}")
    m2.metric("Đang duy trì chuỗi", f"{active_streak_count}")
    m3.metric("Bị gián đoạn 24h", f"{dead_streak_count}")
    m4.metric("Tỷ lệ tuân thủ", f"{(active_streak_count/total_u*100 if total_u>0 else 0):.0f}%")

    st.write("---")
    st.markdown("#### Danh sách tài khoản trong cơ sở dữ liệu")
    
    for u in all_users:
        u_streak = u.get("streak_days") or 0
        u_tier = u.get("target_tier") or "Chưa cấu hình"
        is_dead = u.get("simulated_overdue", 0)
        
        status_text = "Gián đoạn 24h" if is_dead else (f"Chuỗi: {u_streak} ngày" if u_streak > 0 else "0 ngày")
        
        with st.container(border=True):
            cu1, cu2, cu3, cu4 = st.columns([2, 1.5, 1.5, 1])
            with cu1:
                st.markdown(f"**{u['full_name']}** (`@{u['username']}`)")
                st.caption(f"ID #{u['id']} • Ngày tạo: {u['created_at']} • Quyền: {u['role']}")
            with cu2:
                st.write(f"Trạng thái: **{status_text}**")
            with cu3:
                st.write(f"Mục tiêu: `{u_tier}`")
            with cu4:
                if u["username"] != "admin":
                    if st.button("Xóa tài khoản", key=f"del_u_{u['id']}", use_container_width=True):
                        ok, msg = delete_user_by_admin(u["id"])
                        if ok:
                            st.success(msg)
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error(msg)
                else:
                    st.caption("Quản trị gốc")

    st.write("---")
    st.markdown("#### Công cụ kiểm thử & Dọn dẹp dữ liệu")
    
    c_ad1, c_ad2 = st.columns(2)
    with c_ad1:
        st.markdown("**Kiểm thử cơ chế gián đoạn 24h:**")
        if st.button("Kích hoạt trạng thái quá hạn 24h cho tài khoản hiện tại", use_container_width=True):
            st.session_state.simulated_overdue = True
            st.session_state.streak_lit = False
            st.session_state.streak_days = 0
            for t in st.session_state.schedule:
                if t["day"] == 1 and t["status"] != "completed":
                    t["status"] = "dead"
            persist_current_user_state()
            st.success("Đã kích hoạt trạng thái quá hạn. Chuyển sang Bước 4 để xem cơ chế thích ứng.")
            
    with c_ad2:
        st.markdown("**Dọn dẹp tài khoản thử nghiệm:**")
        if st.button("Xóa sạch toàn bộ tài khoản học viên (Giữ lại Admin)", type="primary", use_container_width=True):
            ok, msg = reset_all_test_data_by_admin()
            if ok:
                st.success(msg)
                time.sleep(0.8)
                st.rerun()


# ==============================================================================
# BƯỚC 1: ĐÁNH GIÁ ĐẦU VÀO & BÓC TÁCH TRI THỨC
# ==============================================================================
elif st.session_state.step == "1_input":
    render_banner("Đánh Giá Ban Đầu & Bóc Tách Khối Lượng", "Hệ thống phân tích tài liệu học tập, bóc tách cấu trúc và kiểm tra kiến thức để loại trừ các phần đã nắm vững.")

    c_left, c_right = st.columns([1.1, 1], gap="large")

    with c_left:
        st.markdown("#### 1. Thiết lập kế hoạch")
        
        mode_choice = st.segmented_control(
            "Hình thức học tập:",
            options=["Học lý thuyết môn học", "Thực hiện đồ án / Bài tập lớn"],
            default="Học lý thuyết môn học"
        )

        st.session_state.study_status = st.radio(
            "Tiến độ hiện tại của bạn:",
            [
                "Mới bắt đầu (0%) - Học từ đầu, giữ nguyên toàn bộ lộ trình",
                "Đã có nền tảng - Làm bài kiểm tra để khấu trừ nội dung đã biết",
                "Ôn tập lại - Kiểm tra lỗ hổng kiến thức để tập trung phần còn yếu"
            ],
            index=1
        )

        st.markdown("##### Tài liệu học tập")
        uploaded = st.file_uploader("Tải tài liệu định dạng PDF, Word hoặc Text:", type=["pdf", "docx", "txt", "md"])
        if uploaded:
            st.success(f"Đã nạp file: {uploaded.name} ({uploaded.size // 1024} KB)")
        else:
            st.info("Tài liệu chuẩn: Trí Tuệ Nhân Tạo - Nhập môn Học sâu và Mạng Nơ-ron")

        c_d1, c_d2 = st.columns(2)
        with c_d1:
            st.session_state.deadline_date = st.date_input(
                "Thời hạn hoàn thành:", 
                value=st.session_state.deadline_date,
                min_value=datetime.date.today()
            )
        with c_d2:
            st.session_state.daily_time_budget = st.slider(
                "Quỹ thời gian học mỗi ngày (giờ):", 
                min_value=0.5, max_value=8.0, value=st.session_state.daily_time_budget, step=0.5, format="%.1f giờ"
            )
        persist_current_user_state()

    with c_right:
        st.markdown("#### 2. Bản đồ cấu trúc học tập (Knowledge Map)")
        st.caption("Các học phần được bóc tách độc lập kèm thời lượng đọc hiểu ước tính:")

        total_mins = sum(s["duration"] for s in st.session_state.sections)
        rem_mins = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])

        for sec in st.session_state.sections:
            tag_class = "tag-hard" if sec["difficulty"] == "Khó" else ("tag-med" if sec["difficulty"] == "Trung bình" else "tag-easy")
            is_done = sec["deducted"]

            st.markdown(f"""
            <div style="background:{'#F8FAFC' if is_done else '#FFFFFF'}; border:1px solid {'#E2E8F0'}; border-radius:8px; padding:12px 14px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:600; font-size:13px; color:{'#94A3B8; text-decoration:line-through;' if is_done else '#0F172A;'}">
                        {sec['title']}
                    </div>
                    <div style="font-size:11px; color:#64748B; margin-top:2px;">
                        {sec['pages']} • Thời lượng: {sec['duration']} phút {'(Đã khấu trừ)' if is_done else ''}
                    </div>
                </div>
                <span class="tag {tag_class}">{sec['difficulty']}</span>
            </div>
            """, unsafe_allow_html=True)

        m1, m2 = st.columns(2)
        m1.metric("Tổng thời lượng lý thuyết", f"{total_mins} phút")
        m2.metric("Thời lượng cần học", f"{rem_mins} phút", delta=f"-{total_mins - rem_mins} phút đã khấu trừ" if total_mins > rem_mins else None)

    st.write("---")

    if "Mới bắt đầu" in st.session_state.study_status:
        st.info("Chế độ học từ đầu: Giữ nguyên 100% tài liệu để xây dựng nền tảng vững chắc.")
        if st.button("Tiếp tục sang phân tích mục tiêu", type="primary", use_container_width=True):
            st.session_state.step = "2_feasibility"
            persist_current_user_state()
            st.rerun()
    else:
        st.markdown("#### Bài kiểm tra chẩn đoán đầu vào")
        st.write("Trả lời các câu hỏi dưới đây để hệ thống tự động khấu trừ những phần kiến thức bạn đã nắm vững:")

        with st.form("quiz_form"):
            user_answers = {}
            for q in st.session_state.diagnostic_questions:
                st.markdown(f"**Câu {q['id']}:** {q['q']}")
                user_answers[q["id"]] = st.radio(
                    f"Đáp án câu {q['id']}:",
                    range(len(q["options"])),
                    format_func=lambda i, opt=q["options"]: opt[i],
                    key=f"user_q_{q['id']}",
                    label_visibility="collapsed"
                )
                st.write("")

            submit_quiz = st.form_submit_button("Nộp bài đánh giá & Cập nhật lộ trình", type="primary", use_container_width=True)
            if submit_quiz:
                passed_count = 0
                for q in st.session_state.diagnostic_questions:
                    if user_answers[q["id"]] == q["correct"]:
                        passed_count += 1
                        for sec in st.session_state.sections:
                            if sec["id"] == q["sec_id"]:
                                sec["deducted"] = True
                
                st.success(f"Kết quả: Trả lời đúng {passed_count}/{len(st.session_state.diagnostic_questions)} câu. Hệ thống đã khấu trừ các phần tương ứng.")
                persist_current_user_state()
                time.sleep(0.8)
                st.session_state.step = "2_feasibility"
                st.rerun()


# ==============================================================================
# BƯỚC 2: PHÂN TÍCH TẢI NHẬN THỨC & LỰA CHỌN MỤC TIÊU
# ==============================================================================
elif st.session_state.step == "2_feasibility":
    render_banner("Phân Tích Cổng Khả Thi & Xác Định Mục Tiêu", "So sánh thời lượng học tối thiểu với quỹ thời gian thực tế để thiết lập mục tiêu vừa sức, tránh quá tải.")

    days_left = max(1, (st.session_state.deadline_date - datetime.date.today()).days)
    T_avail = days_left * st.session_state.daily_time_budget * 60
    T_min = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])
    load_ratio = (T_min / T_avail * 100) if T_avail > 0 else 100
    is_locked = (T_min > T_avail)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Thời lượng cần học (Tmin)", f"{T_min} phút")
    c2.metric("Thời lượng có sẵn (Tavail)", f"{T_avail:.0f} phút")
    c3.metric("Số ngày còn lại", f"{days_left} ngày")
    c4.metric(
        "Chỉ số tải nhận thức", 
        f"{load_ratio:.0f}%", 
        delta="Quá tải" if is_locked else "Phù hợp", 
        delta_color="inverse" if is_locked else "normal"
    )

    st.write("---")

    if is_locked:
        st.error(f"""
        Cảnh báo quá tải nhận thức: Thời lượng học cần thiết ({T_min} phút) đã vượt quá quỹ thời gian sẵn có ({T_avail:.0f} phút).  
        Hệ thống tự động khóa gói Mức 1 (Xuất sắc) để đảm bảo tiến độ khả thi. Bạn có thể chọn gói Mức 2 (Tối ưu) hoặc Mức 3 (Cơ bản).
        """)
    else:
        st.success("Điều kiện khả thi đạt chuẩn: Quỹ thời gian đáp ứng tốt tất cả các gói mục tiêu.")

    st.markdown("#### Lựa chọn gói mục tiêu học tập")

    t1, t2, t3 = st.columns(3, gap="medium")

    # MỨC 1
    with t1:
        if is_locked:
            st.markdown(f"""
            <div class="tier-box tier-box-locked">
                <span class="tag tag-hard">ĐÃ KHÓA</span>
                <h4 style="margin:8px 0; color:#94A3B8;">Mức 1: Xuất Sắc (A / A+)</h4>
                <p style="font-size:12px; line-height:1.4;">Yêu cầu tối thiểu {T_min} phút. Quỹ thời gian hiện tại không đáp ứng an toàn.</p>
                <hr style="border-color:#E2E8F0;">
                <ul style="font-size:12px; padding-left:16px;">
                    <li>100% nội dung lý thuyết và chứng minh</li>
                    <li>Làm toàn bộ bài tập nâng cao</li>
                    <li>Lịch ôn ngắt quãng</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            st.button("Không khả thi", disabled=True, key="btn_lock1", use_container_width=True)
        else:
            is_active = (st.session_state.target_tier == "tier_1")
            st.markdown(f"""
            <div class="tier-box {'tier-box-active' if is_active else ''}">
                <span class="tag tag-easy">KHẢ THI</span>
                <h4 style="margin:8px 0; color:#0F172A;">Mức 1: Xuất Sắc (A / A+)</h4>
                <p style="font-size:12px; color:#475569; line-height:1.4;">Làm chủ kiến thức toàn diện, hướng tới điểm số tối đa.</p>
                <hr style="border-color:#E2E8F0;">
                <ul style="font-size:12px; color:#334155; padding-left:16px;">
                    <li>100% nội dung lý thuyết và bài tập</li>
                    <li>Ôn tập chuyên sâu các phần nâng cao</li>
                    <li>Thời lượng: 2 - 3 giờ mỗi ngày</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Chọn Mức 1 (Xuất sắc)", type="primary" if is_active else "secondary", use_container_width=True):
                st.session_state.target_tier = "tier_1"
                persist_current_user_state()
                st.rerun()

    # MỨC 2: PARETO
    with t2:
        is_active = (st.session_state.target_tier == "tier_2")
        st.markdown(f"""
        <div class="tier-box {'tier-box-active' if is_active else ''}">
            <span class="tag tag-med">KHUYẾN NGHỊ</span>
            <h4 style="margin:8px 0; color:#0F172A;">Mức 2: Tối Ưu (B / Khá - Giỏi)</h4>
            <p style="font-size:12px; color:#475569; line-height:1.4;">Áp dụng nguyên lý Pareto: Dành 70% thời gian cho kiến thức trọng tâm.</p>
            <hr style="border-color:#E2E8F0;">
            <ul style="font-size:12px; color:#334155; padding-left:16px;">
                <li>Tập trung vào phần chiếm 70% điểm thi</li>
                <li>Lược bỏ các chứng minh toán phức tạp</li>
                <li>Tiến độ: 45 - 60 phút mỗi ngày</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Mức 2 (Tối ưu)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_2"
            persist_current_user_state()
            st.rerun()

    # MỨC 3: MVP
    with t3:
        is_active = (st.session_state.target_tier == "tier_3")
        st.markdown(f"""
        <div class="tier-box {'tier-box-active' if is_active else ''}">
            <span class="tag tag-easy">CƠ BẢN</span>
            <h4 style="margin:8px 0; color:#0F172A;">Mức 3: Cơ Bản (Đạt Yêu Cầu)</h4>
            <p style="font-size:12px; color:#475569; line-height:1.4;">Giải pháp khi quỹ thời gian hạn chế, đảm bảo nắm chắc các khái niệm cốt lõi.</p>
            <hr style="border-color:#E2E8F0;">
            <ul style="font-size:12px; color:#334155; padding-left:16px;">
                <li>Khung khái niệm và công thức cô đọng</li>
                <li>Lộ trình tinh gọn: 25 - 35 phút mỗi ngày</li>
                <li>Đảm bảo đạt chuẩn đầu ra học phần</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Mức 3 (Cơ bản)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_3"
            persist_current_user_state()
            st.rerun()

    st.write("---")
    c_back, c_forward = st.columns([1, 1])
    with c_back:
        if st.button("Quay lại đánh giá"):
            st.session_state.step = "1_input"
            persist_current_user_state()
            st.rerun()
    with c_forward:
        if st.button("Bắt đầu không gian học tập", type="primary", use_container_width=True):
            st.session_state.step = "3_workspace"
            persist_current_user_state()
            st.rerun()


# ==============================================================================
# BƯỚC 3: KHÔNG GIAN HỌC TẬP TẬP TRUNG
# ==============================================================================
elif st.session_state.step == "3_workspace":
    render_banner("Không Gian Học Tập Tập Trung", "Xem lộ trình trong ngày, sử dụng đồng hồ tập trung và tra cứu thuật ngữ trực tiếp mà không cần mở tab mới.")

    col_tasks, col_tools = st.columns([1.1, 0.9], gap="large")

    with col_tasks:
        st.markdown("#### Kế hoạch học tập theo ngày")
        
        for task in st.session_state.schedule:
            status = task.get("status", "pending")
            if status == "dead":
                card_class = "task-card-dead"
                status_label = "Quá hạn 24 giờ - Cần tái cấu trúc"
            elif status == "completed":
                card_class = "task-card-done"
                status_label = "Đã hoàn thành & xác thực"
            else:
                card_class = "task-card"
                status_label = f"Nhiệm vụ {task['date'].lower()}"

            st.markdown(f"""
            <div class="{card_class}">
                <div style="font-size:11px; font-weight:700; text-transform:uppercase; color:{'#DC2626' if status=='dead' else ('#166534' if status=='completed' else '#2563EB')};">
                    {status_label}
                </div>
                <div style="font-size:15px; font-weight:700; margin:4px 0; color:#0F172A;">{task['title']}</div>
                <div style="font-size:12px; color:#475569; margin-bottom:6px;">
                    Phạm vi: {task['pages']} • Thời lượng: {task['duration']} phút
                </div>
                <div style="font-size:12px; color:#334155; line-height:1.4;">
                    <strong>Trọng tâm:</strong> {task['focus']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("Đi tới nghiệm thu cuối ngày", type="primary", use_container_width=True):
            st.session_state.step = "4_discipline"
            persist_current_user_state()
            st.rerun()

    with col_tools:
        st.markdown("#### Đồng hồ tập trung 25 phút")
        with st.container(border=True):
            st.markdown('<div class="timer-text">25:00</div>', unsafe_allow_html=True)
            st.caption("<div style='text-align:center;'>Chu kỳ: 25 phút làm việc sâu + 5 phút nghỉ ngơi ngắn.</div>", unsafe_allow_html=True)
            
            p_cols = st.columns(3)
            with p_cols[0]:
                start_pomo = st.button("Bắt đầu", use_container_width=True, type="primary")
            with p_cols[1]:
                pause_pomo = st.button("Tạm dừng", use_container_width=True)
            with p_cols[2]:
                reset_pomo = st.button("Đặt lại", use_container_width=True)

            if start_pomo:
                p_bar = st.progress(0)
                status_msg = st.empty()
                status_msg.info("Đang đếm ngược chu kỳ làm việc...")
                for i in range(1, 101, 20):
                    time.sleep(0.1)
                    p_bar.progress(i)
                status_msg.success("Hoàn thành chu kỳ 25 phút.")

        st.write("")
        st.markdown("#### Tra cứu thuật ngữ tại chỗ")
        st.caption("Trích xuất định nghĩa cô đọng dưới 80 từ từ giáo trình:")

        query_term = st.text_input("Nhập từ khóa (Ví dụ: ReLU, Backpropagation, Overfitting, Gradient):", placeholder="Gõ từ khóa...")
        
        definitions = {
            "relu": "Hàm kích hoạt ReLU (Rectified Linear Unit): Công thức f(x) = max(0, x). Cho phép nơ-ron học phi tuyến với tốc độ tính toán nhanh, đồng thời triệt tiêu hiện tượng vanishing gradient ở miền dương.",
            "backpropagation": "Thuật toán Lan truyền ngược (Backpropagation): Cập nhật trọng số dựa trên Quy tắc chuỗi (Chain Rule). Tính gradient của hàm mất mát đối với từng trọng số từ tầng ra ngược về các tầng ẩn.",
            "overfitting": "Hiện tượng Quá khớp (Overfitting): Mô hình học quá sát nhiễu của tập huấn luyện, dẫn tới độ chính xác cao trên tập train nhưng sai số lớn khi dự đoán dữ liệu mới. Khắc phục bằng Dropout hoặc Regularization.",
            "gradient": "Hạ độ dốc (Gradient Descent): Thuật toán tối ưu hóa điều chỉnh trọng số W theo hướng ngược với vector đạo hàm riêng của hàm mất mát: W = W - alpha * dL/dW."
        }

        if query_term:
            q_clean = query_term.strip().lower()
            found = False
            for key, desc in definitions.items():
                if key in q_clean:
                    st.markdown(f"""
                    <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-left:3px solid #2563EB; border-radius:6px; padding:12px; margin-top:8px; font-size:13px; color:#334155; line-height:1.5;">
                        <strong>Định nghĩa:</strong> {desc}
                    </div>
                    """, unsafe_allow_html=True)
                    found = True
                    break
            if not found:
                st.markdown(f"""
                <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-left:3px solid #64748B; border-radius:6px; padding:12px; margin-top:8px; font-size:13px; color:#334155;">
                    <strong>{query_term}:</strong> Khái niệm học thuật được đề cập trong tài liệu môn học.
                </div>
                """, unsafe_allow_html=True)


# ==============================================================================
# BƯỚC 4: NGHIỆM THU KỶ LUẬT & TÁI LẬP LỊCH THÍCH ỨNG
# ==============================================================================
elif st.session_state.step == "4_discipline":
    render_banner("Nghiệm Thu Kỷ Luật & Lộ Trình Thích Ứng", "Xác thực việc hoàn thành nhiệm vụ để duy trì chuỗi học tập. Tự động tính toán lại lộ trình khi phát hiện gián đoạn.")

    has_dead_tasks = any(t.get("status") == "dead" for t in st.session_state.schedule)

    # TRƯỜNG HỢP GIÁN ĐOẠN 24H
    if has_dead_tasks or st.session_state.simulated_overdue:
        st.markdown("""
        <div style="background:#FEF2F2; border:1px solid #FCA5A5; border-radius:10px; padding:18px; margin-bottom:20px;">
            <div style="font-weight:700; color:#991B1B; font-size:15px;">Phát hiện gián đoạn học tập quá 24 giờ</div>
            <div style="font-size:13px; color:#7F1D1D; margin-top:4px;">
                Nhiệm vụ Ngày 1 chưa được nghiệm thu đúng hạn. Toàn bộ lộ trình cũ đã được đóng băng để tránh dồn ép công việc. Chuỗi kỷ luật trở về 0 ngày.
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_f, col_a = st.columns([1, 1], gap="large")

        with col_f:
            st.markdown("#### Nhiệm vụ bị đóng băng")
            for t in st.session_state.schedule:
                if t.get("status") == "dead":
                    st.markdown(f"""
                    <div class="task-card-dead">
                        <div style="font-weight:700; color:#991B1B; font-size:14px;">{t['title']}</div>
                        <div style="font-size:12px; margin-top:3px;">Phạm vi: {t['pages']} • Trạng thái: Đã đóng băng</div>
                    </div>
                    """, unsafe_allow_html=True)

        with col_a:
            st.markdown("#### Giải pháp thích ứng của hệ thống")
            st.write("Để tránh quá tải khi tiếp tục, hệ thống sẽ tự động:")
            st.markdown("""
            - Điều chỉnh mục tiêu về mức an toàn (Mức 3 - Cơ bản).
            - Tinh gọn 40% nội dung nâng cao, tập trung hoàn toàn vào phần cốt lõi.
            - Cho phép bắt đầu lại chuỗi học tập ngay sau buổi học tiếp theo.
            """)

            if st.button("Kích hoạt tái lập lịch thích ứng", type="primary", use_container_width=True):
                for t in st.session_state.schedule:
                    if t.get("status") == "dead":
                        t["status"] = "pending"
                        t["title"] = f"{t['title']} (Đã tinh gọn Pareto)"
                        t["duration"] = 35
                st.session_state.simulated_overdue = False
                st.session_state.streak_lit = False
                st.session_state.streak_days = 0
                st.session_state.target_tier = "tier_3"
                persist_current_user_state()
                st.success("Đã tái cấu trúc lộ trình. Bạn có thể tiếp tục học tập.")
                time.sleep(1)
                st.session_state.step = "3_workspace"
                st.rerun()

    else:
        # NGHIỆM THU BÌNH THƯỜNG
        task_today = st.session_state.schedule[0]

        with st.container(border=True):
            st.markdown(f"**Nhiệm vụ cần nghiệm thu:** `{task_today['title']}` ({task_today['pages']})")
            
            with st.form("checkout_verification"):
                st.markdown("**Câu hỏi kiểm tra kiến thức:**")
                st.write("Nếu khởi tạo tất cả các trọng số W bằng 0 trong mạng nơ-ron nhiều tầng, hiện tượng gì sẽ xảy ra?")

                ans_user = st.radio(
                    "Chọn đáp án chính xác:",
                    [
                        "A. Mô hình sẽ hội tụ nhanh hơn gấp đôi",
                        "B. Hiện tượng đối xứng (Symmetry Problem): Mọi nơ-ron trong cùng tầng ẩn học đặc trưng giống hệt nhau",
                        "C. Hàm mất mát sẽ luôn tiến về giá trị âm vô cùng",
                        "D. Không ảnh hưởng, đây là phương pháp khởi tạo chuẩn"
                    ]
                )

                btn_label = "Xác thực & Thắp chuỗi Ngày 1" if st.session_state.streak_days == 0 else f"Xác thực & Nâng chuỗi lên {st.session_state.streak_days + 1} ngày"
                btn_confirm = st.form_submit_button(btn_label, type="primary", use_container_width=True)
                
                if btn_confirm:
                    if "B. Hiện tượng đối xứng" in ans_user:
                        task_today["status"] = "completed"
                        task_today["checkout_verified"] = True
                        st.session_state.streak_days += 1
                        st.session_state.streak_lit = True
                        persist_current_user_state()
                        if st.session_state.streak_days == 1:
                            st.success("Xác thực chính xác. Bạn đã bắt đầu Ngày 1 của chuỗi học tập.")
                        else:
                            st.success(f"Xác thực chính xác. Chuỗi học tập đạt {st.session_state.streak_days} ngày liên tiếp.")
                    else:
                        st.error("Câu trả lời chưa chính xác. Vui lòng xem lại tài liệu trước khi xác thực.")

        if task_today.get("status") == "completed":
            label = "Ngày 1: Thắp chuỗi thành công" if st.session_state.streak_days == 1 else f"Chuỗi kỷ luật: {st.session_state.streak_days} ngày liên tiếp"
            st.markdown(f"""
            <div class="task-card-done">
                <div style="font-weight:700; color:#166534; font-size:14px;">{label}</div>
                <div style="font-size:12px; color:#15803D; margin-top:2px;">Đã hoàn thành bài học hôm nay. Dữ liệu đã được lưu trữ vĩnh viễn.</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Quay lại không gian học tập"):
                st.session_state.step = "3_workspace"
                persist_current_user_state()
                st.rerun()
