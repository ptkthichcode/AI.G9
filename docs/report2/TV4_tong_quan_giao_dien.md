# PHẦN 1: TỔNG QUAN HỆ THỐNG, LUỒNG 4 LỚP OUTPUT & THIẾT KẾ GIAO DIỆN (UI WIREFRAME 4 MÀN HÌNH)
**Thành viên phụ trách:** TV4 - Frontend Developer (UI/UX 4 Màn hình, Timer & Client Logic)  
**Học phần:** Trí tuệ Nhân tạo (UET.CS2046-7) - Nhóm 9  

---

## 1. Triết Lý Thiết Kế Giao Diện: Zero-Distraction UI
Để giải quyết tận gốc hội chứng phân mảnh chú ý và sự trì hoãn, giao diện Frontend của hệ thống AI.G9 được thiết kế dựa trên 3 nguyên tắc cốt lõi:
1. **Giao diện khép kín (Self-contained Workspace):** Toàn bộ việc đọc nhiệm vụ, đếm thời gian tập trung (Pomodoro 25 phút) và tra cứu thuật ngữ diễn ra ngay trên một màn hình duy nhất, triệt tiêu nhu cầu mở tab trình duyệt mới.
2. **Minh bạch tải nhận thức & Cơ chế Gamification Chuỗi Lửa (Focus Streak):** 
   - Trực quan hóa tỷ lệ phần trăm giữa thời gian tối thiểu để nắm vững kiến thức ($T_{min}$) và quỹ thời gian thực tế ($T_{avail}$). Khi phát hiện nguy cơ quá tải, hệ thống khóa cứng các mục tiêu ảo tưởng để bảo vệ người học.
   - **Chuỗi Lửa Tập Trung (Phong cách Duolingo / TikTok Streak):** Khuyến khích người học duy trì việc học hàng ngày bằng huy hiệu Chuỗi Lửa rực cháy. Khi hoàn thành bài học và vượt qua kiểm tra nghiệm thu, chuỗi lửa được tăng thêm 1 ngày. Nếu trì hoãn bỏ bê quá 24h, ngọn lửa bị dập tắt chuyển sang màu xám tro tàn (Dead Task) và hệ thống ép tái lập lịch thích ứng.
3. **Kỷ luật trực quan (Visual Discipline):** Trạng thái nhiệm vụ được phân định bằng màu sắc trực quan:
   - 🔵 **Màu Xanh lam (Active):** Nhiệm vụ được giao trong ngày.
   - 🟢 **Màu Xanh lá (Completed):** Nhiệm vụ đã vượt qua bài chấm công xác thực kiến thức.
   - ⚪ **Màu Xám đậm (Dead Task):** Nhiệm vụ bỏ bê quá 24h bị đóng băng, bắt buộc kích hoạt cơ chế tái lập lịch thích ứng.

---

## 2. Kiến Trúc Luồng 4 Lớp Output Của Hệ Thống

### Màn hình 1: Output 1 - Đánh Giá Đầu Vào & Bóc Tách Tri Thức (Knowledge Map & Diagnostic Quiz)
- **Chức năng:** Tiếp nhận tài liệu (.pdf, .docx, .txt), cho phép chọn giữa 2 Tình huống (Nhánh A: Học lý thuyết / Nhánh B: Làm dự án) và 3 Trạng thái đầu vào (Mới 0%, Làm tiếp, Làm lại).
- **Trực quan hóa:** Hiển thị **Knowledge Map** gồm danh sách các học phần được chia nhỏ kèm số trang, độ khó và thời lượng đọc.
- **Client Logic:** Đối với trạng thái 2 và 3, giao diện cung cấp bộ **Quiz chẩn đoán 5–10 câu**. Khi người dùng trả lời đúng các câu hỏi, hệ thống tự động gạch bỏ (khấu trừ) phần kiến thức tương ứng trên Knowledge Map và giảm tổng thời gian cần học.

### Màn hình 2: Output 2 - Cổng Thực Tế & Lựa Chọn Mục Tiêu (Feasibility Gate & Ma Trận 4×3)
- **Chức năng:** So sánh động giữa $T_{min}$ (thời gian đọc thực tế của các phần còn lại) và $T_{avail}$ (tổng thời gian người học có thể bỏ ra từ nay đến deadline).
- **Cơ chế Khóa cứng (Hard-lock):** Khi $T_{min} > T_{avail}$, thẻ **Mức 1 (Xuất sắc - A/A+)** lập tức chuyển sang giao diện xám nét đứt (`.locked-card`), nút bấm bị vô hiệu hóa kèm cảnh báo quá tải nhận thức. Người học chỉ được phép chọn **Mức 2 (B - Pareto 70%)** hoặc **Mức 3 (MVP - Cứu nét)**.

### Màn hình 3: Output 3 - Không Gian Học Tập Tập Trung (Zero-Distraction Workspace)
- **Bố cục chia đôi màn hình (Split-Screen):**
  - **Cột trái:** Lộ trình công việc theo ngày (mỗi task ghi rõ mục tiêu, số trang, thời lượng 45 phút, trọng tâm cần nắm) tích hợp **Đồng hồ Pomodoro 25 phút** đếm ngược và thanh tiến độ.
  - **Cột phải:** Khung **Trợ lý Tra cứu Tại Chỗ (Zero-Distraction Search)**. Người học gõ từ khóa khó hiểu, hệ thống trích xuất định nghĩa ngắn gọn dưới 80 từ kèm vị trí trang trong tài liệu, hoàn toàn không có link liên kết ra ngoài để bảo vệ sự tập trung.

### Màn hình 4: Output 4 - Chấm Công Xác Thực & Đóng Băng Chuyển Xám
- **Màn hình 4A (Nghiệm thu Check-out):** Cuối ngày, thay vì nút hoàn thành thông thường, hệ thống mở cửa sổ xác thực gồm 1–2 câu hỏi trọng tâm của bài học trong ngày. Trả lời đúng, nhiệm vụ mới chuyển sang Màu Xanh hoàn thành.
- **Màn hình 4B (Đóng băng & Tái lập lịch):** Khi người học bỏ bê quá 24h, nhiệm vụ cũ chuyển thành **Màu Xám (Dead Task)** và toàn bộ lịch trình cũ bị khóa. Giao diện cung cấp nút **Kích hoạt tái lập lịch thích ứng** để tự động ép hạ mục tiêu (từ A -> B hoặc MVP) hoặc tái phân bổ khối lượng cho các ngày tiếp theo mà không gây dồn ép quá tải.
- **Công cụ Hỗ trợ Demo:** Bổ sung nút **"⚡ Tua nhanh quá hạn 24h"** trên thanh điều hướng bên trái để giả lập tức thì tình huống trễ hạn trước hội đồng chấm thi.
