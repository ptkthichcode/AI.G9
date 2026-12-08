# UET.CS2046-7_Group-9
Hệ thống Lập lịch Thích ứng & Chống Trì hoãn Tích hợp AI.

## Video demo
https://github.com/ptkthichcode/AI.G9/issues/1#issue-6874732702

## Cài đặt và chạy

Từ thư mục gốc, cài đặt các dependency dùng chung:

```bash
python -m pip install -r requirements.txt
```

Sao chép `.env.example` thành `.env` và điền `GEMINI_API_KEY`. Ứng dụng mặc định dùng `gemini-3.8-flash`, model có free tier khi Google Cloud project đủ điều kiện. Sau khi đăng nhập, nút chọn AI trên thanh đầu trang cho phép đổi giữa **Gemini Free** và **ChatGPT**. ChatGPT dùng OpenAI API riêng: điền `OPENAI_API_KEY`; gói ChatGPT cá nhân không thay thế API key và OpenAI vẫn tính phí API. Model OpenAI mặc định là `gpt-6-luna` để giảm chi phí. Không commit `.env`. Chạy ứng dụng học viên bằng:

```bash
streamlit run frontend/app.py
```

Frontend độc lập lưu tài khoản và tiến độ bằng SQLite. MongoDB chỉ cần khi gọi các route quiz/chat (`/quiz/*`, `/chat/*`); root, schedule, parse và assistant routes không kết nối MongoDB khi khởi động.

Backend API có thể chạy bằng `uvicorn backend.app.main:app`. Hợp đồng request/response được mô tả trong `docs/api_contract.md`; JSON State canonical được mô tả trong `docs/json_schema.json`.
