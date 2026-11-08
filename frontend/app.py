import streamlit as st
import datetime
import time

# ==============================================================================
# HỌC PHẦN: TRÍ TUỆ NHÂN TẠO - APPLICATION TRACK - NHÓM 9
# ĐỀ TÀI: HỆ THỐNG LẬP LỊCH THÍCH ỨNG & CHỐNG TRÌ HOÃN TÍCH HỢP AI
# VAI TRÒ: TV4 - FRONTEND DEVELOPER (UI/UX 4 MÀN HÌNH, TIMER & CLIENT LOGIC)
# ==============================================================================

st.set_page_config(
    page_title="AI.G9 - Lập Lịch Thích Ứng & Chống Trì Hoãn",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS cho phong cách Zero-Distraction UI hiện đại
st.markdown("""
<style>
    .main-header {
        font-size: 26px;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 5px;
    }
    .sub-header {
        font-size: 14px;
        color: #64748B;
        margin-bottom: 20px;
    }
    .card {
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        background-color: #FFFFFF;
        box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        margin-bottom: 12px;
    }
    .locked-card {
        padding: 16px;
        border-radius: 12px;
        border: 2px dashed #94A3B8;
        background-color: #F1F5F9;
        color: #64748B;
        opacity: 0.75;
    }
    .gray-task {
        background-color: #475569 !important;
        color: #F8FAFC !important;
        padding: 12px;
        border-radius: 8px;
        border-left: 6px solid #DC2626;
        text-decoration: line-through;
    }
    .active-task {
        background-color: #EFF6FF;
        border-left: 6px solid #2563EB;
        padding: 12px;
        border-radius: 8px;
    }
    .completed-task {
        background-color: #ECFDF5;
        border-left: 6px solid #10B981;
        padding: 12px;
        border-radius: 8px;
    }
    .badge-diff {
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    .badge-easy {
        background-color: #DCFCE7;
        color: #166534;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# 1. KHỞI TẠO STATE TOÀN CỤC (CLIENT STATE MANAGEMENT)
# ------------------------------------------------------------------------------
if "current_step" not in st.session_state:
    st.session_state.current_step = 1  # 1: Input & Quiz, 2: Feasibility & Target, 3: Workspace, 4: Checkout & Adaptive

if "branch" not in st.session_state:
    st.session_state.branch = "Nhánh A: Học & Ôn tập lý thuyết"

if "input_state" not in st.session_state:
    st.session_state.input_state = "2. Làm tiếp / Học tiếp (đã có tiến độ)"

if "deadline_days" not in st.session_state:
    st.session_state.deadline_days = 2  # Mặc định 2 ngày

if "daily_hours" not in st.session_state:
    st.session_state.daily_hours = 1.5  # 1.5 tiếng / ngày

# Dữ liệu Knowledge Map mẫu
if "knowledge_map" not in st.session_state:
    st.session_state.knowledge_map = [
        {"id": 1, "section": "Chương 1: Khái niệm & Perceptron cơ bản", "pages": "Trang 1-15", "difficulty": "Dễ", "duration": 30, "deducted": False},
        {"id": 2, "section": "Chương 2: Mạng Nơ-ron Tầng Ẩn (MLP)", "pages": "Trang 16-35", "difficulty": "Trung bình", "duration": 60, "deducted": False},
        {"id": 3, "section": "Chương 3: Thuật toán Backpropagation & Gradient Descent", "pages": "Trang 36-65", "difficulty": "Khó", "duration": 90, "deducted": False},
        {"id": 4, "section": "Chương 4: Regularization & Tránh Overfitting", "pages": "Trang 66-85", "difficulty": "Trung bình", "duration": 45, "deducted": False},
        {"id": 5, "section": "Chương 5: Mạng Nơ-ron Tích chập (CNN Architecture)", "pages": "Trang 86-120", "difficulty": "Khó", "duration": 105, "deducted": False}
    ]

# Dữ liệu Quiz chẩn đoán đầu vào
if "diagnostic_quiz" not in st.session_state:
    st.session_state.diagnostic_quiz = [
        {"id": 1, "sec_id": 1, "q": "Perceptron đơn tầng giải quyết được bài toán nào sau đây?", "options": ["XOR", "AND & OR", "Phi tuyến tính", "XNOR"], "ans": 1},
        {"id": 2, "sec_id": 2, "q": "Hàm kích hoạt phổ biến cho tầng ẩn giúp giảm vanishing gradient là gì?", "options": ["Sigmoid", "ReLU", "Step function", "Linear"], "ans": 1},
        {"id": 3, "sec_id": 3, "q": "Thuật toán Backpropagation dựa trên nguyên lý giải tích nào?", "options": ["Chuỗi Taylor", "Đạo hàm riêng (Chain rule)", "Tích phân Gauss", "Ma trận nghịch đảo"], "ans": 1}
    ]

if "selected_target" not in st.session_state:
    st.session_state.selected_target = "Mức 2: B (Pareto 70%)"

# Lịch học chi tiết
if "schedule_tasks" not in st.session_state:
    st.session_state.schedule_tasks = [
        {
            "id": "T1", "day": 1, "date": "Hôm nay", 
            "title": "Chương 2: Mạng Nơ-ron Tầng Ẩn (MLP)", 
            "pages": "Trang 16-35", "duration": 45, 
            "focus": "Nắm vững cơ chế feedforward, biểu diễn ma trận trọng số W và vector bias b.",
            "status": "pending",  # 'pending', 'completed', 'gray_dead'
            "is_dead": False
        },
        {
            "id": "T2", "day": 2, "date": "Ngày mai", 
            "title": "Chương 3: Thuật toán Backpropagation", 
            "pages": "Trang 36-65", "duration": 60, 
            "focus": "Hiểu cách lan truyền ngược sai số delta và cập nhật gradient qua các lớp.",
            "status": "pending",
            "is_dead": False
        }
    ]

if "is_overdue_simulated" not in st.session_state:
    st.session_state.is_overdue_simulated = False

if "checkout_verified" not in st.session_state:
    st.session_state.checkout_verified = False

# ------------------------------------------------------------------------------
# SIDEBAR: TIẾN TRÌNH 4 MÀN HÌNH & BẢNG ĐIỀU KHIỂN
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🧠 AI.G9 Scheduling")
    st.caption("UET.CS2046-7 | Nhóm 9 - Module Frontend (TV4)")
    st.write("---")
    
    st.markdown("**Luồng 4 Lớp Output:**")
    step_labels = {
        1: "1️⃣ Output 1: Input & Chẩn Đoán",
        2: "2️⃣ Output 2: Cổng Khóa Mục Tiêu",
        3: "3️⃣ Output 3: Không Gian Học Tập",
        4: "4️⃣ Output 4: Chấm Công & Chuyển Xám"
    }
    
    selected_step = st.radio(
        "Chuyển màn hình:",
        options=[1, 2, 3, 4],
        format_func=lambda x: step_labels[x],
        index=st.session_state.current_step - 1
    )
    if selected_step != st.session_state.current_step:
        st.session_state.current_step = selected_step
        st.rerun()

    st.write("---")
    st.markdown("### ⚡ Trình diễn Demo (Giảng viên)")
    st.caption("Nút giả lập kiểm thử cơ chế Chuyển Xám & Tái lập lịch tự động:")
    
    if st.button("🚨 Tua nhanh quá hạn 24h", use_container_width=True, type="secondary"):
        st.session_state.is_overdue_simulated = True
        for t in st.session_state.schedule_tasks:
            if t["day"] == 1 and t["status"] != "completed":
                t["status"] = "gray_dead"
                t["is_dead"] = True
        st.session_state.current_step = 4
        st.rerun()

    if st.button("🔄 Đặt lại dữ liệu gốc", use_container_width=True):
        st.session_state.is_overdue_simulated = False
        st.session_state.checkout_verified = False
        for t in st.session_state.schedule_tasks:
            t["status"] = "pending"
            t["is_dead"] = False
        st.rerun()

# ==============================================================================
# MÀN HÌNH 1: OUTPUT 1 - ĐẦU VÀO, KNOWLEDGE MAP & QUIZ CHẨN ĐOÁN
# ==============================================================================
if st.session_state.current_step == 1:
    st.markdown('<div class="main-header">Màn Hình 1: Đánh Giá Đầu Vào & Bóc Tách Tri Thức</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Phân tích tài liệu học thuật hoặc đề bài, sinh Knowledge Map và khấu trừ phần đã nắm vững.</div>', unsafe_allow_html=True)
    
    col_cfg, col_map = st.columns([1, 1], gap="large")
    
    with col_cfg:
        st.markdown("#### ⚙️ Thiết lập đầu vào")
        st.session_state.branch = st.selectbox(
            "Tình huống sử dụng:",
            ["Nhánh A: Học & Ôn tập lý thuyết", "Nhánh B: Chạy deadline dự án, bài tập lớn"]
        )
        
        st.session_state.input_state = st.radio(
            "Trạng thái tiến độ thực tế:",
            [
                "1. Mới bắt đầu (0%) - Học mới / Làm mới hoàn toàn",
                "2. Làm tiếp / Học tiếp (đã có tiến độ một phần)",
                "3. Học lại / Làm lại (ôn tập củng cố hoặc sửa bài)"
            ]
        )
        
        uploaded_file = st.file_uploader(
            "Tải lên tài liệu học thuật / Đề bài (.pdf, .docx, .txt):", 
            type=["pdf", "docx", "txt", "md"]
        )
        if uploaded_file:
            st.success(f"Đã đọc file: {uploaded_file.name} (Kích thước: {uploaded_file.size} bytes)")
        else:
            st.info("💡 Chưa tải file: Đang dùng dữ liệu demo chuẩn môn 'Trí tuệ nhân tạo - Nhập môn Học sâu'")
            
        c1, c2 = st.columns(2)
        with c1:
            st.session_state.deadline_days = st.number_input("Hạn chót còn lại (ngày):", min_value=1, max_value=30, value=st.session_state.deadline_days)
        with c2:
            st.session_state.daily_hours = st.number_input("Quỹ thời gian học/ngày (giờ):", min_value=0.5, max_value=12.0, value=st.session_state.daily_hours, step=0.5)

    with col_map:
        st.markdown("#### 🗺️ Bản đồ cấu trúc (Knowledge Map)")
        st.caption("AI đã bóc tách tài liệu thành 5 học phần nhỏ kèm độ khó & thời lượng ước tính:")
        
        total_time_all = sum(sec["duration"] for sec in st.session_state.knowledge_map)
        rem_time = sum(sec["duration"] for sec in st.session_state.knowledge_map if not sec["deducted"])
        
        for sec in st.session_state.knowledge_map:
            badge_class = "badge-diff" if sec["difficulty"] == "Khó" else "badge-easy"
            status_text = "~~" if sec["deducted"] else ""
            st.markdown(f"""
            <div style="border: 1px solid #E2E8F0; padding: 10px; border-radius: 8px; margin-bottom: 8px; background-color: {'#F8FAFC' if sec['deducted'] else '#FFFFFF'};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong>{status_text}{sec['section']}{status_text}</strong>
                    <span class="{badge_class}">{sec['difficulty']}</span>
                </div>
                <div style="font-size: 13px; color: #64748B; margin-top: 4px;">
                    {sec['pages']} • ⏱️ {sec['duration']} phút {'• ✅ <b style="color:#10B981">Đã khấu trừ</b>' if sec['deducted'] else ''}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        st.metric("Tổng thời lượng cần học:", f"{rem_time} phút", delta=f"-{total_time_all - rem_time} phút đã khấu trừ" if total_time_all > rem_time else None)

    # KHU VỰC QUIZ CHẨN ĐOÁN HOẶC BẢN NHÁP
    st.write("---")
    if "1. Mới bắt đầu" in st.session_state.input_state:
        st.info("ℹ️ Trạng thái 1 (Mới bắt đầu 0%): Hệ thống tự động bỏ qua Quiz chẩn đoán và giữ 100% khối lượng nội dung vào lộ trình.")
        if st.button("Tiếp tục sang Màn hình 2 ➡️", type="primary"):
            st.session_state.current_step = 2
            st.rerun()
    else:
        st.markdown("#### 📝 Quiz Chẩn Đoán Đầu Vào (Diagnostic Quiz)")
        st.caption("Trả lời đúng câu hỏi sẽ giúp khấu trừ ngay phần kiến thức bạn đã nắm vững, không cần học lại!")
        
        quiz_answers = {}
        for q in st.session_state.diagnostic_quiz:
            quiz_answers[q["id"]] = st.radio(
                f"**Câu hỏi {q['id']}:** {q['q']}",
                options=range(len(q["options"])),
                format_func=lambda i, opt=q["options"]: opt[i],
                key=f"diag_q_{q['id']}"
            )
            
        if st.button("🚀 Nộp bài chẩn đoán & Khấu trừ tiến độ", type="primary"):
            passed_sec_ids = []
            for q in st.session_state.diagnostic_quiz:
                if quiz_answers[q["id"]] == q["ans"]:
                    passed_sec_ids.append(q["sec_id"])
            
            for sec in st.session_state.knowledge_map:
                if sec["id"] in passed_sec_ids:
                    sec["deducted"] = True
            
            st.success(f"🎉 Kết quả chẩn đoán: Bạn đã nắm vững {len(passed_sec_ids)} học phần! Hệ thống đã tự động gạch bỏ và chỉ lập lịch cho phần còn lại.")
            time.sleep(1)
            st.session_state.current_step = 2
            st.rerun()

# ==============================================================================
# MÀN HÌNH 2: OUTPUT 2 - CỔNG THỰC TẾ & MA TRẬN KHÓA MỤC TIÊU
# ==============================================================================
elif st.session_state.current_step == 2:
    st.markdown('<div class="main-header">Màn Hình 2: Cổng Thực Tế & Lựa Chọn Mục Tiêu (Ma Trận 4×3)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Kiểm tra tải nhận thức dựa trên công thức toán học so sánh thời gian tối thiểu Tmin và thời gian sẵn có Tavail.</div>', unsafe_allow_html=True)
    
    # Tính toán tải nhận thức Heuristic Gate
    rem_sections = [s for s in st.session_state.knowledge_map if not s["deducted"]]
    T_min = sum(s["duration"] for s in rem_sections) # phút
    T_avail = st.session_state.deadline_days * st.session_state.daily_hours * 60 # phút
    
    # Kiểm tra điều kiện khóa cứng
    is_tier_1_locked = (T_min > T_avail)
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Thời gian tối thiểu (Tmin)", f"{T_min} phút")
    m2.metric("Thời gian sẵn có (Tavail)", f"{T_avail:.0f} phút")
    m3.metric("Số ngày còn lại", f"{st.session_state.deadline_days} ngày")
    m4.metric("Chỉ số tải nhận thức", f"{(T_min/T_avail*100 if T_avail>0 else 100):.1f}%", delta="Quá tải!" if is_tier_1_locked else "Khả thi", delta_color="inverse" if is_tier_1_locked else "normal")
    
    st.write("---")
    
    if is_tier_1_locked:
        st.error("⚠️ **CẢNH BÁO TẢI NHẬN THỨC (FEASIBILITY GATE ACTIVATED)**: Quỹ thời gian còn lại không đủ để hấp thu toàn bộ kiến thức đạt điểm A/A+ một cách an toàn. Mục tiêu Mức 1 đã bị khóa cứng để chống ảo tưởng và giảm nguy cơ bỏ cuộc!")
    else:
        st.success("✅ **ĐIỀU KIỆN KHẢ THI ĐẠT CHUẨN**: Quỹ thời gian đủ đáp ứng tất cả các cấp độ mục tiêu.")
        
    st.markdown("#### 🎯 Chọn gói lộ trình mục tiêu:")
    c_m1, c_m2, c_m3 = st.columns(3, gap="medium")
    
    # THẺ MỨC 1: A / A+
    with c_m1:
        if is_tier_1_locked:
            st.markdown("""
            <div class="locked-card">
                <h3>🔒 Mức 1: Xuất sắc (A / A+)</h3>
                <p><b>Trạng thái:</b> <span style="color:#DC2626; font-weight:700;">ĐÃ KHÓA CỨNG</span></p>
                <p style="font-size:13px;"><i>Cảnh báo: Tmin ({T_min}p) > Tavail ({T_avail:.0f}p). Vượt quá giới hạn nhận thức con người.</i></p>
                <hr>
                <ul style="font-size:13px;">
                    <li>Lịch học 100% lý thuyết + bài tập nâng cao</li>
                    <li>Ôn tập ngắt quãng (Spaced Repetition)</li>
                </ul>
            </div>
            """.replace("{T_min}", str(T_min)).replace("{T_avail}", f"{T_avail:.0f}"), unsafe_allow_html=True)
            st.button("Không thể chọn", disabled=True, key="btn_tier1_locked", use_container_width=True)
        else:
            st.markdown("""
            <div class="card" style="border: 2px solid #2563EB;">
                <h3 style="color:#1E3A8A;">🏆 Mức 1: Xuất sắc (A / A+)</h3>
                <p><b>Khối lượng:</b> 100% nội dung + Nâng cao</p>
                <hr>
                <ul style="font-size:13px;">
                    <li>Nắm vững toàn bộ chứng minh toán học</li>
                    <li>Làm trọn bộ bài tập & quiz ôn ngắt quãng</li>
                    <li>Thời gian: ~2-3 giờ/ngày</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Chọn Mức 1 (A/A+)", type="primary" if st.session_state.selected_target == "Mức 1: A/A+" else "secondary", use_container_width=True):
                st.session_state.selected_target = "Mức 1: A/A+"
                st.rerun()

    # THẺ MỨC 2: B (PARETO 70%)
    with c_m2:
        st.markdown("""
        <div class="card" style="border: 2px solid #059669;">
            <h3 style="color:#059669;">⚖️ Mức 2: Khá - Giỏi (B - Pareto)</h3>
            <p><b>Khối lượng:</b> 60-70% trọng số cốt lõi</p>
            <hr>
            <ul style="font-size:13px;">
                <li>Tập trung phần trọng tâm chiếm nhiều điểm nhất</li>
                <li>Lược bỏ các chứng minh toán rườm rà không thi</li>
                <li>Tiến độ chuẩn: 45–60 phút/ngày</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Mức 2 (B - Pareto)", type="primary" if "Mức 2" in st.session_state.selected_target else "secondary", use_container_width=True):
            st.session_state.selected_target = "Mức 2: B (Pareto 70%)"
            st.rerun()

    # THẺ MỨC 3: MVP (CỨU NÉT)
    with c_m3:
        st.markdown("""
        <div class="card" style="border: 2px solid #D97706;">
            <h3 style="color:#D97706;">🛡️ Mức 3: Chống Cháy (MVP / Cứu nét)</h3>
            <p><b>Khối lượng:</b> Khung sườn cốt tử tối thiểu</p>
            <hr>
            <ul style="font-size:13px;">
                <li>Cheat-sheet công thức / khái niệm AI tóm tắt sẵn</li>
                <li>Lịch đọc tốc chiến 20–30 phút/ngày</li>
                <li>Đảm bảo chắc chắn qua môn không bị điểm liệt</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Chọn Mức 3 (MVP)", type="primary" if "Mức 3" in st.session_state.selected_target else "secondary", use_container_width=True):
            st.session_state.selected_target = "Mức 3: MVP (Chống cháy)"
            st.rerun()

    st.write("---")
    st.markdown(f"**Lựa chọn hiện tại của bạn:** `{st.session_state.selected_target}`")
    
    col_back, col_next = st.columns([1, 1])
    with col_back:
        if st.button("⬅️ Quay lại Màn hình 1"):
            st.session_state.current_step = 1
            st.rerun()
    with col_next:
        if st.button("Khởi tạo Lộ trình học ➡️", type="primary"):
            st.session_state.current_step = 3
            st.rerun()

# ==============================================================================
# MÀN HÌNH 3: OUTPUT 3 - KHÔNG GIAN HỌC TẬP CHỐNG XAO NHÃNG (ZERO-DISTRACTION)
# ==============================================================================
elif st.session_state.current_step == 3:
    st.markdown('<div class="main-header">Màn Hình 3: Không Gian Học Tập Tập Trung (Zero-Distraction Workspace)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Màn hình chia đôi: Bên trái là nhiệm vụ theo ngày kèm Pomodoro, bên phải là trợ lý tra cứu tại chỗ không mở tab mới.</div>', unsafe_allow_html=True)
    
    left_col, right_col = st.columns([1.1, 0.9], gap="large")
    
    # CỘT TRÁI: TO-DO LIST THEO NGÀY + POMODORO TIMER
    with left_col:
        st.markdown("#### 📋 Lộ Trình To-Do List Theo Ngày")
        
        for task in st.session_state.schedule_tasks:
            is_dead = task.get("is_dead", False)
            status = task.get("status", "pending")
            
            if is_dead:
                card_style = "gray-task"
                icon = "💀 [QUÁ HẠN 24H - DEAD TASK]"
            elif status == "completed":
                card_style = "completed-task"
                icon = "✅ [HOÀN THÀNH]"
            else:
                card_style = "active-task"
                icon = "📌 [NHIỆM VỤ HÔM NAY]"
                
            st.markdown(f"""
            <div class="{card_style}">
                <div style="font-weight: 700; font-size: 15px;">{icon} {task['title']}</div>
                <div style="font-size: 13px; margin: 4px 0;"><b>Phạm vi:</b> {task['pages']} | <b>Thời lượng:</b> {task['duration']} phút</div>
                <div style="font-size: 13px;"><b>Trọng tâm cần nắm:</b> {task['focus']}</div>
            </div>
            """, unsafe_allow_html=True)
            st.write("")
            
        st.markdown("#### ⏱️ Đồng Hồ Pomodoro 25 Phút")
        st.caption("Chống suy giảm tập trung do video ngắn. Tập trung sâu không ngắt quãng:")
        
        c_p1, c_p2 = st.columns([2, 1])
        with c_p1:
            p_time = st.selectbox("Chọn chu kỳ tập trung:", [25, 15, 45, 50], index=0)
        with c_p2:
            st.write("")
            start_pomo = st.button("▶️ Bắt đầu Pomodoro", use_container_width=True)
            
        if start_pomo:
            progress_bar = st.progress(0)
            status_box = st.empty()
            status_box.info(f"Đang đếm ngược {p_time} phút tập trung cao độ... Hãy tắt Zalo và thông báo điện thoại!")
            for pct in range(1, 101, 10):
                time.sleep(0.15)
                progress_bar.progress(pct)
            status_box.success("🔔 Kính koong! Hết 25 phút tập trung! Bạn xứng đáng nghỉ ngơi 5 phút.")
            st.balloons()

    # CỘT PHẢI: TRỢ LÝ TRA CỨU TẠI CHỖ (ZERO-DISTRACTION SEARCH)
    with right_col:
        st.markdown("#### 🔍 Trợ Lý Tra Cứu Tại Chỗ (Zero-Distraction Search)")
        st.markdown("""
        <div style="font-size: 12px; color: #475569; background: #F8FAFC; padding: 8px; border-radius: 6px; border-left: 3px solid #6366F1; margin-bottom: 12px;">
            <b>Rào chắn Prompt Guardrail:</b> Câu trả lời cô đọng dưới 80 từ, chỉ trích xuất định nghĩa và công thức từ tài liệu đã nạp. Tuyệt đối không dẫn link ngoài, không gợi ý lan man!
        </div>
        """, unsafe_allow_html=True)
        
        query = st.text_input("Gõ thuật ngữ cần tra cứu (VD: ReLU, Chain rule, Gradient):", placeholder="Nhập từ khóa...")
        
        # Mô phỏng phản hồi từ RAG Engine của TV2
        knowledge_base = {
            "relu": "<b>ReLU (Rectified Linear Unit)</b>: Hàm kích hoạt f(x) = max(0, x). Ưu điểm chính là tránh hiện tượng triệt tiêu gradient (vanishing gradient) ở vùng dương và tính toán cực nhanh vì không có hàm số mũ. (Trích từ Chương 2, Trang 24)",
            "gradient": "<b>Gradient Descent</b>: Thuật toán tối ưu hóa điều chỉnh vector trọng số W ngược hướng với gradient của hàm mất mát: W = W - alpha * dL/dW, trong đó alpha là learning rate. (Trích từ Chương 3, Trang 42)",
            "chain rule": "<b>Quy tắc chuỗi (Chain Rule)</b>: Nền tảng của Backpropagation, tính đạo hàm riêng của hàm hợp: dz/dx = (dz/dy) * (dy/dx). Cho phép truyền sai số từ output ngược về từng lớp ẩn. (Trích từ Chương 3, Trang 50)"
        }
        
        if query:
            q_lower = query.strip().lower()
            found = False
            for k, val in knowledge_base.items():
                if k in q_lower:
                    st.markdown(f"""
                    <div style="background-color: #F0FDF4; border: 1px solid #BBF7D0; padding: 12px; border-radius: 8px;">
                        <span style="color: #166534; font-weight: 600;">📖 Định nghĩa trích xuất tức thì:</span><br>
                        <p style="margin-top: 6px; font-size: 14px; color: #1E293B;">{val}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    found = True
                    break
            if not found:
                st.markdown(f"""
                <div style="background-color: #F8FAFC; border: 1px solid #E2E8F0; padding: 12px; border-radius: 8px;">
                    <span style="color: #475569; font-weight: 600;">📖 Trích xuất cô đọng (&lt;80 từ):</span><br>
                    <p style="margin-top: 6px; font-size: 14px; color: #1E293B;"><b>{query}</b>: Khái niệm kỹ thuật được đề cập trong tài liệu học tập của môn. AI xác nhận đây là nội dung cốt lõi của phần ôn tập hôm nay.</p>
                </div>
                """, unsafe_allow_html=True)
                
        st.write("---")
        st.markdown("#### 🏁 Nghiệm thu kết quả trong ngày:")
        if st.button("Chuyển sang Màn hình Chấm công cuối ngày ➡️", type="primary", use_container_width=True):
            st.session_state.current_step = 4
            st.rerun()

# ==============================================================================
# MÀN HÌNH 4: OUTPUT 4 - CHẤM CÔNG XÁC THỰC (4A) & CHUYỂN XÁM ÉP TÁI LẬP LỊCH (4B)
# ==============================================================================
elif st.session_state.current_step == 4:
    st.markdown('<div class="main-header">Màn Hình 4: Chấm Công Xác Thực & Đóng Băng Chuyển Xám</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Cơ chế kỷ luật học tập: Nghiệm thu qua câu hỏi kiến thức hoặc đóng băng khi quá hạn 24h để tái lập lịch thích ứng.</div>', unsafe_allow_html=True)
    
    # KIỂM TRA TRẠNG THÁI: CHUYỂN XÁM HAY CHẤM CÔNG BÌNH THƯỜNG
    has_gray_dead = any(t.get("status") == "gray_dead" for t in st.session_state.schedule_tasks)
    
    if has_gray_dead or st.session_state.is_overdue_simulated:
        # ----------------------------------------------------------------------
        # MÀN HÌNH 4B: KỊCH BẢN CHUYỂN XÁM (DEAD TASK & ADAPTIVE RESCHEDULING)
        # ----------------------------------------------------------------------
        st.error("🛑 **HỆ THỐNG ĐÃ ĐÓNG BĂNG VÌ QUÁ HẠN 24H (CHUYỂN XÁM KÍCH HOẠT)**")
        
        c_left, c_right = st.columns([1, 1], gap="large")
        with c_left:
            st.markdown("#### 💀 Nhiệm vụ bị đóng băng (Dead Task):")
            for t in st.session_state.schedule_tasks:
                if t.get("status") == "gray_dead":
                    st.markdown(f"""
                    <div class="gray-task">
                        <b>{t['title']}</b> ({t['pages']})<br>
                        <span style="font-size: 13px;">Trạng thái: BỎ DỞ QUÁ 24H - LỘ TRÌNH CŨ ĐÃ BỊ HỦY BỎ</span>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write("")
                    
            st.warning("⚠️ **Hệ quả của sự trì hoãn:** Nhiệm vụ chưa hoàn thành bị dồn sang ngày tiếp theo, quỹ thời gian bị thu hẹp đột ngột.")

        with c_right:
            st.markdown("#### 🔄 Cơ Chế Tự Động Tái Lập Lịch Thích Ứng")
            st.markdown("""
            Khi bị Chuyển Xám, hệ thống **không cộng dồn mù quáng** khiến người dùng quá tải, mà tự động áp dụng 1 trong 2 giải pháp thích ứng:
            1. **Giải pháp 1:** Ép hạ mục tiêu từ **Mức 1 (A/A+) ➔ Mức 2 (B - Pareto)** hoặc **Mức 3 (MVP)**.
            2. **Giải pháp 2:** Tái phân bổ khối lượng vào các ngày còn lại theo thuật toán Heuristic.
            """)
            
            if st.button("🚀 KÍCH HOẠT TÁI LẬP LỊCH THÍCH ỨNG NGAY", type="primary", use_container_width=True):
                # Tái lập lịch: Chuyển task sang ngày 2, hạ bậc mục tiêu nếu đang ở mức 1
                for t in st.session_state.schedule_tasks:
                    if t.get("status") == "gray_dead":
                        t["status"] = "pending"
                        t["day"] = 2
                        t["title"] = f"{t['title']} [Dồn lịch + Rút gọn]"
                        t["duration"] = 30  # Rút gọn thời lượng theo chuẩn Pareto
                        t["is_dead"] = False
                st.session_state.is_overdue_simulated = False
                st.session_state.selected_target = "Mức 3: MVP (Chống cháy - Sau tái lập lịch)"
                st.success("✅ ĐÃ TÁI LẬP LỊCH THÀNH CÔNG! Mục tiêu tự động điều chỉnh về Mức 3 (MVP) để đảm bảo an toàn vượt qua môn học.")
                time.sleep(1.5)
                st.session_state.current_step = 3
                st.rerun()
                
    else:
        # ----------------------------------------------------------------------
        # MÀN HÌNH 4A: POPUP CHẤM CÔNG XÁC THỰC (VERIFICATION CHECK-OUT)
        # ----------------------------------------------------------------------
        st.markdown("#### 🎫 Nghiệm Thu Nhiệm Vụ Hôm Nay (Check-Out Gate)")
        st.caption("Để tránh gian lận 'bấm hoàn thành cho có', bạn cần trả lời đúng câu hỏi kiểm chứng nội dung được giao trong ngày.")
        
        target_task = st.session_state.schedule_tasks[0]
        st.info(f"Nhiệm vụ đang nghiệm thu: **{target_task['title']}** ({target_task['pages']})")
        
        with st.form("checkout_form"):
            st.markdown("**Câu hỏi kiểm tra nhanh (AI Verification):**")
            st.write("Tại sao việc khởi tạo trọng số W bằng 0 trong mạng nơ-ron sâu là một sai lầm?")
            
            co_choice = st.radio(
                "Chọn đáp án đúng nhất:",
                [
                    "A. Vì thuật toán sẽ chạy quá nhanh làm cháy CPU",
                    "B. Dẫn đến tính đối xứng (Symmetry Problem), tất cả các nơ-ron ẩn sẽ học giống hệt nhau",
                    "C. Làm cho hàm mất mát luôn đạt giá trị âm",
                    "D. Không ảnh hưởng gì, đây là phương pháp chuẩn"
                ]
            )
            
            submit_checkout = st.form_submit_button("Xác thực & Chấm công hoàn thành", use_container_width=True)
            
            if submit_checkout:
                if "B. Dẫn đến tính đối xứng" in co_choice:
                    target_task["status"] = "completed"
                    st.session_state.checkout_verified = True
                    st.success("🎉 CHÚC MỪNG! Đáp án chính xác 100%. Nhiệm vụ đã được xác thực chuyển sang Màu Xanh (Hoàn thành)!")
                    st.balloons()
                else:
                    st.error("❌ Đáp án chưa chính xác! AI phát hiện bạn chưa nắm vững nội dung này. Vui lòng đọc lại trước khi chấm công.")
                    
        if st.session_state.checkout_verified:
            st.write("---")
            st.markdown("#### 🌟 Kết quả tiến độ cập nhật:")
            st.markdown(f"""
            <div class="completed-task">
                <b>✅ HOÀN THÀNH: {target_task['title']}</b><br>
                Thời gian ghi nhận: 45 phút tập trung sâu | Chấm công xác thực: HỢP LỆ
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Quay lại Không gian học tập ➡️"):
                st.session_state.current_step = 3
                st.rerun()
