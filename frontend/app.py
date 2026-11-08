import streamlit as st
import datetime
import time

# ==============================================================================
# HỆ THỐNG LẬP LỊCH THÍCH ỨNG & CHỐNG TRÌ HOÃN TÍCH HỢP AI (PLANPULSE AI)
# TÍNH NĂNG ĐỘC QUYỀN: CHUỖI LỬA KỶ LUẬT (DUOLINGO FOCUS STREAK & GRAY FREEZE)
# ==============================================================================

st.set_page_config(
    page_title="PlanPulse AI - Lập Lịch Thích Ứng & Chống Trì Hoãn",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------------------------
# GIAO DIỆN HIỆN ĐẠI (CUSTOM DESIGN SYSTEM & CSS CHO CHUỖI LỬA)
# ------------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Gradient Header */
    .hero-banner {
        background: linear-gradient(135deg, #0F172A 0%, #1E1B4B 50%, #312E81 100%);
        padding: 24px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(30, 27, 75, 0.3);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .hero-title {
        font-size: 26px;
        font-weight: 800;
        letter-spacing: -0.5px;
        margin: 0;
    }
    .hero-subtitle {
        font-size: 14px;
        color: #C7D2FE;
        margin-top: 6px;
        font-weight: 400;
    }

    /* HỘP CHUỖI LỬA PHONG CÁCH DUOLINGO */
    .streak-badge-active {
        background: linear-gradient(135deg, #FF6B00 0%, #FF3D00 100%);
        color: white;
        padding: 10px 20px;
        border-radius: 30px;
        font-weight: 800;
        font-size: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
        box-shadow: 0 0 20px rgba(255, 107, 0, 0.45);
        border: 2px solid #FFA726;
        animation: pulseFire 2s infinite;
    }
    .streak-badge-dead {
        background: #475569;
        color: #94A3B8;
        padding: 10px 20px;
        border-radius: 30px;
        font-weight: 700;
        font-size: 15px;
        display: flex;
        align-items: center;
        gap: 8px;
        border: 2px dashed #64748B;
    }

    @keyframes pulseFire {
        0% { transform: scale(1); box-shadow: 0 0 15px rgba(255, 107, 0, 0.4); }
        50% { transform: scale(1.04); box-shadow: 0 0 25px rgba(255, 61, 0, 0.7); }
        100% { transform: scale(1); box-shadow: 0 0 15px rgba(255, 107, 0, 0.4); }
    }

    /* Cards */
    .modern-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }

    /* Target Tier Cards */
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

    /* Badges */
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

    /* Task States */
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
    .task-dead h4, .task-dead p, .task-dead span {
        color: #CBD5E1 !important;
    }

    /* Pomodoro Timer Display */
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

    /* Search Answer Box */
    .search-box {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #6366F1;
        border-radius: 12px;
        padding: 16px;
        margin-top: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# 2. KHỞI TẠO STATE (STATE QUẢN LÝ CHUỖI LỬA & KỶ LUẬT HỌC TẬP)
# ------------------------------------------------------------------------------
if "step" not in st.session_state:
    st.session_state.step = "1_input"

if "mode" not in st.session_state:
    st.session_state.mode = "study"

if "study_status" not in st.session_state:
    st.session_state.study_status = "continue"

if "deadline_date" not in st.session_state:
    st.session_state.deadline_date = datetime.date.today() + datetime.timedelta(days=3)

if "daily_time_budget" not in st.session_state:
    st.session_state.daily_time_budget = 2.0

# CHUỖI LỬA HỌC TẬP (STREAK SYSTEM)
if "streak_days" not in st.session_state:
    st.session_state.streak_days = 3  # Mặc định đang duy trì chuỗi 3 ngày

if "streak_lit" not in st.session_state:
    st.session_state.streak_lit = True  # Đang thắp sáng hay bị chuyển xám dập tắt

# Danh mục kiến thức bóc tách
if "sections" not in st.session_state:
    st.session_state.sections = [
        {"id": 1, "title": "Khái niệm Mạng Nơ-ron & Perceptron", "pages": "Trang 1-20", "difficulty": "Dễ", "duration": 30, "deducted": False},
        {"id": 2, "title": "Mạng nhiều tầng MLP & Forward Propagation", "pages": "Trang 21-45", "difficulty": "Trung bình", "duration": 60, "deducted": False},
        {"id": 3, "title": "Thuật toán Lan truyền ngược Backpropagation", "pages": "Trang 46-75", "difficulty": "Khó", "duration": 90, "deducted": False},
        {"id": 4, "title": "Kỹ thuật Regularization & Dropout chống Overfitting", "pages": "Trang 76-95", "difficulty": "Trung bình", "duration": 45, "deducted": False},
        {"id": 5, "title": "Kiến trúc Mạng Tích chập CNN cho Thị giác máy", "pages": "Trang 96-130", "difficulty": "Khó", "duration": 105, "deducted": False}
    ]

# Bộ Quiz chẩn đoán trình độ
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

if "target_tier" not in st.session_state:
    st.session_state.target_tier = "tier_2"

# Lịch trình hàng ngày
if "schedule" not in st.session_state:
    st.session_state.schedule = [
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

if "simulated_overdue" not in st.session_state:
    st.session_state.simulated_overdue = False

# ------------------------------------------------------------------------------
# HÀM HIỂN THỊ WIDGET CHUỖI LỬA (STREAK BADGE)
# ------------------------------------------------------------------------------
def render_streak_widget():
    if st.session_state.streak_lit:
        return f"""
        <div class="streak-badge-active">
            <span style="font-size:22px;">🔥</span>
            <div>
                <div style="font-size:15px; line-height:1.1;">{st.session_state.streak_days} NGÀY LIÊN TIẾP</div>
                <div style="font-size:10px; opacity:0.9; font-weight:600;">LỬA ĐANG CHÁY RỰC</div>
            </div>
        </div>
        """
    else:
        return f"""
        <div class="streak-badge-dead">
            <span style="font-size:22px;">💨</span>
            <div>
                <div style="font-size:15px; line-height:1.1;">0 NGÀY (MẤT CHUỖI)</div>
                <div style="font-size:10px; color:#CBD5E1;">ĐÃ BỊ DẬP TẮT (CHUYỂN XÁM)</div>
            </div>
        </div>
        """

# ------------------------------------------------------------------------------
# THANH BÊN (SIDEBAR): ĐIỀU HƯỚNG TỔNG THỂ & THÔNG SỐ CHUỖI LỬA
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:8px;">
        <div style="background:#4F46E5; color:white; width:36px; height:36px; border-radius:10px; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:20px;">⚡</div>
        <div>
            <div style="font-weight:800; font-size:18px; color:#1E1B4B; line-height:1.2;">PlanPulse AI</div>
            <div style="font-size:12px; color:#64748B;">Lập lịch thích ứng & Chống trì hoãn</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Hiển thị Chuỗi lửa ngay trong Sidebar
    st.markdown(render_streak_widget(), unsafe_allow_html=True)
    st.write("---")

    nav_options = {
        "1_input": "📥 Bước 1: Nạp Tài Liệu & Đánh Giá",
        "2_feasibility": "⚖️ Bước 2: Cổng Khả Thi & Mục Tiêu",
        "3_workspace": "🎯 Bước 3: Không Gian Làm Việc",
        "4_discipline": "🛡️ Bước 4: Nghiệm Thu & Thích Ứng"
    }

    current_idx = list(nav_options.keys()).index(st.session_state.step)
    choice = st.radio(
        "Quy trình làm việc:",
        options=list(nav_options.keys()),
        format_func=lambda x: nav_options[x],
        index=current_idx
    )
    if choice != st.session_state.step:
        st.session_state.step = choice
        st.rerun()

    st.write("---")
    st.markdown("##### 🧪 Thử Nghiệm Kỷ Luật & Chống Trì Hoãn")
    st.caption("Trải nghiệm cơ chế 'Dập tắt chuỗi lửa' khi bỏ bê học tập và cách hệ thống tự động tái lập lịch cứu người dùng:")

    if st.button("🚨 Giả lập Trì hoãn 24h (Dập tắt chuỗi lửa)", use_container_width=True, type="secondary"):
        st.session_state.simulated_overdue = True
        st.session_state.streak_lit = False  # Dập tắt lửa, chuyển xám
        st.session_state.streak_days = 0    # Mất chuỗi về 0
        for t in st.session_state.schedule:
            if t["day"] == 1 and t["status"] != "completed":
                t["status"] = "dead"
        st.session_state.step = "4_discipline"
        st.rerun()

    if st.button("🔄 Đặt lại Trạng thái Ban đầu", use_container_width=True):
        st.session_state.simulated_overdue = False
        st.session_state.streak_lit = True
        st.session_state.streak_days = 3
        for s in st.session_state.sections:
            s["deducted"] = False
        for t in st.session_state.schedule:
            t["status"] = "pending"
            t["checkout_verified"] = False
        st.session_state.target_tier = "tier_2"
        st.session_state.step = "1_input"
        st.rerun()

    st.write("---")
    st.markdown("""
    <div style="font-size:12px; color:#64748B; background:#F8FAFC; padding:12px; border-radius:10px; border:1px solid #E2E8F0;">
        🔥 <b>Định luật Chuỗi Lửa:</b> Duy trì học đều đặn mỗi ngày để thắp sáng ngọn lửa tập trung. Nếu bỏ bê 1 ngày, ngọn lửa sẽ chuyển xám và bạn phải bắt đầu lại từ đầu!
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# BƯỚC 1: NẠP TÀI LIỆU, BÓC TÁCH KNOWLEDGE MAP & QUIZ KHẤU TRỪ
# ==============================================================================
if st.session_state.step == "1_input":
    st.markdown(f"""
    <div class="hero-banner">
        <div>
            <div class="hero-title">📥 Nạp Tài Liệu & Đánh Giá Năng Lực Ban Đầu</div>
            <div class="hero-subtitle">Bóc tách khối lượng công việc, đo lường độ khó và loại bỏ những phần bạn đã nắm vững.</div>
        </div>
        <div>
            {render_streak_widget()}
        </div>
    </div>
    """, unsafe_allow_html=True)

    c_left, c_right = st.columns([1.1, 1], gap="large")

    with c_left:
        st.markdown("#### 1. Thiết lập Nhiệm vụ & Quỹ Thời Gian")
        
        mode_choice = st.segmented_control(
            "Mục tiêu hiện tại của bạn:",
            options=["Học & Ôn tập lý thuyết", "Chạy Deadline Dự án / Bài tập lớn"],
            default="Học & Ôn tập lý thuyết"
        )
        st.session_state.mode = "study" if "Lý thuyết" in str(mode_choice) else "project"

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

    with c_right:
        st.markdown("#### 2. Bản Đồ Cấu Trúc Bóc Tách (Knowledge Map)")
        st.caption("AI đã tự động chia nhỏ tài liệu thành các học phần độc lập kèm ước lượng thời gian:")

        total_mins = sum(s["duration"] for s in st.session_state.sections)
        rem_mins = sum(s["duration"] for s in st.session_state.sections if not s["deducted"])

        for sec in st.session_state.sections:
            diff_class = "badge-diff-hard" if sec["difficulty"] == "Khó" else ("badge-diff-med" if sec["difficulty"] == "Trung bình" else "badge-diff-easy")
            is_done = sec["deducted"]

            st.markdown(f"""
            <div style="background:{'#F8FAFC' if is_done else '#FFFFFF'}; border:1px solid {'#CBD5E1' if is_done else '#E2E8F0'}; border-radius:12px; padding:12px 16px; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:600; font-size:14px; color:{'#94A3B8; text-decoration:line-through;' if is_done else '#1E293B;'}">
                        {sec['title']}
                    </div>
                    <div style="font-size:12px; color:#64748B; margin-top:3px;">
                        {sec['pages']} • ⏱️ {sec['duration']} phút đọc hiểu {'• ✅ <b style="color:#10B981">Đã khấu trừ</b>' if is_done else ''}
                    </div>
                </div>
                <span class="badge {diff_class}">{sec['difficulty']}</span>
            </div>
            """, unsafe_allow_html=True)

        m1, m2 = st.columns(2)
        m1.metric("Tổng dung lượng kiến thức", f"{total_mins} phút")
        m2.metric("Thời gian cần học thực tế", f"{rem_mins} phút", delta=f"-{total_mins - rem_mins} phút đã khấu trừ" if total_mins > rem_mins else None)

    st.write("---")

    # KHU VỰC QUIZ HOẶC TIẾP TỤC
    if "Mới bắt đầu" in st.session_state.study_status:
        st.info("💡 Bạn đang ở chế độ **Mới bắt đầu**: Hệ thống giữ nguyên 100% tài liệu để xây dựng lộ trình đầy đủ từ nền tảng.")
        if st.button("Tiếp tục sang Bước 2: Kiểm tra Cổng Khả Thi ➔", type="primary", use_container_width=True):
            st.session_state.step = "2_feasibility"
            st.rerun()
    else:
        st.markdown("### 📝 Quiz Chẩn Đoán Khấu Trừ (Diagnostic Assessment)")
        st.write("Hãy trả lời 3 câu hỏi nhanh dưới đây. **Nếu trả lời đúng, AI sẽ tự động gạch bỏ những chương bạn đã vững**, giúp bạn tiết kiệm thời gian và giữ vững chuỗi tập trung!")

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
                time.sleep(1)
                st.session_state.step = "2_feasibility"
                st.rerun()


# ==============================================================================
# BƯỚC 2: CỔNG THỰC TẾ & LỰA CHỌN GÓI MỤC TIÊU (FEASIBILITY GATE)
# ==============================================================================
elif st.session_state.step == "2_feasibility":
    st.markdown(f"""
    <div class="hero-banner">
        <div>
            <div class="hero-title">⚖️ Cổng Thực Tế & Lựa Chọn Mục Tiêu Phù Hợp</div>
            <div class="hero-subtitle">Ngăn chặn việc đặt mục tiêu ảo tưởng dẫn đến dồn việc và bỏ cuộc. Tự động bảo vệ chuỗi tập trung của bạn.</div>
        </div>
        <div>
            {render_streak_widget()}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Tính toán Heuristic Feasibility
    days_left = max(1, (st.session_state.deadline_date - datetime.date.today()).days)
    T_avail = days_left * st.session_state.daily_time_budget * 60  # phút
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
            st.markdown(f"""
            <div class="tier-card tier-card-locked">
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
            </div>
            """, unsafe_allow_html=True)
            st.button("Không thể chọn (Quá tải)", disabled=True, key="btn_lock1", use_container_width=True)
        else:
            is_active = (st.session_state.target_tier == "tier_1")
            st.markdown(f"""
            <div class="tier-card {'tier-card-active' if is_active else ''}">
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
            </div>
            """, unsafe_allow_html=True)
            if st.button("Chọn Gói Mức 1 (A/A+)", type="primary" if is_active else "secondary", use_container_width=True):
                st.session_state.target_tier = "tier_1"
                st.rerun()

    # MỨC 2: PARETO
    with t2:
        is_active = (st.session_state.target_tier == "tier_2")
        st.markdown(f"""
        <div class="tier-card {'tier-card-active' if is_active else ''}">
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
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Gói Mức 2 (Pareto)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_2"
            st.rerun()

    # MỨC 3: MVP
    with t3:
        is_active = (st.session_state.target_tier == "tier_3")
        st.markdown(f"""
        <div class="tier-card {'tier-card-active' if is_active else ''}">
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
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Gói Mức 3 (MVP)", type="primary" if is_active else "secondary", use_container_width=True):
            st.session_state.target_tier = "tier_3"
            st.rerun()

    st.write("---")
    c_back, c_forward = st.columns([1, 1])
    with c_back:
        if st.button("⬅️ Quay lại Bước 1: Nạp tài liệu"):
            st.session_state.step = "1_input"
            st.rerun()
    with c_forward:
        if st.button("Bắt đầu Không Gian Học Tập ➔", type="primary", use_container_width=True):
            st.session_state.step = "3_workspace"
            st.rerun()


# ==============================================================================
# BƯỚC 3: KHÔNG GIAN HỌC TẬP TẬP TRUNG (ZERO-DISTRACTION WORKSPACE)
# ==============================================================================
elif st.session_state.step == "3_workspace":
    st.markdown(f"""
    <div class="hero-banner">
        <div>
            <div class="hero-title">🎯 Không Gian Làm Việc Tập Trung (Zero-Distraction)</div>
            <div class="hero-subtitle">Hoàn thành bài học hôm nay và vượt qua kiểm tra để thắp sáng chuỗi lửa!</div>
        </div>
        <div>
            {render_streak_widget()}
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_tasks, col_tools = st.columns([1.1, 0.9], gap="large")

    # CỘT TRÁI: DANH SÁCH LỘ TRÌNH THEO NGÀY
    with col_tasks:
        st.markdown("#### 📋 Lộ Trình Công Việc Theo Ngày")
        
        for task in st.session_state.schedule:
            status = task.get("status", "pending")
            if status == "dead":
                card_class = "task-dead"
                status_icon = "🛑 [BỎ DỞ QUÁ HẠN 24H - ĐÃ ĐÓNG BĂNG]"
            elif status == "completed":
                card_class = "task-completed"
                status_icon = "🔥 [ĐÃ HOÀN THÀNH - ĐÃ THẮP LỬA HÔM NAY]"
            else:
                card_class = "task-pending"
                status_icon = f"📌 [{task['date'].upper()}] - CẦN HOÀN THÀNH ĐỂ GIỮ CHUỖI"

            st.markdown(f"""
            <div class="{card_class}">
                <div style="font-size:12px; font-weight:700; color:{'#FCA5A5' if status=='dead' else ('#059669' if status=='completed' else '#4F46E5')};">
                    {status_icon}
                </div>
                <div style="font-size:16px; font-weight:700; margin:4px 0;">{task['title']}</div>
                <div style="font-size:13px; color:#475569; margin-bottom:6px;">
                    📖 <b>Phạm vi:</b> {task['pages']} | ⏱️ <b>Thời lượng:</b> {task['duration']} phút
                </div>
                <div style="font-size:13px; background:rgba(0,0,0,0.02); padding:8px; border-radius:8px;">
                    🎯 <b>Trọng tâm:</b> {task['focus']}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        if st.button("Đi tới Nghiệm thu Chấm công & Thắp sáng chuỗi lửa ➔", type="primary", use_container_width=True):
            st.session_state.step = "4_discipline"
            st.rerun()

    # CỘT PHẢI: ĐỒNG HỒ POMODORO + TRA CỨU TẠI CHỖ
    with col_tools:
        # 1. ĐỒNG HỒ POMODORO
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
                status_msg.info("Đang đếm ngược phiên làm việc... Hãy giữ tập trung để duy trì ngọn lửa!")
                for i in range(1, 101, 20):
                    time.sleep(0.1)
                    p_bar.progress(i)
                status_msg.success("🎉 Xuất sắc! Bạn vừa hoàn thành 1 phiên Pomodoro tập trung sâu!")
                st.balloons()

        st.write("")
        # 2. KHUNG TRA CỨU TẠI CHỖ (ZERO-DISTRACTION SEARCH)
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
                    st.markdown(f"""
                    <div class="search-box">
                        <div style="font-weight:700; color:#1E1B4B; margin-bottom:4px;">📖 Trích xuất cô đọng (&lt; 80 từ):</div>
                        <div style="font-size:13px; color:#334155; line-height:1.5;">{desc}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    found = True
                    break
            if not found:
                st.markdown(f"""
                <div class="search-box">
                    <div style="font-weight:700; color:#1E1B4B; margin-bottom:4px;">📖 Trích xuất cô đọng:</div>
                    <div style="font-size:13px; color:#334155;"><b>{query_term}:</b> Khái niệm thuộc học phần AI. AI khuyến nghị đọc thêm tại mục tương ứng trong tài liệu để nắm chắc nguyên lý.</div>
                </div>
                """, unsafe_allow_html=True)


# ==============================================================================
# BƯỚC 4: NGHIỆM THU KỶ LUẬT & CƠ CHẾ CHUYỂN XÁM THÍCH ỨNG
# ==============================================================================
elif st.session_state.step == "4_discipline":
    st.markdown(f"""
    <div class="hero-banner">
        <div>
            <div class="hero-title">🛡️ Nghiệm Thu Kỷ Luật & Chuỗi Lửa Học Tập</div>
            <div class="hero-subtitle">Vượt qua bài kiểm tra để thắp lửa. Nếu trì hoãn, ngọn lửa sẽ chuyển xám và tái lập lịch an toàn.</div>
        </div>
        <div>
            {render_streak_widget()}
        </div>
    </div>
    """, unsafe_allow_html=True)

    has_dead_tasks = any(t.get("status") == "dead" for t in st.session_state.schedule)

    # KỊCH BẢN TRÌ HOÃN: CHUỖI LỬA BỊ DẬP TẮT (CHUYỂN XÁM)
    if has_dead_tasks or st.session_state.simulated_overdue or not st.session_state.streak_lit:
        st.markdown(f"""
        <div style="background:#1E293B; border-left:6px solid #EF4444; border-radius:16px; padding:24px; color:white; margin-bottom:24px;">
            <div style="display:flex; align-items:center; gap:12px;">
                <span style="font-size:40px;">💨</span>
                <div>
                    <h2 style="margin:0; font-size:22px; color:#F87171;">CHUỖI LỬA ĐÃ BỊ DẬP TẮT (CHUYỂN XÁM)!</h2>
                    <p style="margin:4px 0 0 0; font-size:14px; color:#CBD5E1;">
                        Bạn đã trì hoãn quá 24 giờ không hoàn thành nhiệm vụ. Chuỗi lửa học tập đã bị rơi về <b>0 NGÀY</b> và toàn bộ lộ trình cũ đã bị đóng băng!
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_freeze, col_adapt = st.columns([1, 1], gap="large")

        with col_freeze:
            st.markdown("#### 💀 Nhiệm vụ bị đóng băng (Dead Task):")
            for t in st.session_state.schedule:
                if t.get("status") == "dead":
                    st.markdown(f"""
                    <div class="task-dead">
                        <div style="font-weight:700; font-size:15px; color:#FCA5A5;">❌ {t['title']}</div>
                        <div style="font-size:13px; margin-top:4px;">Phạm vi: {t['pages']} | Trạng thái: <b>ĐÃ ĐÓNG BĂNG TRO TÀN</b></div>
                    </div>
                    """, unsafe_allow_html=True)

            st.warning("⚠️ **Tác hại của sự trì hoãn:** Bỏ bê 1 ngày làm mất chuỗi lửa tích lũy và khiến quỹ thời gian còn lại bị thu hẹp đáng kể.")

        with col_adapt:
            st.markdown("#### 🔄 Cơ Chế Tái Lập Lịch & Thắp Lại Lửa Mới:")
            st.write("Thay vì dồn việc Ngày 1 sang Ngày 2 làm bạn ngợp bỏ cuộc, AI sẽ tự động cứu vãn bằng cách:")
            st.markdown("""
            1. **Ép hạ bậc mục tiêu:** Tự động điều chỉnh về **Mức 2 (Pareto)** hoặc **Mức 3 (MVP Tốc Chiến)**.
            2. **Gọt tỉa kiến thức rườm rà:** Giữ lại 60% phần cốt lõi nhất để đảm bảo qua môn an toàn.
            3. **Khởi động chuỗi lửa mới:** Cho phép bạn bắt đầu lại ngay từ hôm nay!
            """)

            if st.button("🚀 KÍCH HOẠT TÁI LẬP LỊCH THÍCH ỨNG & THẮP LẠI LỬA NGAY", type="primary", use_container_width=True):
                for t in st.session_state.schedule:
                    if t.get("status") == "dead":
                        t["status"] = "pending"
                        t["title"] = f"{t['title']} (Đã rút gọn Pareto)"
                        t["duration"] = 35
                st.session_state.simulated_overdue = False
                st.session_state.streak_lit = True   # Thắp lại ngọn lửa
                st.session_state.streak_days = 1     # Khởi đầu chuỗi mới ngày 1
                st.session_state.target_tier = "tier_3"
                st.success("✅ ĐÃ TÁI CẤU TRÚC LỘ TRÌNH THÀNH CÔNG! Mục tiêu điều chỉnh về Mức 3 (MVP), ngọn lửa mới đã được thắp sáng!")
                time.sleep(1.5)
                st.session_state.step = "3_workspace"
                st.rerun()

    else:
        # CHẤM CÔNG XÁC THỰC BÌNH THƯỜNG ĐỂ THẮP SÁNG CHUỖI LỬA
        st.markdown(f"""
        <div style="background:#FFF7ED; border:1px solid #FFEDD5; border-left:5px solid #F97316; border-radius:12px; padding:16px; margin-bottom:20px;">
            <div style="font-weight:700; color:#C2410C; font-size:16px;">🔥 THẮP SÁNG NGỌN LỬA HỌC TẬP HÔM NAY</div>
            <div style="font-size:13px; color:#9A3412; margin-top:2px;">
                Bạn đang có chuỗi <b>{st.session_state.streak_days} ngày liên tiếp</b>. Trả lời đúng câu hỏi dưới đây để duy trì và tăng chuỗi lửa lên <b>{st.session_state.streak_days + 1} ngày</b>!
            </div>
        </div>
        """, unsafe_allow_html=True)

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

                btn_confirm = st.form_submit_button("🔥 Xác thực & Thắp Sáng Chuỗi Lửa Hôm Nay ➔", type="primary", use_container_width=True)
                if btn_confirm:
                    if "B. Hiện tượng đối xứng" in ans_user:
                        task_today["status"] = "completed"
                        task_today["checkout_verified"] = True
                        st.session_state.streak_days += 1
                        st.session_state.streak_lit = True
                        st.success(f"🎉 CHÚC MỪNG! Đáp án chính xác tuyệt đối. Bạn đã nâng chuỗi lửa lên {st.session_state.streak_days} NGÀY LIÊN TIẾP! 🔥🔥🔥")
                        st.balloons()
                    else:
                        st.error("❌ Câu trả lời chưa chính xác. AI phát hiện bạn chưa nắm vững phần này. Vui lòng đọc lại trước khi nghiệm thu!")

        if task_today.get("status") == "completed":
            st.markdown(f"""
            <div class="task-completed">
                <div style="font-weight:800; color:#059669; font-size:17px;">🔥 CHUỖI LỬA ĐẠT MỐC {st.session_state.streak_days} NGÀY!</div>
                <div style="font-size:13px; color:#065F46; margin-top:4px;">Bạn đã hoàn thành xuất sắc nhiệm vụ hôm nay. Hãy duy trì đà tập trung này vào ngày mai nhé!</div>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Quay lại Không Gian Học Tập ➔"):
                st.session_state.step = "3_workspace"
                st.rerun()
