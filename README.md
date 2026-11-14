# UET.CS2046-7_Group-9
Hệ thống Lập lịch Thích ứng & Chống Trì hoãn Tích hợp AI.

## Cài đặt và chạy

Từ thư mục gốc, cài đặt các dependency dùng chung:

```bash
python -m pip install -r requirements.txt
```

Sao chép `.env.example` thành `.env` và điền API key. Model mặc định trong `ai/llm_client.py` là `gemini-3.1-flash-lite` và `gpt-4o-mini`; có thể ghi đè bằng `GEMINI_MODEL` hoặc `OPENAI_MODEL`. Không commit `.env`. Chạy ứng dụng học viên bằng:

```bash
streamlit run frontend/app.py
```

Frontend độc lập lưu tài khoản và tiến độ bằng SQLite. MongoDB chỉ cần khi gọi các route quiz/chat (`/quiz/*`, `/chat/*`); root, schedule, parse và assistant routes không kết nối MongoDB khi khởi động.

Backend API có thể chạy bằng `uvicorn backend.app.main:app`. Hợp đồng request/response được mô tả trong `docs/api_contract.md`; JSON State canonical được mô tả trong `docs/json_schema.json`.
