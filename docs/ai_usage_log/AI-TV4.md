# NHẬT KÝ SỬ DỤNG TRÍ TUỆ NHÂN TẠO (AI USAGE LOG)
**Học phần:** Trí tuệ Nhân tạo - UET.CS2046-7 (Application Track)  
**Nhóm 9:** Hệ thống Lập lịch Thích ứng & Chống Trì hoãn Tích hợp AI  
**Thành viên phụ trách:** TV4 - Frontend Developer (UI/UX 4 Màn hình, Timer & Client Logic)  

---

## 1. Nhật Ký Tương Tác 01: Thiết Kế Giao Diện Zero-Distraction & Luồng 4 Lớp Output

- **Mã tương tác:** `AI-TV4-001`
- **Thời gian & Công cụ AI:** 07/11/2026 – Công cụ: Gemini 3.8 Flash
- **Mục đích:** Thiết kế cấu trúc giao diện Frontend Streamlit thể hiện trực quan luồng 4 lớp Output (Knowledge Map & Quiz, Feasibility Gate, Không gian học tập chia đôi, Chấm công & Chuyển Xám) chống xao nhãng cho sinh viên.
- **Prompt đầy đủ:**  
  > "Tôi phụ trách Frontend (TV4) cho đồ án 'Hệ thống lập lịch thích ứng & chống trì hoãn tích hợp AI'. Hệ thống có 4 lớp output: 1. Đánh giá đầu vào (Knowledge map, Quiz khấu trừ), 2. Cổng thực tế Feasibility Gate (so sánh Tmin và Tavail để khóa mức A/A+), 3. Không gian học tập (To-do list + Pomodoro 25 phút + Zero-distraction search tại chỗ <80 từ), 4. Chấm công xác thực và kịch bản Chuyển Xám khi quá hạn 24h. Hãy thiết kế cấu trúc giao diện Streamlit với layout rõ ràng, CSS hiện đại và thanh điều hướng 4 bước."
- **Phản hồi đầy đủ:**  
  AI cung cấp khung Streamlit sử dụng `st.sidebar.radio` làm stepper điều hướng, kết hợp `st.columns` chia đôi màn hình và các thẻ card CSS tùy biến màu sắc theo trạng thái công việc (active, completed, gray_dead).
- **Nhận xét, đánh giá:**  
  Ý tưởng chia đôi màn hình (Split-screen) giữa To-do list và Tra cứu tại chỗ của AI rất sát với nguyên lý Zero-Distraction UI. Tuy nhiên, AI ban đầu đề xuất dùng các pop-up alert mặc định của Streamlit gây gián đoạn luồng làm việc của người dùng và chưa có cơ chế mô phỏng quá hạn 24h phục vụ việc demo trước giảng viên.
- **Nội dung được sử dụng:**  
  Khung layout 4 màn hình, cấu trúc chia cột `st.columns([1.1, 0.9])` cho không gian học tập, cấu trúc lưu trữ dữ liệu phiên bằng `st.session_state`.
- **Nội dung chỉnh sửa / loại bỏ:**  
  - Loại bỏ các dialog rời rạc, tích hợp thẳng biểu mẫu xác thực Check-out vào giao diện trực quan.  
  - Tự bổ sung nút bấm chuyên dụng `⚡ Tua nhanh quá hạn 24h` trên Sidebar để phục vụ kịch bản kiểm thử mô phỏng Chuyển Xám ngay trên lớp học.  
  - Bổ sung rào chắn độ dài cho khung tra cứu (<80 từ).
- **Cách kiểm chứng:**  
  Khởi chạy trên máy local qua lệnh `python -m streamlit run frontend/app.py`, bấm chuyển lần lượt qua cả 4 màn hình và kiểm tra phản hồi trực quan trên trình duyệt Chrome.
- **Kết quả áp dụng:**  
  Tích hợp hoàn chỉnh vào file `frontend/app.py` thuộc module Frontend của TV4.

---

## 2. Nhật Ký Tương Tác 02: Xây Dựng Logic Cổng Khóa Mục Tiêu (Feasibility Gate) Trên Client

- **Mã tương tác:** `AI-TV4-002`
- **Thời gian & Công cụ AI:** 08/11/2026 – Công cụ: Gemini 3.8 Flash
- **Mục đích:** Xây dựng logic hiển thị động tại Màn hình 2, tự động tính toán tổng thời gian học tối thiểu $T_{min}$ và so sánh với $T_{avail}$ để kích hoạt trạng thái khóa cứng thẻ Mức 1 (A/A+).
- **Prompt đầy đủ:**  
  > "Viết logic client bằng Python trên Streamlit tính thời gian tối thiểu T_min = sum(duration của các section chưa khấu trừ). Tính T_avail = deadline_days * daily_hours * 60. Nếu T_min > T_avail thì vô hiệu hóa nút chọn Mức 1 (A/A+), đổi giao diện sang thẻ xám locked-card và hiện cảnh báo quá tải nhận thức."
- **Phản hồi đầy đủ:**  
  AI sinh đoạn code so sánh `is_tier_1_locked = T_min > T_avail`, sử dụng tham số `disabled=True` của `st.button` và hiển thị khối cảnh báo `st.error()`.
- **Nhận xét, đánh giá:**  
  Đoạn code hoạt động chính xác về mặt logic số học, nhưng thẻ khóa bị chìm và thiếu giải thích nguyên nhân định lượng khiến người dùng không hiểu tại sao bị khóa.
- **Nội dung được sử dụng:**  
  Biểu thức logic so sánh và thuộc tính khóa `disabled=True`.
- **Nội dung chỉnh sửa / loại bỏ:**  
  - Thiết kế thêm CSS class `.locked-card` với viền nét đứt màu xám và huy hiệu cảnh báo đỏ rõ ràng.  
  - Hiển thị trực quan chỉ số tải nhận thức phần trăm: `(T_min / T_avail) * 100%` kèm số phút cụ thể để minh bạch lý do khóa mục tiêu.
- **Cách kiểm chứng:**  
  Thử nghiệm kịch bản: Giảm hạn chót xuống còn 1 ngày (quỹ thời gian 90 phút) trong khi tài liệu cần 225 phút -> Thẻ Mức 1 lập tức chuyển sang màu xám và nút bấm bị vô hiệu hóa.
- **Kết quả áp dụng:**  
  Tích hợp vào Màn hình 2 của ứng dụng `frontend/app.py`.
