# QUY TẮC PHÁT TRIỂN & CHUẨN MỰC THIẾT KẾ DỰ ÁN AI.G9 (PROJECT RULES)

> **LƯU Ý BẮT BUỘC:** File này là tài liệu chuẩn mực dự án. Bắt buộc phải đọc và tuân thủ tuyệt đối các nguyên tắc dưới đây trước mỗi lần chỉnh sửa, cập nhật hoặc phát triển tính năng mới.

---

## 1. NGUYÊN TẮC THIẾT KẾ GIAO DIỆN: CHUYÊN NGHIỆP, TỐI GIẢN (NO AI VIBE)
- **Không lạm dụng Icon/Emoji:** Tuyệt đối không chèn các biểu tượng cảm xúc (emoji) tràn lan vào tiêu đề, nút bấm, thẻ thông tin hay nhãn chức năng. Thiết kế phải mang phong cách SaaS thương mại hiện đại, chuẩn mực học thuật (phong cách Linear, Stripe, Vercel, Notion).
- **Bộ màu sắc chuẩn mực (Design Tokens):**
  - Màu nền chính: Trắng (#FFFFFF), Xám nhạt (#F8FAFC, #F1F5F9).
  - Màu chữ: Slate tối (#0F172A, #1E293B, #334155, #64748B).
  - Màu điểm nhấn (Accent): Deep Indigo / Navy (#1E1B4B, #4F46E5).
  - Trạng thái thành công: Emerald dịu (#059669, #ECFDF5).
  - Trạng thái cảnh báo / Trì hoãn: Rose / Muted Red (#DC2626, #FEE2E2).
- **Typography & Bố cục:**
  - Font chữ: Plus Jakarta Sans / Inter / System sans-serif.
  - Phân cấp thông tin rõ ràng, viền mỏng tinh tế (1px solid #E2E8F0), bo góc vừa phải (8px - 12px).

---

## 2. NGUYÊN TẮC BẢN SẢN PHẨM THỰC THỤ (PRODUCTION-READY)
- **Trải nghiệm người dùng chân thực:** 
  - Không hiển thị các nút "Giả lập", "Test nhanh", "Thử nghiệm" hay các thông báo kỹ thuật nội bộ trên giao diện của người dùng thông thường.
  - Người dùng sử dụng web như một sản phẩm hoàn thiện: Đăng ký -> Đăng nhập -> Tải tài liệu -> Chọn mục tiêu -> Làm việc với đồng hồ tập trung & tra cứu -> Nghiệm thu cuối ngày để thắp chuỗi.
- **Tính năng Quản trị (Admin Portal):**
  - Tách biệt hoàn toàn vào phân quyền Quản trị viên (`role = 'admin'`). Người dùng thường không thể nhìn thấy hoặc can thiệp vào các công cụ quản lý hệ thống.
  - Cho phép Admin xem danh sách học viên, xóa tài khoản rác và dọn dẹp dữ liệu khi cần.

---

## 3. NGUYÊN TẮC DỮ LIỆU & KIẾN TRÚC GHÉP NỐI
- **Lưu trữ vĩnh viễn (Persistence):** Mọi thay đổi về tiến độ học tập, trạng thái công việc và chuỗi ngày đều phải được ghi tự động vào cơ sở dữ liệu (SQLite / Database). Đăng xuất hay tắt máy không làm mất dữ liệu.
- **Cô lập dữ liệu người dùng (Data Isolation):** Mỗi tài khoản có ID riêng, tuyệt đối không để lẫn lộn dữ liệu giữa các người dùng trên cùng hệ thống.
- **Sẵn sàng tích hợp với nhóm (Integration Ready):**
  - Mã nguồn Frontend (`frontend/app.py`) được cấu trúc rõ ràng thành các tầng: Auth, State Management, UI Components.
  - Chuẩn bị sẵn cấu trúc dữ liệu JSON để khi ghép nối với Backend của TV3 (FastAPI) và các module AI của TV1, TV2 chỉ cần trỏ API endpoint là hoạt động trơn tru.

---

## 4. QUY TRÌNH KIỂM SOÁT MÃ NGUỒN (GIT WORKFLOW)
- Mọi thay đổi đều phải được kiểm tra cú pháp (`py_compile`) trước khi đóng gói.
- Luôn commit lên đúng nhánh được phân công: `Frontend-Developer`.
- Thông điệp commit ngắn gọn, rõ ràng theo chuẩn Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`).
