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
# HỆ THỐNG GIAO DIỆN CALM MOMENTUM (PREMIUM FOCUS DASHBOARD)
# ------------------------------------------------------------------------------
styles_path = os.path.join(os.path.dirname(__file__), "styles.css")
with open(styles_path, "r", encoding="utf-8") as styles_file:
    st.markdown(f"<style>{styles_file.read()}</style>", unsafe_allow_html=True)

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
    <div class="auth-hero">
        <div class="auth-brand-lockup">
            <div class="auth-brand-mark" aria-hidden="true">P</div>
            <h1 class="auth-title">PlanPulse AI</h1>
        </div>
        <p class="auth-subtitle">Biến mục tiêu học tập thành một nhịp làm việc rõ ràng, vừa sức và có thể duy trì.</p>
        <div class="auth-value-row" role="list" aria-label="Các khả năng chính">
            <span role="listitem">Lộ trình thích ứng</span>
            <span role="listitem">Không gian tập trung</span>
            <span role="listitem">Theo dõi tiến độ</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, c_auth, _ = st.columns([1, 1.1, 1])
    with c_auth:
        with st.container(border=True):
            tab_login, tab_register = st.tabs(["Đăng nhập", "Đăng ký tài khoản"])
            
            with tab_login:
                st.markdown("""
                <div class="auth-panel-intro">
                    <h2 class="auth-panel-title">Chào mừng bạn trở lại</h2>
                    <div class="auth-panel-copy">Đăng nhập để tiếp tục lộ trình và nhịp tập trung đang dang dở.</div>
                </div>
                """, unsafe_allow_html=True)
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
                st.markdown("""
                <div class="auth-panel-intro">
                    <h2 class="auth-panel-title">Bắt đầu với một kế hoạch vừa sức</h2>
                    <div class="auth-panel-copy">Tạo tài khoản để lưu mục tiêu, tiến độ và lịch học cá nhân.</div>
                </div>
                """, unsafe_allow_html=True)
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
        return """
        <div class="streak-card is-interrupted">
            <div class="streak-card-header">
                <span class="streak-card-label">Nhịp tập trung</span>
                <span class="streak-card-status">Gián đoạn</span>
            </div>
            <div class="streak-card-value">0 ngày</div>
            <div class="streak-card-meta">Sẵn sàng bắt đầu lại chuỗi học tập.</div>
        </div>
        """
    elif st.session_state.streak_lit and st.session_state.streak_days > 0:
        if st.session_state.streak_days == 1:
            return """
            <div class="streak-card is-active">
                <div class="streak-card-header">
                    <span class="streak-card-label">Nhịp tập trung</span>
                    <span class="streak-card-status">Đang duy trì</span>
                </div>
                <div class="streak-card-value">1 ngày</div>
                <div class="streak-card-meta">Ngày đầu tiên của chuỗi kỷ luật.</div>
            </div>
            """
        else:
            return f"""
            <div class="streak-card is-active">
                <div class="streak-card-header">
                    <span class="streak-card-label">Nhịp tập trung</span>
                    <span class="streak-card-status">Đang duy trì</span>
                </div>
                <div class="streak-card-value">{st.session_state.streak_days} ngày</div>
                <div class="streak-card-meta">Chuỗi kỷ luật học tập liên tiếp.</div>
            </div>
            """
    else:
        return """
        <div class="streak-card">
            <div class="streak-card-header">
                <span class="streak-card-label">Nhịp tập trung</span>
                <span class="streak-card-status">Chưa bắt đầu</span>
            </div>
            <div class="streak-card-value">0 ngày</div>
            <div class="streak-card-meta">Hoàn thành nghiệm thu để bắt đầu chuỗi.</div>
        </div>
        """

def render_banner(title, description):
    st.markdown(f"""
    <div class="main-banner">
        <div class="main-banner-copy">
            <h1 class="main-title">{title}</h1>
            <p class="main-desc">{description}</p>
        </div>
        <div class="main-banner-orbit" aria-hidden="true">
            <span></span><span></span><span></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# THANH ĐIỀU HƯỚNG BÊN TRÁI (SIDEBAR)
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-mark" aria-hidden="true">P</div>
        <div class="sidebar-brand-copy">
            <div class="sidebar-brand-name">PlanPulse AI</div>
            <div class="sidebar-brand-tagline">Tập trung có kế hoạch</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    current_u = st.session_state.current_user
    is_admin = (current_u.get("role") == "admin")
    role_label = "Quản trị viên" if is_admin else "Học viên"

    nav_options = {
        "1_input": "1. Đánh giá ban đầu",
        "2_feasibility": "2. Phân tích mục tiêu",
        "3_workspace": "3. Không gian học tập",
        "4_discipline": "4. Nghiệm thu & Lịch trình"
    }
    
    if is_admin:
        nav_options["admin_portal"] = "Quản trị hệ thống"
        st.markdown('<div class="sidebar-admin-enabled" aria-hidden="true"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="sidebar-section-heading">
        <span>Lộ trình học</span>
        <span class="sidebar-section-count">4 bước</span>
    </div>
    """, unsafe_allow_html=True)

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

    st.markdown('<div class="sidebar-utility-divider"><span>Tiến độ</span></div>', unsafe_allow_html=True)
    st.markdown(get_streak_badge_html(), unsafe_allow_html=True)

    st.markdown(f"""
    <div class="user-info-box">
        <div class="user-avatar" aria-hidden="true">{current_u['full_name'][:1].upper()}</div>
        <div class="user-copy">
            <div class="user-name">{current_u['full_name']}</div>
            <div class="user-role">@{current_u['username']}</div>
        </div>
        <span class="user-role-badge">{role_label}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-footer-divider"></div>', unsafe_allow_html=True)
    if st.button("Đăng xuất", use_container_width=True):
        persist_current_user_state()
        st.session_state.current_user = None
        st.rerun()


# ==============================================================================
# TRANG QUẢN TRỊ HỆ THỐNG (CHỈ DÀNH CHO ADMIN)
# ==============================================================================
if st.session_state.step == "admin_portal" and is_admin:
    render_banner("Quản trị hệ thống", "Kiểm soát tài khoản người dùng, giám sát tiến độ và dọn dẹp dữ liệu học tập.")

    all_users = get_all_users_for_admin()
    total_u = len(all_users)
    active_streak_count = sum(1 for u in all_users if (u.get("streak_days") or 0) > 0 and not u.get("simulated_overdue"))
    dead_streak_count = sum(1 for u in all_users if u.get("simulated_overdue"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tổng tài khoản", f"{total_u}")
    m2.metric("Đang duy trì chuỗi", f"{active_streak_count}")
    m3.metric("Bị gián đoạn 24h", f"{dead_streak_count}")
    m4.metric("Tỷ lệ tuân thủ", f"{(active_streak_count/total_u*100 if total_u>0 else 0):.0f}%")

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="section-heading">
        <h2 class="section-title">Danh sách tài khoản</h2>
        <div class="section-description">Theo dõi trạng thái học tập và quyền truy cập của từng người dùng.</div>
    </div>
    """, unsafe_allow_html=True)
    
    for u in all_users:
        u_streak = u.get("streak_days") or 0
        u_tier = u.get("target_tier") or "Chưa cấu hình"
        is_dead = u.get("simulated_overdue", 0)
        
        status_text = "Gián đoạn 24h" if is_dead else (f"Chuỗi: {u_streak} ngày" if u_streak > 0 else "0 ngày")
        
        with st.container(border=True):
            st.markdown('<div class="admin-user-row-marker" aria-hidden="true"></div>', unsafe_allow_html=True)
            cu1, cu2, cu3, cu4 = st.columns([2, 1.5, 1.5, 1])
            with cu1:
                st.markdown(f"""
                <div class="admin-user-identity">
                    <div class="admin-user-avatar" aria-hidden="true">{u['full_name'][:1].upper()}</div>
                    <div>
                        <div class="admin-user-name">{u['full_name']}</div>
                        <div class="admin-user-meta">@{u['username']} · ID #{u['id']}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.caption(f"Ngày tạo: {u['created_at']} • Quyền: {u['role']}")
            with cu2:
                st.markdown(f"""
                <div class="admin-detail">
                    <span>Trạng thái học tập</span>
                    <strong>{status_text}</strong>
                </div>
                """, unsafe_allow_html=True)
            with cu3:
                st.markdown(f"""
                <div class="admin-detail">
                    <span>Mục tiêu hiện tại</span>
                    <strong>{u_tier}</strong>
                </div>
                """, unsafe_allow_html=True)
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

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="section-heading">
        <h2 class="section-title">Công cụ quản trị dữ liệu</h2>
        <div class="section-description">Các thao tác kiểm thử và dọn dẹp có ảnh hưởng trực tiếp đến dữ liệu người dùng.</div>
    </div>
    """, unsafe_allow_html=True)
    
    c_ad1, c_ad2 = st.columns(2)
    with c_ad1:
        st.markdown("""
        <div class="admin-tool-heading">
            <h3 class="admin-tool-title">Mô phỏng quãng nghỉ 24 giờ</h3>
            <div class="admin-tool-copy">Kiểm tra cách lộ trình phản hồi khi một nhiệm vụ chưa được nghiệm thu.</div>
        </div>
        """, unsafe_allow_html=True)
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
        st.markdown("""
        <div class="admin-tool-heading danger-zone-marker">
            <h3 class="admin-tool-title">Dọn dẹp tài khoản thử nghiệm</h3>
            <div class="admin-tool-copy">Thao tác không thể hoàn tác và chỉ giữ lại tài khoản quản trị gốc.</div>
        </div>
        """, unsafe_allow_html=True)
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
    render_banner("Đánh giá ban đầu & bóc tách khối lượng", "Hệ thống phân tích tài liệu học tập, bóc tách cấu trúc và kiểm tra kiến thức để loại trừ các phần đã nắm vững.")

    c_left, c_right = st.columns([1.1, 1], gap="large")

    with c_left:
        st.markdown("""
        <div class="section-heading is-compact">
            <h2 class="section-title">1. Thiết lập kế hoạch</h2>
            <div class="section-description">Chọn cách học, thời hạn và quỹ thời gian thực tế của bạn.</div>
        </div>
        """, unsafe_allow_html=True)
        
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

        st.markdown('<div class="field-group-title">Tài liệu học tập</div>', unsafe_allow_html=True)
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
        st.markdown("""
        <div class="section-heading is-compact">
            <h2 class="section-title">2. Bản đồ cấu trúc học tập</h2>
            <div class="section-description">Các học phần được bóc tách độc lập cùng độ khó và thời lượng ước tính.</div>
        </div>
        """, unsafe_allow_html=True)

        total_mins = sum(s["duration"] for s in st.session_state.sections)
        rem_mins = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])

        for sec in st.session_state.sections:
            tag_class = "tag-hard" if sec["difficulty"] == "Khó" else ("tag-med" if sec["difficulty"] == "Trung bình" else "tag-easy")
            is_done = sec["deducted"]

            st.markdown(f"""
            <div class="knowledge-card {'is-deducted' if is_done else ''}">
                <div class="knowledge-leading">
                    <span class="knowledge-index">{sec['id']}</span>
                    <div>
                    <div class="knowledge-title">{sec['title']}</div>
                    <div class="knowledge-meta">
                        {sec['pages']} • Thời lượng: {sec['duration']} phút {'(Đã khấu trừ)' if is_done else ''}
                    </div>
                    </div>
                </div>
                <span class="tag {tag_class}">{sec['difficulty']}</span>
            </div>
            """, unsafe_allow_html=True)

        m1, m2 = st.columns(2)
        m1.metric("Tổng thời lượng lý thuyết", f"{total_mins} phút")
        m2.metric("Thời lượng cần học", f"{rem_mins} phút", delta=f"-{total_mins - rem_mins} phút đã khấu trừ" if total_mins > rem_mins else None)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    if "Mới bắt đầu" in st.session_state.study_status:
        st.info("Chế độ học từ đầu: Giữ nguyên 100% tài liệu để xây dựng nền tảng vững chắc.")
        if st.button("Tiếp tục sang phân tích mục tiêu", type="primary", use_container_width=True):
            st.session_state.step = "2_feasibility"
            persist_current_user_state()
            st.rerun()
    else:
        st.markdown("""
        <div class="section-heading">
            <h2 class="section-title">Bài kiểm tra chẩn đoán đầu vào</h2>
            <div class="section-description">Trả lời ba câu hỏi để khấu trừ chính xác những phần kiến thức bạn đã nắm vững.</div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("quiz_form"):
            user_answers = {}
            for q in st.session_state.diagnostic_questions:
                st.markdown(f"""
                <div class="quiz-prompt">
                    <span>Câu {q['id']}</span>
                    <strong>{q['q']}</strong>
                </div>
                """, unsafe_allow_html=True)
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
    render_banner("Phân tích tính khả thi & xác định mục tiêu", "So sánh thời lượng học tối thiểu với quỹ thời gian thực tế để thiết lập mục tiêu vừa sức, tránh quá tải.")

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

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

    if is_locked:
        st.error(f"""
        Cảnh báo quá tải nhận thức: Thời lượng học cần thiết ({T_min} phút) đã vượt quá quỹ thời gian sẵn có ({T_avail:.0f} phút).  
        Hệ thống tự động khóa gói Mức 1 (Xuất sắc) để đảm bảo tiến độ khả thi. Bạn có thể chọn gói Mức 2 (Tối ưu) hoặc Mức 3 (Cơ bản).
        """)
    else:
        st.success("Điều kiện khả thi đạt chuẩn: Quỹ thời gian đáp ứng tốt tất cả các gói mục tiêu.")

    st.markdown("""
    <div class="section-heading">
        <h2 class="section-title">Lựa chọn mức mục tiêu</h2>
        <div class="section-description">Chọn mức phù hợp với quỹ thời gian và kết quả bạn muốn đạt được.</div>
    </div>
    """, unsafe_allow_html=True)

    t1, t2, t3 = st.columns(3, gap="medium")

    # MỨC 1
    with t1:
        if is_locked:
            st.markdown(f"""
            <div class="tier-box tier-box-locked">
                <div class="tier-heading-row">
                    <span class="tier-level">Mức 1</span>
                    <span class="tag tag-hard">ĐÃ KHÓA</span>
                </div>
                <h4>Mức 1: Xuất Sắc (A / A+)</h4>
                <p>Yêu cầu tối thiểu {T_min} phút. Quỹ thời gian hiện tại không đáp ứng an toàn.</p>
                <hr>
                <ul>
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
                <div class="tier-heading-row">
                    <span class="tier-level">Mức 1</span>
                    <span class="tag tag-easy">KHẢ THI</span>
                </div>
                <h4>Mức 1: Xuất Sắc (A / A+)</h4>
                <p>Làm chủ kiến thức toàn diện, hướng tới điểm số tối đa.</p>
                <hr>
                <ul>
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
            <div class="tier-heading-row">
                <span class="tier-level">Mức 2</span>
                <span class="tag tag-med">KHUYẾN NGHỊ</span>
            </div>
            <h4>Mức 2: Tối Ưu (B / Khá - Giỏi)</h4>
            <p>Áp dụng nguyên lý Pareto: Dành 70% thời gian cho kiến thức trọng tâm.</p>
            <hr>
            <ul>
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
            <div class="tier-heading-row">
                <span class="tier-level">Mức 3</span>
                <span class="tag tag-easy">CƠ BẢN</span>
            </div>
            <h4>Mức 3: Cơ Bản (Đạt Yêu Cầu)</h4>
            <p>Giải pháp khi quỹ thời gian hạn chế, đảm bảo nắm chắc các khái niệm cốt lõi.</p>
            <hr>
            <ul>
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

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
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
    render_banner("Không gian học tập tập trung", "Xem lộ trình trong ngày, sử dụng đồng hồ tập trung và tra cứu thuật ngữ trực tiếp mà không cần mở tab mới.")

    col_tasks, col_tools = st.columns([1.1, 0.9], gap="large")

    with col_tasks:
        st.markdown("""
        <div class="section-heading is-compact">
            <h2 class="section-title">Kế hoạch học tập theo ngày</h2>
            <div class="section-description">Tập trung vào một phạm vi rõ ràng cho từng phiên học.</div>
        </div>
        """, unsafe_allow_html=True)
        
        for task in st.session_state.schedule:
            status = task.get("status", "pending")
            if status == "dead":
                card_class = "task-card-dead"
                status_class = "task-status is-dead"
                status_label = "Quá hạn 24 giờ - Cần tái cấu trúc"
            elif status == "completed":
                card_class = "task-card-done"
                status_class = "task-status is-completed"
                status_label = "Đã hoàn thành & xác thực"
            else:
                card_class = "task-card"
                status_class = "task-status"
                status_label = f"Nhiệm vụ {task['date'].lower()}"

            st.markdown(f"""
            <div class="{card_class}">
                <div class="task-card-header">
                    <div class="{status_class}">{status_label}</div>
                    <div class="task-duration">{task['duration']} phút</div>
                </div>
                <div class="task-title">{task['title']}</div>
                <div class="task-meta">
                    Phạm vi học: {task['pages']}
                </div>
                <div class="task-focus">
                    <span>Trọng tâm</span>
                    <strong>{task['focus']}</strong>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("Đi tới nghiệm thu cuối ngày", type="primary", use_container_width=True):
            st.session_state.step = "4_discipline"
            persist_current_user_state()
            st.rerun()

    with col_tools:
        st.markdown("""
        <div class="section-heading is-compact">
            <h2 class="section-title">Đồng hồ tập trung 25 phút</h2>
            <div class="section-description">Một phiên ngắn, đủ rõ để bắt đầu ngay.</div>
        </div>
        """, unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("""
            <div class="timer-shell">
                <div class="timer-state">Sẵn sàng tập trung</div>
                <div class="timer-text">25:00</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<div class='timer-caption'>Chu kỳ: 25 phút làm việc sâu + 5 phút nghỉ ngơi ngắn.</div>", unsafe_allow_html=True)
            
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
        st.markdown("""
        <div class="section-heading is-compact glossary-heading">
            <h2 class="section-title">Tra cứu thuật ngữ tại chỗ</h2>
            <div class="section-description">Xem định nghĩa cô đọng mà không rời khỏi phiên học.</div>
        </div>
        """, unsafe_allow_html=True)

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
                    <div class="definition-card">
                        <strong>Định nghĩa:</strong> {desc}
                    </div>
                    """, unsafe_allow_html=True)
                    found = True
                    break
            if not found:
                st.markdown(f"""
                <div class="definition-card is-muted">
                    <strong>{query_term}:</strong> Khái niệm học thuật được đề cập trong tài liệu môn học.
                </div>
                """, unsafe_allow_html=True)


# ==============================================================================
# BƯỚC 4: NGHIỆM THU KỶ LUẬT & TÁI LẬP LỊCH THÍCH ỨNG
# ==============================================================================
elif st.session_state.step == "4_discipline":
    render_banner("Nghiệm thu & lộ trình thích ứng", "Xác thực việc hoàn thành nhiệm vụ để duy trì chuỗi học tập. Tự động tính toán lại lộ trình khi phát hiện gián đoạn.")

    has_dead_tasks = any(t.get("status") == "dead" for t in st.session_state.schedule)

    # TRƯỜNG HỢP GIÁN ĐOẠN 24H
    if has_dead_tasks or st.session_state.simulated_overdue:
        st.markdown("""
        <div class="discipline-alert">
            <div class="discipline-alert-title">Lộ trình cần một nhịp khởi động lại</div>
            <div class="discipline-alert-body">
                Nhiệm vụ Ngày 1 chưa được nghiệm thu trong 24 giờ. Hệ thống đã tạm dừng lộ trình cũ để tránh dồn việc và đưa chuỗi học tập về 0 ngày.
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_f, col_a = st.columns([1, 1], gap="large")

        with col_f:
            st.markdown("""
            <div class="section-heading is-compact">
                <h2 class="section-title">Nhiệm vụ đang tạm dừng</h2>
                <div class="section-description">Giữ nguyên phạm vi cũ để bạn dễ đối chiếu trước khi tái lập lịch.</div>
            </div>
            """, unsafe_allow_html=True)
            for t in st.session_state.schedule:
                if t.get("status") == "dead":
                    st.markdown(f"""
                    <div class="task-card-dead">
                        <div class="task-dead-title">{t['title']}</div>
                        <div class="task-dead-meta">Phạm vi: {t['pages']} • Trạng thái: Đã đóng băng</div>
                    </div>
                    """, unsafe_allow_html=True)

        with col_a:
            st.markdown("""
            <div class="section-heading is-compact">
                <h2 class="section-title">Phương án quay lại an toàn</h2>
                <div class="section-description">Hệ thống giảm tải để bạn tiếp tục mà không phải bù dồn.</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("""
            <div class="adaptive-list">
                <div><span>1</span><p>Điều chỉnh mục tiêu về mức an toàn (Mức 3 - Cơ bản).</p></div>
                <div><span>2</span><p>Tinh gọn 40% nội dung nâng cao, tập trung vào phần cốt lõi.</p></div>
                <div><span>3</span><p>Cho phép bắt đầu lại chuỗi học tập sau buổi học tiếp theo.</p></div>
            </div>
            """, unsafe_allow_html=True)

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
            st.markdown(f"""
            <div class="checkout-summary">
                <span>Nhiệm vụ cần nghiệm thu</span>
                <strong>{task_today['title']}</strong>
                <p>{task_today['pages']} · Hoàn thành câu hỏi kiểm tra để xác nhận phiên học.</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("checkout_verification"):
                st.markdown("""
                <div class="quiz-prompt checkout-prompt">
                    <span>Câu hỏi xác thực</span>
                    <strong>Nếu khởi tạo tất cả các trọng số W bằng 0 trong mạng nơ-ron nhiều tầng, hiện tượng gì sẽ xảy ra?</strong>
                </div>
                """, unsafe_allow_html=True)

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
                <div class="completion-status">Đã xác thực</div>
                <div class="completion-title">{label}</div>
                <div class="completion-meta">Bài học hôm nay đã hoàn thành và tiến độ đã được lưu.</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Quay lại không gian học tập"):
                st.session_state.step = "3_workspace"
                persist_current_user_state()
                st.rerun()
