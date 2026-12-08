# NHẬT KÝ SỬ DỤNG AI
*(AI Usage Log)*  
**Adaptive Study Flow / PlanPulse AI – Thành viên 1 (TV1 – AI Engineer 1)**

---

## 1. Thông tin chung

| Trường thông tin | Nội dung |
|---|---|
| **Dự án** | Adaptive Study Flow / PlanPulse AI – Hệ thống Lập lịch Thích ứng & Chống Trì hoãn Tích hợp AI (Nhóm 9 – UET.CS2046-7). |
| **Người ghi nhật ký** | **25023537 – Hoàng Phương Trang** – **TV1 (AI Engineer 1)**: phụ trách kết nối LLM API (`ai/llm_client.py`), đọc & làm sạch tài liệu đa định dạng (`file_reader.py`), bóc tách Knowledge Map (`knowledge_map.py`), sinh Quiz chẩn đoán (`quiz_generator.py`), quét tiến độ bản nháp Draft Scanner (`draft_scanner.py`), điều phối roadmap (`roadmap.py`), dịch tài liệu (`section_translator.py`), sinh câu hỏi ôn tập (`review_quiz.py`), soạn phần việc TV1 trong Báo cáo 1 & Báo cáo 2 và tham gia kiểm thử chéo Tuần 4. |
| **Công cụ AI** | **Claude** (Anthropic) – chốt nội dung, thiết kế kiến trúc/schema, viết mã nguồn, tối ưu prompt, soạn thảo kỹ thuật và rà soát tích hợp; **GitHub Copilot** – sinh unit test (`monkeypatch`) và kiểm chứng các ca biên. |
| **Thời gian thực hiện** | 04/11/2026 – 07/12/2026 |
| **Số mục** | 70 mục tương tác (`AI-TV1-001` – `AI-TV1-070`); 37 test đơn vị liên quan AI1 đã chạy đạt (`pytest`), kiểm thử đọc PDF thực tế `C3_2.pdf` (`111 trang, 8955 từ`) và kiểm tra tích hợp offline (`scripts/check_integration.py`) đạt PASS. |

---

## 2. Yêu cầu và cách thể hiện trong nhật ký

Hồ sơ ghi nhận chi tiết quá trình sử dụng **Claude** và **GitHub Copilot** trong giai đoạn phát triển **04/11/2026 – 07/12/2026** của thành viên **TV1 – Hoàng Phương Trang (25023537)** cho phân hệ **AI1**. Cấu trúc bảng tuân thủ đầy đủ 11 trường thông tin chuẩn của nhóm:

| Nội dung ghi chép bắt buộc | Trường trong bảng nhật ký |
|---|---|
| Mã định danh tương tác | Mã tương tác (`AI-TV1-001` – `AI-TV1-070`) |
| Thời gian và công cụ | Thời gian; Công cụ AI |
| Mục đích tương tác | Mục đích |
| Prompt đầy đủ | Prompt đầy đủ |
| Phản hồi đầy đủ | Phản hồi đầy đủ |
| Đánh giá của nhóm | Nhận xét, đánh giá |
| Quyết định và lý do | Nội dung được sử dụng; Nội dung chỉnh sửa hoặc loại bỏ |
| Kiểm chứng và áp dụng | Cách kiểm chứng; Kết quả áp dụng |

---

## 3. Bảng tổng hợp theo nhóm công việc

| STT | Mã tương tác | Nhóm công việc | Mốc thời gian | Nội dung kiểm chứng |
|---|---|---|---|---|
| 1 | `AI-TV1-001 – 006` | Chốt nội dung, chia việc, schema & chuẩn bị dữ liệu | 04/11 – 07/11/2026 | Chốt 2 nhánh, phân công 4 thành viên, schema `sections`/`quiz`/`draft_analysis`, tiêu chí thu thập 5–8 tài liệu mẫu |
| 2 | `AI-TV1-007 – 011` | Lớp gọi LLM nền tảng (`ai/llm_client.py`) | 07/11 – 08/11/2026 | `ask_llm`, `ask_json`, `call_llm_json`, `_provider_chain`, retry backoff và `extract_json` |
| 3 | `AI-TV1-012 – 019` | Đọc, làm sạch tài liệu đa định dạng & Báo cáo 1 | 09/11 – 12/11/2026 | `.pdf`/`.docx`/`.txt`/`.md`, `clean_pdf_text` trên `C3_2.pdf`, `document_from_text` và Mục 3 Sản phẩm 1 |
| 4 | `AI-TV1-020 – 026` | Knowledge Map, Quiz chẩn đoán & Draft Scanner | 14/11 – 17/11/2026 | `generate_knowledge_map`, `generate_diagnostic_quiz`, `scan_draft_progress` và test `max_tokens=4000` |
| 5 | `AI-TV1-027 – 034` | Điều phối `roadmap.py`, fallback & sinh test | 18/11 – 21/11/2026 | `_page_bounds`, `_normalize_quiz`, `_fallback_sections`, `_fallback_diagnostic_quizzes`, `build_draft_plan` & 5 test |
| 6 | `AI-TV1-035 – 040` | Quy tắc tiếng Việt, chuẩn hóa tiêu đề & đồng bộ AI1–AI2 | 22/11 – 24/11/2026 | `VIETNAMESE_CASE_RULE`, `normalize_title_case` giữ viết tắt, test tiếng Việt và giữ `section["content"]` cho AI2 |
| 7 | `AI-TV1-041 – 045` | Dịch tài liệu theo đoạn (`section_translator.py`) | 25/11 – 26/11/2026 | `_split_paragraphs` `<= 3000` ký tự, thuật ngữ kèm gốc, chặn bản dịch dở dang và `test_reader_translation.py` |
| 8 | `AI-TV1-046 – 053` | Sinh câu hỏi ôn tập hỗn hợp (`review_quiz.py`) | 27/11 – 30/11/2026 | Tỷ lệ 60/40, lọc trùng NFC quiz đầu vào, `ThreadPoolExecutor`, fallback từ nội dung/`key_points` & 2 test |
| 9 | `AI-TV1-054 – 063` | Nâng cấp `llm_client`, bảo mật log, Báo cáo 2 & test SDK | 01/12 – 03/12/2026 | `ContextVar` runtime provider, Responses API/`ThinkingConfig`, ẩn secret, `check_llm.py`, Mục 3 Báo cáo 2 & 17 test |
| 10 | `AI-TV1-064 – 070` | Tích hợp liên tầng, kiểm thử chéo Tuần 4 & bàn giao | 04/12 – 07/12/2026 | `core/pipeline.py`, `core/adapters.py`, kiểm thử chéo Nhánh A/B, 37/37 `pytest` và `check_integration.py` |

---

## 4. Nhật ký chi tiết

### AI-TV1-001 – Chốt nội dung đề tài và ranh giới giữa AI1 với AI2

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-001` |
| **Thời gian** | 04/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chốt nội dung bài toán và ranh giới trách nhiệm của phân hệ AI1 trước khi lập trình, tránh chồng chéo với phần tra cứu RAG và nghiệm thu của TV2. |
| **Prompt đầy đủ** | "Nhóm mình làm hệ thống lập lịch học thích ứng và chống trì hoãn cho sinh viên (Adaptive Study Flow). Mình là TV1 phụ trách AI Engineer 1. Hãy giúp chốt rõ bài toán AI1 cần giải quyết ở đầu vào tài liệu lý thuyết (Nhánh A) và đề bài/bản nháp (Nhánh B), luồng 4 lớp đầu ra của hệ thống và ranh giới với AI2." |
| **Phản hồi đầy đủ** | Claude đề xuất tách 2 nhánh đầu vào: Nhánh A (Tài liệu lý thuyết) gồm đọc văn bản sạch, phân rã Bản đồ cấu trúc bài học (Knowledge Map) kèm độ khó/thời lượng và sinh 5–10 câu Quiz chẩn đoán để khấu trừ; Nhánh B (Đề bài & Bản nháp) gồm bóc tách yêu cầu và đánh giá mức hoàn thành (Draft Scanner). Phần trợ lý RAG tra cứu tại chỗ và chấm nghiệm thu cuối ngày giao cho AI2. |
| **Nhận xét, đánh giá** | Phân tách ranh giới AI1 (parsing, cấu trúc hóa, sinh câu hỏi) và AI2 (RAG, guardrail, check-out) rất rành mạch, giúp 2 thành viên AI làm việc song song không giẫm chân nhau. |
| **Nội dung được sử dụng** | Khung phạm vi 2 nhánh nghiệp vụ của AI1 và mô hình dữ liệu bàn giao cho cổng Feasibility Gate. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ gợi ý dùng AI1 để chat tự do hay chấm bài nộp cuối ngày; giữ đúng vai trò tiền xử lý, lập bản đồ kiến thức và sinh bộ câu hỏi. |
| **Cách kiểm chứng** | Thảo luận thống nhất với cả nhóm và đối chiếu tài liệu `PRODUCT.md`. |
| **Kết quả áp dụng** | Đã chốt phạm vi chính thức cho phân hệ AI1 của TV1 trong `ai/tv1_parsing_quiz/`. |

---

### AI-TV1-002 – Phân công công việc 4 thành viên, lộ trình 4 tuần và cây thư mục

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-002` |
| **Thời gian** | 04/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chia đầu việc chi tiết cho 4 thành viên (`TV1`–`TV4`) theo lộ trình 4 tuần (100% thành viên đều code và tự thu thập dữ liệu) và thiết kế cây thư mục mã nguồn. |
| **Prompt đầy đủ** | "Từ phạm vi đã chốt của Adaptive Study Flow, hãy lập bảng phân công chi tiết cho 4 thành viên (TV1: AI Engineer 1, TV2: AI Engineer 2, TV3: Backend & Algorithm Dev, TV4: Frontend Developer) qua 4 tuần: Tuần 1 chốt JSON Schema & thu thập dữ liệu, Tuần 2 code module độc lập, Tuần 3 ghép nối, Tuần 4 kiểm thử chéo. Đồng thời đề xuất cấu trúc thư mục Python dùng chung." |
| **Phản hồi đầy đủ** | Claude lập bảng phân công từng tuần cho 4 thành viên và đề xuất tách gói `ai/` (`ai/tv1_parsing_quiz/`, `ai/tv2_rag_checkout/`, `ai/llm_client.py`), `backend/`, `frontend/`, `core/` và `scripts/`. |
| **Nhận xét, đánh giá** | Tách package `ai/` và `core/` giúp cả Streamlit lẫn FastAPI gọi trực tiếp được các hàm AI mà không bị phụ thuộc vòng tròn. |
| **Nội dung được sử dụng** | Cấu trúc cây thư mục dự án và bảng nhiệm vụ 4 tuần của TV1 (Hoàng Phương Trang). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bỏ đề xuất đặt code gọi API mô hình riêng lẻ trong từng module của TV1 và TV2; gom về `ai/llm_client.py` do TV1 khởi tạo dùng chung. |
| **Cách kiểm chứng** | Thống nhất bảng phân công với các thành viên và khởi tạo thư mục trên Git. |
| **Kết quả áp dụng** | Hoàn tất khung thư mục dự án (commit `02dc104`). |

---

### AI-TV1-003 – Chốt JSON Schema cho `sections` giữa AI1, AI2, Backend và Frontend

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-003` |
| **Thời gian** | 05/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thống nhất cấu trúc JSON của từng chặng học (`sections`) để TV2, TV3 và TV4 dùng ngay được dữ liệu từ AI1 trong Tuần 1–2. |
| **Prompt đầy đủ** | "Thiết kế schema JSON cho mảng `sections` mà AI1 trả về sau khi phân tích tài liệu sao cho: TV2 lấy được text gốc và số trang để trích nguồn RAG, TV3/TV4 tính được tổng thời gian Tmin, trừ các chặng đã vượt qua (`passed`), và hiển thị ý chính tóm tắt." |
| **Phản hồi đầy đủ** | Claude đề xuất mỗi object trong `sections` gồm `id` (`SEC_01`), `title`, `pages` (`"1-15"`), `difficulty` (`EASY`/`MEDIUM`/`HARD`), `minutes` (số nguyên), `passed` (boolean), `key_points` (danh sách chuỗi), `content` (text của chặng) và `quiz` (danh sách câu hỏi gắn với chặng). |
| **Nhận xét, đánh giá** | Bộ trường đầy đủ cho cả 3 bên tiêu thụ dữ liệu (AI2, Backend, Frontend) mà không dư thừa. |
| **Nội dung được sử dụng** | Toàn bộ 8 khóa chuẩn của một phần tử `section` trong `ai/tv1_parsing_quiz/`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Giữ khóa độ khó chuẩn tiếng Anh (`EASY`/`MEDIUM`/`HARD`) ở AI1 thay vì `Dễ`/`Trung bình`/`Khó` để đồng nhất prompt; lớp `core/adapters.py` sẽ dịch sang nhãn cũ khi Backend cần. |
| **Cách kiểm chứng** | Đối chiếu bộ trường với TV2, TV3, TV4 và ghi nhận vào hợp đồng dữ liệu. |
| **Kết quả áp dụng** | Là chuẩn JSON thống nhất cho `knowledge_map.py`, `roadmap.py` và `docs/api_contract.md`. |

---

### AI-TV1-004 – Chốt JSON Schema cho Quiz chẩn đoán và Draft Analysis

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-004` |
| **Thời gian** | 05/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chuẩn hóa cấu trúc JSON đầu ra cho bộ câu hỏi chẩn đoán (`quiz_generator.py`) và bộ phân tích bản nháp (`draft_scanner.py`). |
| **Prompt đầy đủ** | "Tiếp nối schema `sections`, hãy chốt schema JSON cho `quiz` (Nhánh A) và `draft_analysis` (Nhánh B) của TV1: mỗi câu quiz gắn được `section_id`, có 4 lựa chọn A–D và giải thích; mỗi yêu cầu bản nháp đánh giá được độ khó, số phút ước tính, trạng thái hoàn thành và phản hồi ngắn." |
| **Phản hồi đầy đủ** | Claude đề xuất `quiz` gồm `question`, `options` (`{"A":..., "B":..., "C":..., "D":...}`), `correct_answer` (`"A"`–`"D"`), `section_id`, `explanation`; `draft_analysis` gồm `id` (`REQ_01`), `title`, `difficulty`, `minutes`, `is_completed`, `feedback`. |
| **Nhận xét, đánh giá** | Khóa `options` dạng dict A–D và `correct_answer` dạng ký tự giúp chấm điểm đầu vào nhanh, chỉ cần chuẩn hóa thêm ở lớp adapter nếu Backend cũ dùng mảng text. |
| **Nội dung được sử dụng** | Schema `quiz` và `draft_analysis` cho `quiz_generator.py` và `draft_scanner.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung bước chuẩn hóa ở `roadmap.py` để ánh xạ `is_completed` của `draft_analysis` thành `passed` trên `section` dùng chung cho bộ lập lịch. |
| **Cách kiểm chứng** | Kiểm tra khả năng ghép nối từ `draft_analysis` sang `calculate_feasibility`. |
| **Kết quả áp dụng** | Hoàn tất bộ schema giao tiếp của TV1 trong Tuần 1. |

---

### AI-TV1-005 – Nghiên cứu LLM Document Parsing và tiêu chí thu thập 5–8 tài liệu mẫu

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-005` |
| **Thời gian** | 06/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thực hiện phần tự thu thập dữ liệu độc lập của TV1: chọn lọc 5–8 tài liệu lý thuyết mẫu (`.pdf`, `.docx`, `.txt`, `.md`) nhiều mức độ khó cho Nhánh A và tìm hiểu kỹ thuật LLM Document Parsing. |
| **Prompt đầy đủ** | "Tôi cần thu thập 5–8 tài liệu lý thuyết mẫu (`.pdf`, `.docx`, `.txt`, `.md`) nhiều mức độ khó cho Nhánh A và tìm hiểu kỹ thuật LLM Document Parsing để trích JSON chuẩn. Hãy gợi ý tiêu chí phân loại tài liệu mẫu và chiến lược tách khâu trích xuất văn bản với khâu phân tích LLM." |
| **Phản hồi đầy đủ** | Claude đề xuất thu thập tài liệu phủ 3 mức độ: dễ (ghi chú `.md`/`.txt` khái niệm mở đầu), trung bình (tài liệu `.docx` có Heading và bảng), khó (slide PDF chuyên ngành dày đặc công thức/CSDL như `C3_2.pdf`). Khuyến nghị đọc và làm sạch văn bản bằng thư viện Python cục bộ trước, chỉ gửi text sạch vào LLM để trích JSON. |
| **Nhận xét, đánh giá** | Tiền xử lý cục bộ giúp kiểm soát chính xác số trang, tránh gửi file nhị phân tốn token và tách biệt lỗi đọc file với lỗi gọi API. |
| **Nội dung được sử dụng** | Tiêu chí bộ dữ liệu mẫu tại `data/theory_docs/` (gồm `C3_2.pdf`) và kiến trúc 2 tầng `file_reader` -> `knowledge_map`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không phụ thuộc vào API upload file riêng của từng hãng (Gemini Files API / OpenAI Files) để giữ một pipeline thuần văn bản dùng chung được cho mọi provider. |
| **Cách kiểm chứng** | Kiểm tra thực tế các định dạng tài liệu thu thập được trong `data/theory_docs/` và mẫu test thử. |
| **Kết quả áp dụng** | Hoàn thành bước thu thập dữ liệu mẫu và định hướng kỹ thuật Document Parsing cho TV1. |

---

### AI-TV1-006 – Xác định các ca biên định dạng tài liệu đầu vào

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-006` |
| **Thời gian** | 07/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Liệt kê trước các lỗi trích xuất thực tế từ tài liệu của sinh viên để thiết kế xử lý phòng ngừa ngay trong `file_reader.py`. |
| **Prompt đầy đủ** | "Khi sinh viên tải lên các file `.pdf`, `.docx`, `.txt`, `.md`, những lỗi định dạng và encoding nào hay làm hỏng văn bản đầu vào nhất? Hãy liệt kê danh sách ca biên cần xử lý trước khi đưa vào `knowledge_map.py`." |
| **Phản hồi đầy đủ** | Claude tổng hợp 6 ca biên: (1) file không tồn tại hoặc sai đuôi mở rộng; (2) PDF bị đặt mật khẩu hoặc bị hỏng cấu trúc; (3) PDF dạng ảnh scan không có text layer; (4) slide PowerPoint xuất PDF bị vỡ dòng tiêu đề, ký tự bullet Wingdings `\uf0xx` và chân trang giờ:phút; (5) file `.docx` có bảng biểu bị bỏ qua nếu chỉ đọc `paragraphs`; (6) file `.txt` tiếng Việt lưu bằng UTF-16 hoặc Windows `cp1258`. |
| **Nhận xét, đánh giá** | Danh sách ca biên rất sát thực tế sử dụng ở trường đại học Việt Nam, giúp `file_reader.py` xử lý gọn ngay từ đầu thay vì đợi lỗi khi ghép frontend. |
| **Nội dung được sử dụng** | Checklist 6 ca biên đầu vào cho thiết kế hàm `read_document`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ ý định tự động chạy OCR cho PDF scan trong MVP vì tăng nặng thư viện cài đặt; thay bằng thông báo `DocumentReadError` hướng dẫn rõ ràng. |
| **Cách kiểm chứng** | Đối chiếu từng ca biên với file slide `C3_2.pdf` và các mẫu `.docx`/`.txt`. |
| **Kết quả áp dụng** | Làm đầu vào thiết kế trực tiếp cho `ai/tv1_parsing_quiz/file_reader.py`. |

---

### AI-TV1-007 – Thiết kế khung `ai/llm_client.py` dùng chung và nạp biến môi trường

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-007` |
| **Thời gian** | 07/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khởi tạo lớp kết nối LLM API (`ai/llm_client.py`) dùng chung cho TV1 và TV2, định nghĩa 2 hàm công khai `ask_llm` và `ask_json` cùng cơ chế nạp `.env`. |
| **Prompt đầy đủ** | "Thiết kế khung module `ai/llm_client.py` dùng chung cho cả TV1 và TV2. Cần nạp file `.env` từ thư mục gốc dự án bằng `python-dotenv`, khai báo logger riêng `llm_client`, hằng số `MAX_RETRIES = 1`, `RETRY_DELAY = 1.0`, `GEMINI_TIMEOUT_SECONDS = 30_000`, và hai hàm công khai `ask_llm(...) -> str`, `ask_json(...) -> dict | list | None`." |
| **Phản hồi đầy đủ** | Claude tạo khung `ai/llm_client.py` tính `PROJECT_ROOT = Path(__file__).resolve().parent.parent`, gọi `load_dotenv(dotenv_path=PROJECT_ROOT / ".env")`, thiết lập `_PROVIDERS` cho `"gemini"`, `"openai"`, `"mock"` và định nghĩa chữ ký hàm `ask_llm`, `ask_json`. |
| **Nhận xét, đánh giá** | Tính `PROJECT_ROOT` tuyệt đối từ `__file__` tránh lỗi không tìm thấy `.env` khi chạy lệnh từ thư mục con (`frontend/` hoặc `backend/`). |
| **Nội dung được sử dụng** | Phần khởi tạo cấu hình, logger và giao diện hàm công khai của `ai/llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung hàm `_call_mock` đọc `MOCK_RESPONSE` từ biến môi trường để cả TV1 và TV2 chạy test offline thuận tiện. |
| **Cách kiểm chứng** | Kiểm tra `py_compile` và thử import `ai.llm_client` từ các thư mục khác nhau. |
| **Kết quả áp dụng** | Tạo thành công nền tảng `ai/llm_client.py`. |

---

### AI-TV1-008 – Cài đặt chuỗi fallback provider `_provider_chain` trong `llm_client.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-008` |
| **Thời gian** | 08/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Cho phép `ask_llm` tự chuyển sang provider dự phòng khi nhà cung cấp chính gặp sự cố, đồng thời có thể tắt fallback bằng biến `LLM_AUTO_FALLBACK` để chẩn đoán lỗi. |
| **Prompt đầy đủ** | "Trong `ai/llm_client.py`, viết `_fallback_enabled()` đọc `LLM_AUTO_FALLBACK` và `_provider_chain(primary=None)` trả về danh sách thứ tự thử các provider: nếu `primary` là `mock` hoặc tắt fallback thì chỉ thử `[primary]`, nếu bật fallback thì thử `[primary, nhà cung cấp còn lại, 'mock']`." |
| **Phản hồi đầy đủ** | Claude cài đặt `_fallback_enabled` nhận các giá trị `"true"`, `"1"`, `"yes"`, `"on"`, và `_provider_chain` kiểm tra `primary in _PROVIDERS`, tách nhánh `"mock"` / tắt fallback, hoặc xếp `alternatives = ["openai", "gemini"]` loại `primary` rồi nối `"mock"` ở cuối. |
| **Nhận xét, đánh giá** | Thiết kế sạch sẽ; việc có công tắc `LLM_AUTO_FALLBACK=false` đặc biệt quan trọng khi tích hợp thực tế để lỗi sai API key hiển thị rõ thay vì bị che lấp. |
| **Nội dung được sử dụng** | Hai hàm `_fallback_enabled` và `_provider_chain` trong `ai/llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Ghi log lỗi rõ ràng khi `LLM_PROVIDER` không hợp lệ và trả `[]` để `ask_llm` trả chuỗi rỗng `""` an toàn thay vì crash. |
| **Cách kiểm chứng** | Chạy kiểm tra chuỗi trả về của `_provider_chain` với `gemini`, `openai`, `mock` và `LLM_AUTO_FALLBACK=false`. |
| **Kết quả áp dụng** | Tích hợp vào `ai/llm_client.py` (dòng 60–75). |

---

### AI-TV1-009 – Cài đặt cơ chế retry lỗi tạm thời `_is_retryable` với exponential backoff

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-009` |
| **Thời gian** | 08/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Tự động thử lại khi gọi Gemini/OpenAI gặp lỗi mạng thoáng qua hoặc rate limit (`429`, `503`, timeout) trước khi chuyển provider dự phòng. |
| **Prompt đầy đủ** | "Viết hàm `_is_retryable(error)` trong `ai/llm_client.py` nhận biết các mã lỗi HTTP tạm thời (`408, 429, 500, 502, 503, 504`) qua `error.code` hoặc `error.status_code`, và các lỗi mạng/timeout (`TimeoutError`, `ConnectionError`, `APIConnectionError`, `APITimeoutError`, `ConnectError`, `ConnectTimeout`, `ReadTimeout`, `WriteTimeout`). Tích hợp vào vòng lặp retry của `ask_llm` với `RETRY_DELAY * (2 ** attempt)`." |
| **Phản hồi đầy đủ** | Claude viết `_is_retryable` kiểm tra lần lượt `code`, `status_code`, `isinstance(..., (TimeoutError, ConnectionError))` và tên lớp ngoại lệ, sau đó cài vòng lặp `for attempt in range(MAX_RETRIES + 1)` trong `ask_llm`. |
| **Nhận xét, đánh giá** | Kiểm tra tên lớp ngoại lệ bằng chuỗi giúp không cần import trực tiếp các lớp nội bộ của `httpx`, `openai` hay `google-genai` ở đầu module. |
| **Nội dung được sử dụng** | `_is_retryable` và vòng lặp backoff trong `ask_llm` (`ai/llm_client.py`). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không retry với các lỗi `400`, `401`, `403`, `404` vì thử lại sẽ chỉ làm chậm phản hồi mà không khắc phục được lỗi cấu hình/key. |
| **Cách kiểm chứng** | Kiểm tra nhánh retry/non-retry bằng hàm giả lập ném lỗi `TimeoutError` và `401` trong `ask_llm`. |
| **Kết quả áp dụng** | Hoàn thiện cơ chế retry trong `ai/llm_client.py` (dòng 78–92, 297–322). |

---

### AI-TV1-010 – Xây dựng `extract_json` bóc tách JSON từ markdown fence và lời dẫn thừa

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-010` |
| **Thời gian** | 08/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khắc phục tình trạng mô hình LLM hay bọc JSON trong ```` ```json ... ``` ```` hoặc kèm câu mở đầu/kết thúc khiến `json.loads` bị lỗi. |
| **Prompt đầy đủ** | "Viết hàm `extract_json(text)` trong `ai/llm_client.py`: bỏ thẻ markdown ```` ```json ```` và ```` ``` ````, thử `json.loads` trực tiếp; nếu vẫn lỗi thì tìm cặp dấu ngoặc bao ngoài `{...}` hoặc `[...]` đầu tiên–cuối cùng để parse, thất bại hoàn toàn thì trả `None`." |
| **Phản hồi đầy đủ** | Claude cài đặt `extract_json` dùng `re.sub(r"```(?:json)?", "", text).strip()`, gọi `json.loads(text)`, rồi duyệt tuple `(("{", "}"), ("[", "]"))` cắt `text[i:j + 1]` thử parse lại. |
| **Nhận xét, đánh giá** | Nhẹ, nhanh, xử lý được 95% trường hợp LLM trả kèm lời giải thích bên ngoài khối JSON. |
| **Nội dung được sử dụng** | Hàm `extract_json` trong `ai/llm_client.py` (dòng 325–342). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Trả `None` rõ ràng khi `text` rỗng hoặc không parse được, không nuốt lỗi bằng dict rỗng để caller tự quyết định chiến lược fallback. |
| **Cách kiểm chứng** | Thử `extract_json` với chuỗi có fence, chuỗi có lời dẫn trước/sau và chuỗi văn bản thuần không phải JSON. |
| **Kết quả áp dụng** | Tích hợp vào `ai/llm_client.py`. |

---

### AI-TV1-011 – Cài đặt `ask_json` tự nhắc lại khi parse lỗi và `call_llm_json`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-011` |
| **Thời gian** | 08/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm tỷ lệ nhận được JSON hợp lệ cao nhất khi gọi từ các module AI1 (`knowledge_map`, `quiz_generator`, `draft_scanner`, `section_translator`, `review_quiz`). |
| **Prompt đầy đủ** | "Viết hàm `ask_json(prompt, system, temperature, max_tokens, provider)` nối chỉ dẫn ép trả JSON vào `system`, thử tối đa 2 lần: nếu `extract_json` trả `None`, nối câu nhắc vào `prompt` và gọi lại; nếu vẫn `None` thì trả `None`. Ngoài ra viết wrapper `call_llm_json(prompt, system_prompt, provider, max_tokens, temperature)` trả về chuỗi JSON chuẩn cho các module AI1 đang dùng `json.loads`." |
| **Phản hồi đầy đủ** | Claude viết `ask_json` với vòng `for _ in range(2)` và wrapper `call_llm_json` chuyển `dict`/`list` ngược lại thành chuỗi JSON bằng `json.dumps(result, ensure_ascii=False)`. |
| **Nhận xét, đánh giá** | Giữ lại wrapper `call_llm_json` giúp giữ nguyên tương thích chữ ký cho toàn bộ các module AI1 đã viết trước hoặc gọi từ bên ngoài. |
| **Nội dung được sử dụng** | `ask_json` và `call_llm_json` trong `ai/llm_client.py` (dòng 345–386). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Trong `call_llm_json`, nếu `ask_json` trả `None` thì raise `RuntimeError("LLM không trả về JSON hợp lệ.")` thay vì dump `"null"` gây hiểu nhầm thành kết quả hợp lệ. |
| **Cách kiểm chứng** | Kiểm tra truyền tham số tùy chọn (`max_tokens`, `temperature`) qua `call_llm_json`. |
| **Kết quả áp dụng** | Hoàn chỉnh toàn bộ giao diện công khai của `ai/llm_client.py`. |

---

### AI-TV1-012 – Thiết kế `file_reader.py`, `SUPPORTED_EXTS` và ngoại lệ `DocumentReadError`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-012` |
| **Thời gian** | 09/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khởi tạo `ai/tv1_parsing_quiz/file_reader.py` với cấu trúc đầu ra chuẩn hóa và thông báo lỗi tiếng Việt thân thiện để hiển thị trực tiếp lên giao diện. |
| **Prompt đầy đủ** | "Thiết kế khung module `ai/tv1_parsing_quiz/file_reader.py` hỗ trợ `SUPPORTED_EXTS = {'.pdf', '.docx', '.txt', '.md'}`, ngoại lệ `DocumentReadError`, và hàm `read_document(path)` trả về dict chứa `filename`, `ext`, `text`, `pages`, `page_count`, `pages_estimated`, `word_count`. Kiểm tra file tồn tại và đuôi mở rộng trước khi đọc." |
| **Phản hồi đầy đủ** | Claude tạo lớp `DocumentReadError(Exception)` và phần đầu kiểm tra `path.is_file()` và `ext in SUPPORTED_EXTS` trong `read_document`, ném thông báo tiếng Việt rõ ràng liệt kê các định dạng được hỗ trợ. |
| **Nhận xét, đánh giá** | Tách ngoại lệ nghiệp vụ `DocumentReadError` giúp tầng UI/API phân biệt được lỗi do file người dùng tải lên với lỗi hệ thống ngoài ý muốn. |
| **Nội dung được sử dụng** | `SUPPORTED_EXTS`, `DocumentReadError` và khung kiểm tra hợp lệ đầu vào của `read_document`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Chuẩn hóa `ext = path.suffix.lower()` để hỗ trợ cả file viết hoa phần mở rộng như `.PDF`, `.DOCX`. |
| **Cách kiểm chứng** | Thử gọi `read_document` với đường dẫn không tồn tại và file `.exe`/`.png` để kiểm tra thông báo lỗi. |
| **Kết quả áp dụng** | Hình thành khung `ai/tv1_parsing_quiz/file_reader.py`. |

---

### AI-TV1-013 – Cài đặt `_read_pdf` bằng `pypdf` và xử lý PDF khóa mật khẩu

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-013` |
| **Thời gian** | 09/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Đọc nội dung từng trang PDF thật (`pages_estimated=False`) bằng `pypdf`, xử lý PDF đặt khóa bảo vệ quyền in nhưng không mật khẩu mở và báo lỗi rõ nếu PDF khóa mật khẩu hoặc hỏng. |
| **Prompt đầy đủ** | "Viết hàm `_read_pdf(path)` trong `file_reader.py` dùng `pypdf.PdfReader`. Nếu `reader.is_encrypted`, thử `reader.decrypt('')`; nếu giải mã thất bại thì raise `DocumentReadError('PDF bị khoá mật khẩu, vui lòng gỡ khoá rồi tải lại.')`. Bắt `PdfReadError` để báo lỗi file PDF không hợp lệ. Trả về list `[{'page': i, 'text': ...}]` đánh số trang từ 1." |
| **Phản hồi đầy đủ** | Claude viết `_read_pdf` lặp qua `enumerate(reader.pages, 1)`, giải mã rỗng nếu bị khóa, và trích `p.extract_text() or ""` cho từng trang. |
| **Nhận xét, đánh giá** | Nhiều slide bài giảng được giảng viên xuất có cờ hạn chế chỉnh sửa (empty user password); gọi `reader.decrypt("")` giúp đọc được bình thường mà không báo lỗi giả. |
| **Nội dung được sử dụng** | Hàm `_read_pdf` trong `ai/tv1_parsing_quiz/file_reader.py` (dòng 71–84). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đưa `from pypdf import PdfReader` vào bên trong `_read_pdf` để việc import module không bị chậm nếu chỉ dùng `.txt`/`.md`. |
| **Cách kiểm chứng** | Kiểm tra đọc file PDF thật `data/theory_docs/C3_2.pdf` lấy đủ 111 trang. |
| **Kết quả áp dụng** | Hoàn thiện nhánh đọc PDF trong `file_reader.py`. |

---

### AI-TV1-014 – Cài đặt `_read_docx` giữ heading `# ` và trích xuất bảng biểu

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-014` |
| **Thời gian** | 09/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Đọc đầy đủ nội dung file Word `.docx` gồm cả đoạn văn, tiêu đề chương/mục và nội dung trong bảng để bước Knowledge Map nhận diện đúng cấu trúc bài học. |
| **Prompt đầy đủ** | "Viết hàm `_read_docx(path)` trong `file_reader.py` dùng `python-docx`. Nếu `PackageNotFoundError` thì raise `DocumentReadError`. Với các đoạn văn bản có style bắt đầu bằng `heading` hoặc `title`, thêm tiền tố `# ` để giữ dấu hiệu cấu trúc chương/mục; với bảng (`d.tables`), nối các ô không rỗng trên từng hàng bằng `' | '`." |
| **Phản hồi đầy đủ** | Claude cài đặt `_read_docx` duyệt `d.paragraphs` kiểm tra `p.style.name`, thêm `# ` cho heading/title, rồi duyệt `d.tables` -> `table.rows` -> `row.cells` ghép các ô bằng `" | "`. |
| **Nhận xét, đánh giá** | Giữ tiền tố `# ` và trích bảng biểu giúp Knowledge Map không bỏ sót các bảng tổng hợp kiến thức hoặc đề cương môn học dạng `.docx`. |
| **Nội dung được sử dụng** | Hàm `_read_docx` trong `ai/tv1_parsing_quiz/file_reader.py` (dòng 87–107). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Kiểm tra `if p.style is not None` trước khi đọc `p.style.name` để tránh `AttributeError` trên các file `.docx` tạo từ công cụ bên thứ ba thiếu style mặc định. |
| **Cách kiểm chứng** | Kiểm tra đọc file `.docx` mẫu có Heading 1, Heading 2 và bảng 2 cột. |
| **Kết quả áp dụng** | Hoàn thiện nhánh đọc `.docx` trong `file_reader.py`. |

---

### AI-TV1-015 – Cài đặt `_read_plain` đa encoding và `_split_into_pages` ước lượng trang

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-015` |
| **Thời gian** | 10/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Đọc file `.txt`/`.md` tiếng Việt không lỗi font (`utf-8-sig`, `utf-16`, `cp1258`, `latin-1`) và chia các tài liệu không có phân trang vật lý thành các trang ước lượng ~400 từ/trang. |
| **Prompt đầy đủ** | "Viết hàm `_read_plain(path)` thử tuần tự encoding `('utf-8-sig', 'utf-16', 'cp1258', 'latin-1')`, nếu đều lỗi thì raise `DocumentReadError`. Đồng thời viết `_split_into_pages(text, words_per_page=WORDS_PER_PAGE)` với `WORDS_PER_PAGE = 400`, cắt trang tại ranh giới dòng thay vì cắt ngang giữa câu/từ." |
| **Phản hồi đầy đủ** | Claude viết `_read_plain` đọc `path.read_bytes()` và decode lần lượt qua 4 bảng mã, cùng `_split_into_pages` cộng dồn `len(line.split())` theo từng dòng và đóng gói trang mới khi `count >= words_per_page`. |
| **Nhận xét, đánh giá** | Cắt tại ranh giới dòng giúp nội dung mỗi trang ước lượng giữ trọn vẹn câu và ý khi hiển thị hoặc đưa vào `_page_text` ở `roadmap.py`. |
| **Nội dung được sử dụng** | `WORDS_PER_PAGE = 400`, `_split_into_pages` và `_read_plain` trong `file_reader.py` (dòng 57–68, 110–117). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Nếu danh sách trang rỗng, trả fallback `[{"page": 1, "text": ""}]` để không gây lỗi chia cho 0 ở bước sau. |
| **Cách kiểm chứng** | Kiểm tra chia trang trên chuỗi > 400 từ và kiểm tra các hàm gọi `_split_into_pages` từ `roadmap.py`. |
| **Kết quả áp dụng** | Tích hợp vào `file_reader.py` và tái sử dụng trực tiếp trong `roadmap.document_from_text`. |

---

### AI-TV1-016 – Soạn thảo Mục 3 Sản phẩm 1 (Báo cáo 1): Lý do xây dựng & 3 lõi nghiệp vụ AI

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-016` |
| **Thời gian** | 10/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Hoàn thành đầu mục báo cáo được giao cho TV1 trong Sản phẩm 1 (Báo cáo phân tích sự cần thiết của hệ thống): trình bày lý do xây dựng hệ thống và vai trò/lợi ích cốt lõi của việc tích hợp AI theo 3 lõi nghiệp vụ. |
| **Prompt đầy đủ** | "Với vai trò TV1 viết Mục 3 cho Báo cáo 1 (Sản phẩm 1): hãy giúp lập dàn ý và diễn đạt học thuật phần 'Lý do cần xây dựng hệ thống & Vai trò/Lợi ích cốt lõi của việc tích hợp AI' xoay quanh 3 lõi nghiệp vụ: (1) Hiểu nội dung tài liệu & cấu trúc hóa thời lượng học (AI1), (2) Lập lịch thích ứng dựa trên tải nhận thức (Backend), (3) Tra cứu tại chỗ chống xao nhãng & nghiệm thu thực chất (AI2). Nêu rõ vì sao không thể thay thế hoàn toàn bằng To-do list thường hoặc gọi chatbot rời rạc." |
| **Phản hồi đầy đủ** | Claude trình bày cấu trúc đối chiếu 3 hạn chế của công cụ truyền thống ("mù nội dung", "cộng dồn mù quáng", "mở tab tra cứu gây xao nhãng") với 3 lõi nghiệp vụ AI tích hợp khép kín trong một luồng làm việc thống nhất. |
| **Nhận xét, đánh giá** | Lập luận mạch lạc, kết nối trực tiếp được phần bối cảnh của TV4 (Mục 1) và khảo sát giải pháp của TV2 (Mục 2) sang phạm vi MVP của TV3 (Mục 4). |
| **Nội dung được sử dụng** | Cấu trúc 3 lõi nghiệp vụ và bảng phân tích giá trị gia tăng của AI so với quản lý công việc thủ công. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ các nhận định phóng đại về hiệu quả định lượng khi chưa có khảo sát thực tế; viết bám đúng kiến trúc 4 lớp và khả năng thực tế của mô hình nhóm đang triển khai. |
| **Cách kiểm chứng** | Ghép cùng phần viết của TV2, TV3, TV4 và rà soát tính nhất quán thuật ngữ trong toàn bộ Báo cáo 1. |
| **Kết quả áp dụng** | Hoàn thành phần đóng góp của TV1 trong Sản phẩm 1 – Báo cáo phân tích sự cần thiết của hệ thống. |

---

### AI-TV1-017 – Làm sạch văn bản slide PowerPoint xuất PDF (`clean_pdf_text`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-017` |
| **Thời gian** | 11/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khắc phục hiện tượng vỡ dòng tiêu đề, ký tự bullet Wingdings/Symbol lỗi (`\uf0xx`) và nhiễu chân trang giờ:phút khi trích xuất text từ slide bài giảng PDF. |
| **Prompt đầy đủ** | "Khi dùng `pypdf` đọc slide bài giảng như `C3_2.pdf`, text bị dính ký tự lạ kiểu `\uf0b7` ở đầu dòng bullet, lẫn chân trang dạng `21:27 2`, và các tiêu đề ngắn bị ngắt thành nhiều dòng cách bởi 1 dòng trống. Hãy viết hàm `clean_text` và `clean_pdf_text(text)` xử lý sạch các lỗi này nhưng không xóa mất số trang hay nội dung chính." |
| **Phản hồi đầy đủ** | Claude đề xuất `clean_text` xóa `\x00`, đổi `\u00a0` thành khoảng trắng, gộp khoảng trắng thừa và thu gọn `>= 3` dòng trống thành 2; `clean_pdf_text` dùng `_BAD_BULLET_RE` (`[\uf000-\uf0ff\ufffd]+\s*`) thay bằng `"- "`, `_FOOTER_RE` (`^\s*\d{1,2}:\d{2}(\s+\d{1,3})?\s*$`) lọc chân trang giờ:phút, và vòng lặp nối dòng khi dòng hiện tại `<= 8` từ, cách đúng 1 dòng trống và dòng sau `<= 3` từ. |
| **Nhận xét, đánh giá** | Rất đúng bệnh của slide PowerPoint xuất PDF tại trường; điều kiện độ dài `<= 8` từ và `<= 3` từ giúp nối các tiêu đề bị tách từ mà không gộp nhầm hai đoạn văn bản dài. |
| **Nội dung được sử dụng** | `clean_text`, `clean_pdf_text`, `_BAD_BULLET_RE` và `_FOOTER_RE` trong `ai/tv1_parsing_quiz/file_reader.py` (dòng 28–54). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không lọc các dòng chỉ có số ngắn đứng độc lập nếu không khớp mẫu giờ:phút để tránh xóa nhầm số liệu trong bảng/ví dụ slide. |
| **Cách kiểm chứng** | Kiểm tra text đầu ra thực tế từ slide `C3_2.pdf`. |
| **Kết quả áp dụng** | Văn bản trích xuất từ slide PDF sạch sẽ, đọc liền mạch trước khi gửi cho LLM. |

---

### AI-TV1-018 – Chặn PDF scan / file rỗng và kiểm thử thực tế `C3_2.pdf` qua `try_file_reader.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-018` |
| **Thời gian** | 11/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Ngăn người dùng tải lên PDF dạng ảnh scan hoặc file quá ít chữ lọt xuống bước gọi LLM, và tạo script CLI kiểm chứng nhanh trên tập tài liệu mẫu của TV1. |
| **Prompt đầy đủ** | "Trong `read_document`, thêm bước kiểm tra sau khi làm sạch toàn văn: nếu tổng số từ `< 20` thì raise `DocumentReadError` giải thích rõ file quá ngắn hoặc là PDF dạng ảnh scan. Đồng thời viết script `scripts/try_file_reader.py` nhận đường dẫn file từ dòng lệnh, in tên file, số trang, số từ và 300 ký tự đầu để kiểm thử thực tế trên `data/theory_docs/C3_2.pdf`." |
| **Phản hồi đầy đủ** | Claude bổ sung kiểm tra `if len(text.split()) < 20` vào `read_document` và tạo `scripts/try_file_reader.py` gọi `read_document(sys.argv[1])`, bắt `DocumentReadError` in `LỖI: ...`. |
| **Nhận xét, đánh giá** | Script nhỏ gọn giúp test nhanh mọi tài liệu mẫu TV1 thu thập mà không cần khởi động toàn bộ Streamlit hay backend. |
| **Nội dung được sử dụng** | Kiểm tra ngưỡng 20 từ trong `file_reader.py` và script `scripts/try_file_reader.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Thêm `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` vào `scripts/try_file_reader.py` để chạy được trực tiếp bằng Python từ thư mục gốc. |
| **Cách kiểm chứng** | Chạy lệnh `.venv/bin/python scripts/try_file_reader.py data/theory_docs/C3_2.pdf`. |
| **Kết quả áp dụng** | Đọc thành công `C3_2.pdf`: `111 trang, 8955 từ`; 300 ký tự đầu hiển thị sạch (`3.2. Đại số quan hệ...`). |

---

### AI-TV1-019 – Chuẩn hóa đầu vào văn bản dán trực tiếp (`document_from_text`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-019` |
| **Thời gian** | 12/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Hỗ trợ người dùng dán trực tiếp văn bản bài học/ghi chú trên giao diện hoặc qua API `/api/v1/parse/text` mà vẫn dùng chung được pipeline với file tải lên. |
| **Prompt đầy đủ** | "Người dùng có thể nhập tiêu đề và nội dung văn bản trực tiếp thay vì upload file. Viết hàm `document_from_text(title, text)` tái sử dụng `clean_text` và `_split_into_pages` của `file_reader.py` để trả về dict có cấu trúc y hệt `read_document`." |
| **Phản hồi đầy đủ** | Claude đề xuất gọi `clean_text(text)` và `_split_into_pages(cleaned)`, lấy `Path(str(title or "Tài liệu nhập trực tiếp")).name`, suy ra `ext` từ hậu tố hoặc mặc định `".txt"`, đặt `pages_estimated = True` và tính `word_count = len(cleaned.split())`. |
| **Nhận xét, đánh giá** | Tái sử dụng trực tiếp `_split_into_pages` và `clean_text` giúp không trùng lặp code giữa luồng đọc file và luồng nhập text. |
| **Nội dung được sử dụng** | Hàm `document_from_text` đặt trong `ai/tv1_parsing_quiz/roadmap.py` (dòng 15–28). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Dùng `Path(...).name` cho `filename` để tránh trường hợp `title` chứa ký tự đường dẫn gây sai lệch tên tệp hiển thị. |
| **Cách kiểm chứng** | Kiểm tra tập khóa trả về của `document_from_text("notes.md", ...)` khớp hoàn toàn với `read_document`. |
| **Kết quả áp dụng** | Tạo thành công `document_from_text` trong `ai/tv1_parsing_quiz/roadmap.py`. |

---

### AI-TV1-020 – Thiết kế system prompt cho Knowledge Map và thang tính phút theo độ khó

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-020` |
| **Thời gian** | 14/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thiết kế prompt cho `ai/tv1_parsing_quiz/knowledge_map.py` để LLM phân rã tài liệu thành các chặng kiến thức kèm ước lượng thời lượng học nhất quán theo độ khó. |
| **Prompt đầy đủ** | "Thiết kế `system_prompt` cho `generate_knowledge_map(cleaned_text, total_pages)` đọc văn bản slide dài `total_pages` trang và bóc tách Bản đồ cấu trúc. Đưa vào quy tắc tính thời gian: EASY (khái niệm cơ bản) = 1.5 phút/trang, MEDIUM (định nghĩa chuyên sâu, sơ đồ khối) = 3 phút/trang, HARD (công thức cốt lõi, SQL, chuẩn hóa CSDL) = 5 phút/trang, làm tròn lên số nguyên gần nhất. Kèm ví dụ JSON chuẩn (`document_title`, `sections`)." |
| **Phản hồi đầy đủ** | Claude viết `system_prompt` chứa thang quy đổi 1.5 / 3 / 5 phút/trang, ví dụ JSON mẫu (`SEC_01`, `pages: "1-15"`, `difficulty: "EASY"`, `minutes: 23`, `passed: false`, `key_points` 3 ý). |
| **Nhận xét, đánh giá** | Đưa ví dụ cụ thể (như công thức, SQL, chuẩn hóa CSDL vào mức `HARD`) rất hợp với các giáo trình kỹ thuật và giúp mô hình gán độ khó ổn định hơn. |
| **Nội dung được sử dụng** | Toàn bộ phần `system_prompt` và thang thời gian trong `ai/tv1_parsing_quiz/knowledge_map.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không để LLM tự quyết định ngẫu hứng đơn vị thời gian; bắt buộc ép số phút nguyên dương và làm tròn lên. |
| **Cách kiểm chứng** | Đối chiếu cấu trúc JSON sinh ra với schema đã chốt ở `AI-TV1-003`. |
| **Kết quả áp dụng** | Hoàn thiện prompt cốt lõi của `knowledge_map.py`. |

---

### AI-TV1-021 – Cài đặt `generate_knowledge_map` và cơ chế fallback an toàn khi lỗi

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-021` |
| **Thời gian** | 14/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Hoàn thiện hàm `generate_knowledge_map` với cấu hình `provider_for("ai1")`, `max_tokens=4000` và xử lý ngoại lệ không làm sập luồng gọi của Backend/Frontend. |
| **Prompt đầy đủ** | "Hoàn thiện hàm `generate_knowledge_map(cleaned_text, total_pages, provider=None)` trong `knowledge_map.py`: gọi `call_llm_json` với `provider` ưu tiên tham số truyền vào rồi mới tới `provider_for('ai1')`, `max_tokens=4000`. Nếu lỗi `JSONDecodeError` hoặc lỗi gọi API thì in log an toàn và trả về fallback `{'document_title': ..., 'sections': []}`." |
| **Phản hồi đầy đủ** | Claude cài đặt phần gọi `call_llm_json`, parse `json.loads(raw_json)` và bọc hai nhánh `except json.JSONDecodeError` / `except Exception` trả về schema có `sections: []`. |
| **Nhận xét, đánh giá** | Đặt `max_tokens=4000` giúp tài liệu dài nhiều chặng không bị cắt cụt JSON; mặc định `provider=None` cho phép chuyển đổi Gemini/OpenAI linh hoạt từ UI. |
| **Nội dung được sử dụng** | Hàm `generate_knowledge_map` và block `__main__` trong `ai/tv1_parsing_quiz/knowledge_map.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bỏ hard-code `provider="gemini"` ở tham số mặc định của hàm; chỉ in độ dài nội dung khi lỗi JSON thay vì in toàn bộ `raw_json`. |
| **Cách kiểm chứng** | Kiểm tra cú pháp bằng `py_compile` và chạy thử fallback khi `call_llm_json` ném ngoại lệ. |
| **Kết quả áp dụng** | Hoàn thiện `ai/tv1_parsing_quiz/knowledge_map.py`. |

---

### AI-TV1-022 – Thiết kế `generate_diagnostic_quiz` sinh 5–10 câu Quiz gắn `section_id`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-022` |
| **Thời gian** | 15/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Xây dựng `ai/tv1_parsing_quiz/quiz_generator.py` sinh câu hỏi trắc nghiệm đầu vào (Nhánh A) trải đều các chặng trong Knowledge Map để khấu trừ kiến thức đã biết. |
| **Prompt đầy đủ** | "Viết hàm `generate_diagnostic_quiz(cleaned_text, knowledge_map, num_questions=5, provider=None)` nhận văn bản đã làm sạch và `knowledge_map`. Trích xuất `sections_info` dạng `- ID: ..., Tiêu đề: ...` đưa vào `system_prompt`, yêu cầu LLM sinh `num_questions` câu trắc nghiệm 4 đáp án A–D, chỉ 1 đáp án đúng, trải đều các mục và gắn chính xác `section_id` cùng `explanation`." |
| **Phản hồi đầy đủ** | Claude tạo `sections_info` bằng list comprehension trên `knowledge_map.get("sections", [])`, chèn vào `system_prompt` kèm JSON mẫu `{"quiz": [...]}` và gọi `call_llm_json(..., max_tokens=4000)`. |
| **Nhận xét, đánh giá** | Truyền tường minh danh sách `(id, title)` vào system prompt giúp hạn chế lỗi LLM tự nghĩ ra mã `SEC_99` không tồn tại trong Knowledge Map. |
| **Nội dung được sử dụng** | `sections_info`, `system_prompt` và lời gọi `call_llm_json` trong `ai/tv1_parsing_quiz/quiz_generator.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Mặc định `provider=None` để lấy theo `provider_for("ai1")` thay vì cố định `"gemini"`. |
| **Cách kiểm chứng** | Kiểm tra `sections_info` và định dạng dict đầu ra với dữ liệu mẫu 2 chặng (`MLP` và `Lan truyền ngược`). |
| **Kết quả áp dụng** | Hoàn thiện phần sinh quiz của `ai/tv1_parsing_quiz/quiz_generator.py`. |

---

### AI-TV1-023 – Rà soát xử lý lỗi và kiểm thử độc lập `quiz_generator.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-023` |
| **Thời gian** | 15/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm `generate_diagnostic_quiz` xử lý an toàn khi Knowledge Map rỗng hoặc LLM trả về JSON hỏng, và có thể chạy kiểm thử độc lập từ CLI. |
| **Prompt đầy đủ** | "Rà soát `quiz_generator.py`: khi `call_llm_json` trả lỗi JSON hoặc mất kết nối API, cần trả về `{'quiz': []}` để tầng `roadmap.py` kích hoạt fallback quiz từ `key_points`. Không in raw text LLM ra log lỗi. Bổ sung block `if __name__ == '__main__':` với dữ liệu mẫu để test độc lập." |
| **Phản hồi đầy đủ** | Claude rà soát 2 khối `except json.JSONDecodeError` và `except Exception` cùng trả `{"quiz": []}`, chỉ in độ dài nội dung hoặc `type(e).__name__`, và thêm block `__main__` với `num_questions=2`. |
| **Nhận xét, đánh giá** | Trả `{"quiz": []}` sạch sẽ giúp nhánh `_fallback_diagnostic_quizzes` ở `roadmap.py` tiếp quản mượt mà mà không cần try/catch phức tạp ở caller. |
| **Nội dung được sử dụng** | Xử lý ngoại lệ và block `__main__` trong `ai/tv1_parsing_quiz/quiz_generator.py` (dòng 61–81). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ `str(e)` trong câu `print` ngoại lệ để tránh lộ chuỗi phản hồi dài. |
| **Cách kiểm chứng** | Kiểm tra `py_compile` và thử gọi hàm khi `knowledge_map={"sections": []}`. |
| **Kết quả áp dụng** | Ổn định module `ai/tv1_parsing_quiz/quiz_generator.py`. |

---

### AI-TV1-024 – Thiết kế `scan_draft_progress` đối chiếu Đề bài và Bản nháp (Nhánh B)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-024` |
| **Thời gian** | 16/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Xây dựng `ai/tv1_parsing_quiz/draft_scanner.py` phục vụ Nhánh B (chạy deadline bài tập lớn/đồ án): bóc tách yêu cầu đề bài và đánh dấu yêu cầu nào đã hoàn thiện trong bản nháp. |
| **Prompt đầy đủ** | "Viết hàm `scan_draft_progress(assignment_text, draft_text, provider=None)` đối chiếu Đề bài (Assignment) và Bản nháp (Draft). Yêu cầu AI: (1) bóc tách đề bài thành các yêu cầu nhỏ gắn ID `REQ_01`, `REQ_02`...; (2) đánh giá độ khó EASY (30p), MEDIUM (60p), HARD (120p); (3) đối chiếu với bản nháp xem đã làm ở mức cơ bản chưa (`is_completed: true/false`) và ghi `feedback` ngắn gọn vào JSON `draft_analysis`." |
| **Phản hồi đầy đủ** | Claude viết `scan_draft_progress` ghép `assignment_text` và `draft_text` thành 2 khối rõ ràng trong `prompt`, đưa quy tắc gán `REQ_xx` và bảng thời lượng `30p/60p/120p` vào `system_prompt`, gọi `call_llm_json(..., max_tokens=4000)`. |
| **Nhận xét, đánh giá** | Thời lượng cố định theo độ khó `30/60/120` phút phù hợp với đặc thù bài tập lập trình/đồ án (đề ngắn nhưng tốn nhiều thời gian thực thi). |
| **Nội dung được sử dụng** | Toàn bộ `system_prompt`, `prompt` và lời gọi `call_llm_json` trong `ai/tv1_parsing_quiz/draft_scanner.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đặt `provider=None` để ưu tiên lấy cấu hình `provider_for("ai1")` khi chạy trong app. |
| **Cách kiểm chứng** | Đối chiếu schema `draft_analysis` với hàm `build_draft_plan` ở `roadmap.py`. |
| **Kết quả áp dụng** | Hoàn thiện logic cốt lõi của `ai/tv1_parsing_quiz/draft_scanner.py`. |

---

### AI-TV1-025 – Xử lý lỗi an toàn và kiểm thử độc lập `draft_scanner.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-025` |
| **Thời gian** | 17/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Hoàn thiện xử lý ngoại lệ trong `draft_scanner.py` trả về `{"draft_analysis": []}` khi lỗi và chuẩn bị kịch bản test độc lập trên mẫu đề bài thực tế. |
| **Prompt đầy đủ** | "Rà soát xử lý lỗi trong `draft_scanner.py`: khi `call_llm_json` hoặc `json.loads` thất bại, trả về `{'draft_analysis': []}` để `roadmap.build_draft_plan` nhận biết trạng thái fallback; log lỗi chỉ in độ dài nội dung hoặc tên loại lỗi. Thêm block `__main__` với đề bài mẫu 3 yêu cầu." |
| **Phản hồi đầy đủ** | Claude hoàn thiện 2 nhánh `except` trả `{"draft_analysis": []}` và viết block `__main__` kiểm tra đề bài 3 ý đối chiếu bản nháp đã xong 2 ý. |
| **Nhận xét, đánh giá** | Tách rõ lỗi hệ thống và bản nháp trống giúp `core/pipeline.scan_draft` trả thông báo thân thiện cho sinh viên thử lại. |
| **Nội dung được sử dụng** | Xử lý lỗi và block test độc lập trong `ai/tv1_parsing_quiz/draft_scanner.py` (dòng 67–81). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ biến chuỗi lỗi thô khỏi câu `print` ngoại lệ. |
| **Cách kiểm chứng** | Kiểm tra `py_compile` và thử đầu ra fallback khi `call_llm_json` trả chuỗi không hợp lệ. |
| **Kết quả áp dụng** | Hoàn thiện `ai/tv1_parsing_quiz/draft_scanner.py`. |

---

### AI-TV1-026 – Dùng GitHub Copilot sinh test tham số hóa `max_tokens=4000` cho 3 module TV1

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-026` |
| **Thời gian** | 17/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Dùng GitHub Copilot sinh test tự động đảm bảo cả 3 hàm gọi LLM chính của TV1 (`generate_knowledge_map`, `generate_diagnostic_quiz`, `scan_draft_progress`) đều truyền đúng `max_tokens=4000` để không bị cắt cụt JSON. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_llm_client.py`, dùng `@pytest.mark.parametrize` sinh hàm `test_tv1_json_calls_request_4000_tokens` kiểm tra 3 module `knowledge_map`, `quiz_generator` và `draft_scanner` khi `monkeypatch` hàm `call_llm_json` đều trả đúng JSON mẫu và có `captured['max_tokens'] == 4000`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test tham số hóa (`dòng 334–364` của `test_llm_client.py`) dùng `__import__(module_name, fromlist=[""])` và `monkeypatch.setattr(module, "call_llm_json", ...)`. |
| **Nhận xét, đánh giá** | Dùng `@pytest.mark.parametrize` giúp gom 3 ca kiểm tra giống nhau vào một test sạch sẽ, dễ mở rộng nếu TV1 thêm module mới. |
| **Nội dung được sử dụng** | Hàm `test_tv1_json_calls_request_4000_tokens` trong `frontend/tests/test_llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Giữ nguyên khóa kỳ vọng tối thiểu cho từng module (`document_title`/`sections`, `quiz`, `draft_analysis`). |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_llm_client.py -k test_tv1_json_calls_request_4000_tokens -v`. |
| **Kết quả áp dụng** | 3/3 ca tham số hóa của test PASS. |

---

### AI-TV1-027 – Xây dựng `_page_bounds` và `_page_text` trong `roadmap.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-027` |
| **Thời gian** | 18/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Xử lý trường hợp LLM trả phạm vi trang ngoài giới hạn (VD: `"0-5"` hoặc `"10-200"` trên tài liệu chỉ có 2 trang) và trích xuất chính xác `section["content"]` từ danh sách `pages`. |
| **Prompt đầy đủ** | "Trong `ai/tv1_parsing_quiz/roadmap.py`, viết `_page_bounds(value, page_count)` dùng regex trích các số nguyên từ chuỗi `pages`, kẹp chặt về đoạn `[1, page_count]` và bảo đảm `first <= last`. Sau đó viết `_page_text(pages, bounds)` ghép phần `text` của các trang nằm trong `bounds` để làm `content` cho từng section." |
| **Phản hồi đầy đủ** | Claude viết `_page_bounds` dùng `re.findall(r"\d+", ...)` và `min(max(1, ...), page_count)`, cùng `_page_text` lọc `first <= int(page.get("page", 0) or 0) <= last`. |
| **Nhận xét, đánh giá** | Bảo đảm `section["pages"]` và `section["content"]` luôn khớp với số trang thực tế của tài liệu, ngăn lỗi chỉ số trang âm hoặc trang 0 hiển thị lên UI. |
| **Nội dung được sử dụng** | `_page_bounds` và `_page_text` trong `ai/tv1_parsing_quiz/roadmap.py` (dòng 31–50). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Nếu chuỗi `pages` không chứa chữ số nào (`bounds is None`), `_page_text` trả toàn văn để không làm mất nội dung tra cứu của AI2. |
| **Cách kiểm chứng** | Kiểm tra với trường hợp `pages="0-5"` trên tài liệu 2 trang chuẩn hóa về `"1-2"`. |
| **Kết quả áp dụng** | Tích hợp vào `build_roadmap` trong `ai/tv1_parsing_quiz/roadmap.py`. |

---

### AI-TV1-028 – Xây dựng `_estimate_key_points` và chuẩn hóa section trong `build_roadmap`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-028` |
| **Thời gian** | 18/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chuẩn hóa các trường `id`, `difficulty`, `minutes` và bảo đảm mỗi section luôn có tối thiểu 3 `key_points` hợp lệ ngay cả khi LLM trả thiếu hoặc sai kiểu dữ liệu. |
| **Prompt đầy đủ** | "Trong `roadmap.py`, viết `_estimate_key_points(content)` tách câu có độ dài >= 12 ký tự từ nội dung chặng (tối đa 3 ý, cắt ở 220 ký tự), và viết phần chuẩn hóa `sections` trong `build_roadmap`: ép `difficulty` về `{'EASY', 'MEDIUM', 'HARD'}` (mặc định `'MEDIUM'`), ép `minutes` về số nguyên dương (mặc định `3`), đặt `passed=False`, và bổ sung đủ ít nhất 3 `key_points`." |
| **Phản hồi đầy đủ** | Claude viết `_estimate_key_points` và vòng lặp chuẩn hóa trong `build_roadmap`, kiểm tra `isinstance(item, dict)`, ép kiểu an toàn cho `minutes` qua `int(float(...))`, và chèn thêm ý mặc định nếu `len(key_points) < 3`. |
| **Nhận xét, đánh giá** | Ép kiểu `int(float(item.get("minutes", 0)))` xử lý tốt cả trường hợp LLM trả `"12"`, `"12.0"` hoặc `12.5`. |
| **Nội dung được sử dụng** | `_estimate_key_points` và vòng lặp chuẩn hóa `sections` trong `roadmap.py` (dòng 77–86, 186–226). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Lọc bỏ các phần tử trong `raw_sections` không phải `dict` (`valid_sections`) thay vì để vòng lặp crash. |
| **Cách kiểm chứng** | Kiểm tra với section giả lập có `difficulty="UNKNOWN"` và `minutes="12"`. |
| **Kết quả áp dụng** | Bảo đảm 100% `sections` đầu ra của `build_roadmap` đạt chuẩn schema. |

---

### AI-TV1-029 – Xây dựng `_normalize_quiz` và ghép quiz vào đúng `section`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-029` |
| **Thời gian** | 18/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chuẩn hóa mọi biến thể định dạng câu hỏi trắc nghiệm do LLM trả về (`options` dạng dict hoặc list, `correct_answer` dạng chữ cái hoặc text đáp án) và gắn vào đúng chặng trong `build_roadmap`. |
| **Prompt đầy đủ** | "Viết `_normalize_quiz(raw, section_id, index)` trong `roadmap.py`: hỗ trợ cả `question` hoặc `question_text`, `options` dạng dict hoặc list (tối đa 4 lựa chọn A–D, chỉ giữ key 1 chữ cái `[A-Z]`, yêu cầu 3 hoặc 4 lựa chọn), và nếu `correct_answer` là nội dung đáp án thì tự dò ngược ra chữ cái A–D. Trong `build_roadmap`, gắn mỗi quiz đã chuẩn hóa vào `section['quiz']` theo `section_id`." |
| **Phản hồi đầy đủ** | Claude viết `_normalize_quiz` xử lý cả dict và list `options`, kiểm tra `len(normalized_options) in {3, 4}`, dò ngược `correct_answer` bằng `.casefold()`, rồi gắn vào `by_section.get(quiz["section_id"])` trong `build_roadmap`. |
| **Nhận xét, đánh giá** | Rất hữu ích vì LLM đôi lúc trả `options` là mảng 4 chuỗi hoặc ghi `correct_answer` bằng nguyên văn câu trả lời thay vì chữ cái `"A"`. |
| **Nội dung được sử dụng** | `_normalize_quiz` và logic ánh xạ quiz vào `sections` trong `roadmap.py` (dòng 89–130, 242–256). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Nếu `target is None` nhưng `index <= len(sections)`, gán fallback về `sections[index - 1]` và cập nhật `quiz["section_id"]` để không lãng phí câu hỏi hợp lệ. |
| **Cách kiểm chứng** | Kiểm tra với quiz dạng dict, list và `correct_answer` dạng nội dung văn bản. |
| **Kết quả áp dụng** | Hoàn thiện bước chuẩn hóa và ghép quiz trong `roadmap.py`. |

---

### AI-TV1-030 – Xây dựng `_fallback_sections` và `_roadmap_result` khi LLM trả rỗng

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-030` |
| **Thời gian** | 19/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm khi `generate_knowledge_map` trả rỗng (mất mạng, hết quota, sai API key), hệ thống vẫn chia được tài liệu thành các chặng hợp lý theo số trang và gắn cờ `source: "fallback"`. |
| **Prompt đầy đủ** | "Viết `_fallback_sections(document)` và `_roadmap_result(document, sections, source)` trong `roadmap.py`: nếu LLM không trả section nào hợp lệ, tự chia tài liệu thành `min(3, page_count)` phần đều nhau theo chỉ số trang, đặt tiêu đề `'Phần i (trang ...)'`, `difficulty='MEDIUM'`, `minutes = max(1, (last - first + 1) * 3)`, trích `content` và `_estimate_key_points`, trả về `source='fallback'`." |
| **Phản hồi đầy đủ** | Claude viết `_fallback_sections` dùng `math.floor` chia đều `page_count` thành tối đa 3 chặng `SEC_01`..`SEC_03`, và `_roadmap_result` đóng gói metadata tài liệu (`document_title`, `filename`, `page_count`, `pages_estimated`, `word_count`, `sections`, `source`). |
| **Nhận xét, đánh giá** | Cờ `source` (`"llm"` vs `"fallback"`) rất minh bạch, giúp tầng gọi phân biệt được kết quả AI thật và kết quả chia tự động. |
| **Nội dung được sử dụng** | `_fallback_sections` và `_roadmap_result` trong `roadmap.py` (dòng 53–74, 268–277). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Áp dụng nhánh fallback cả khi `raw_sections` không rỗng nhưng sau khi lọc phần tử hợp lệ (`if not sections`) không còn section nào. |
| **Cách kiểm chứng** | Chạy `build_roadmap` với `generate_knowledge_map` giả lập trả `{"sections": []}` trên tài liệu 3 trang. |
| **Kết quả áp dụng** | Trả về đúng 3 phần có `source == "fallback"` và `quiz == []`. |

---

### AI-TV1-031 – Xây dựng `_fallback_diagnostic_quizzes` bám sát `key_points`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-031` |
| **Thời gian** | 19/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bổ sung cơ chế tự động tạo câu hỏi trắc nghiệm đầu vào khi Knowledge Map đã tạo được nhưng bước `generate_diagnostic_quiz` bị lỗi hoặc trả rỗng. |
| **Prompt đầy đủ** | "Trong `roadmap.py`, viết `_fallback_diagnostic_quizzes(sections)`: thu thập tất cả `key_points` của các chặng; với mỗi chặng lấy ý chính đầu tiên làm đáp án đúng `'A'`, lấy `key_points` từ các chặng khác làm đáp án nhiễu `'B'`, `'C'`, `'D'` (nếu thiếu nhiễu thì bổ sung phương án mặc định), gắn `source_kind: 'automatic'` và kích hoạt khi toàn bộ sections đều chưa có quiz." |
| **Phản hồi đầy đủ** | Claude viết `_fallback_diagnostic_quizzes` tạo 1 câu hỏi cho mỗi section có `key_points`, gắn `id = f"{section['id']}_Q{index:02d}"` và `source_kind: "automatic"`, được gọi trong `build_roadmap` khi `not any(section["quiz"] for section in sections)`. |
| **Nhận xét, đánh giá** | Giúp sinh viên vẫn làm được bài kiểm tra đầu vào dựa trên nội dung thật của tài liệu thay vì gặp màn hình trống. |
| **Nội dung được sử dụng** | `_fallback_diagnostic_quizzes` trong `ai/tv1_parsing_quiz/roadmap.py` (dòng 133–170, 257–264). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Chỉ tạo quiz dự phòng khi có ít nhất 2 phương án nhiễu (`while len(distractors) < 2`) để đảm bảo câu hỏi có tối thiểu 3 lựa chọn A–C. |
| **Cách kiểm chứng** | Kiểm tra với `generate_knowledge_map` trả 1 section và `generate_diagnostic_quiz` trả `{"quiz": []}`. |
| **Kết quả áp dụng** | Tích hợp vào `build_roadmap` của `ai/tv1_parsing_quiz/roadmap.py`. |

---

### AI-TV1-032 – Xây dựng `build_draft_plan` không sinh dòng giả khi thiếu dữ liệu

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-032` |
| **Thời gian** | 20/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Điều phối luồng Nhánh B qua `build_draft_plan(assignment_text, draft_text, provider=None)` và bảo đảm không tự bịa yêu cầu giả nếu `scan_draft_progress` trả rỗng. |
| **Prompt đầy đủ** | "Viết hàm `build_draft_plan` trong `roadmap.py` gọi `scan_draft_progress`. Ánh xạ mỗi mục `REQ_xx` về chuẩn `section` với `pages='Yêu cầu'`, `passed=bool(item.get('is_completed', False))`, `feedback`, `content=''`, `quiz=[]`. Nếu `draft_analysis` rỗng thì trả về `sections=[]`, `source='fallback'` và thông báo lỗi rõ ràng, tuyệt đối không tạo dòng giả." |
| **Phản hồi đầy đủ** | Claude viết `build_draft_plan` duyệt `raw_items`, ép kiểu an toàn cho `difficulty` và `minutes` (mặc định 60 nếu lỗi), chuẩn hóa `title` bằng `normalize_title_case`, trả `source: "llm"` khi có `sections` và `source: "fallback"` kèm `message` khi rỗng. |
| **Nhận xét, đánh giá** | Khác với tài liệu lý thuyết có thể chia theo trang, đề bài tập không thể chia bừa khi AI chưa bóc được yêu cầu; trả `sections=[]` và báo thử lại là thiết kế trung thực và an toàn. |
| **Nội dung được sử dụng** | Hàm `build_draft_plan` trong `ai/tv1_parsing_quiz/roadmap.py` (dòng 280–317). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đảm bảo `minutes = max(1, int(float(...)))` để không phát sinh thời lượng 0 hoặc âm khi ánh xạ sang Feasibility Gate. |
| **Cách kiểm chứng** | Kiểm tra với trường hợp có `REQ_01` (`is_completed=True`) và trường hợp `draft_analysis=[]`. |
| **Kết quả áp dụng** | Hoàn thiện toàn bộ file `ai/tv1_parsing_quiz/roadmap.py`. |

---

### AI-TV1-033 – Dùng GitHub Copilot sinh 3 test chuẩn hóa roadmap trong `test_pipeline.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-033` |
| **Thời gian** | 21/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test cho `document_from_text`, `build_roadmap` và `_fallback_sections` trong `frontend/tests/test_pipeline.py` bằng `monkeypatch`. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_pipeline.py`, sinh 3 hàm pytest cho `roadmap.py`: (1) `test_document_from_text_builds_read_document_shape` kiểm tra đủ 7 khóa trả về; (2) `test_build_roadmap_normalizes_sections_quizzes_and_explicit_provider` kiểm tra chuẩn hóa `pages='0-5' -> '1-2'`, `difficulty='UNKNOWN' -> 'MEDIUM'`, `minutes='12' -> 12`, `key_points >= 3` và truyền đúng `provider='openai'`; (3) `test_empty_llm_roadmap_uses_three_way_page_fallback` kiểm tra chia 3 phần khi LLM rỗng." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh 3 hàm test hoàn chỉnh tại dòng 40–105 của `frontend/tests/test_pipeline.py`. |
| **Nhận xét, đánh giá** | Copilot sinh khung kiểm thử rất nhanh; cần chú ý tạo chuỗi đầu vào đủ > 400 từ/trang để kiểm tra chính xác nhánh đa trang. |
| **Nội dung được sử dụng** | 3 hàm test đầu của `roadmap` trong `frontend/tests/test_pipeline.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Chỉnh chuỗi kiểm thử trong `test_build_roadmap_normalizes_sections_quizzes_and_explicit_provider` thành 750 từ (3 dòng × 250 từ) để tạo đúng 2 trang ước lượng. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_pipeline.py -k "document_from_text or build_roadmap or empty_llm_roadmap" -v`. |
| **Kết quả áp dụng** | 3/3 test case PASS. |

---

### AI-TV1-034 – Dùng GitHub Copilot sinh 2 test fallback quiz & draft plan trong `test_pipeline.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-034` |
| **Thời gian** | 21/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh tiếp unit test cho `_fallback_diagnostic_quizzes` và `build_draft_plan` trong `frontend/tests/test_pipeline.py`. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_pipeline.py`, sinh thêm 2 hàm pytest cho `roadmap.py`: (1) `test_roadmap_adds_grounded_fallback_quiz_when_quiz_llm_is_empty` xác nhận quiz dự phòng có `source_kind == 'automatic'`, `correct_answer == 'A'` và `options['A']` khớp `key_points[0]`; (2) `test_draft_plan_maps_completed_requirements_without_fake_rows` xác nhận cả nhánh `REQ_01` lẫn nhánh rỗng `source == 'fallback'` không sinh dòng giả." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh 2 hàm test tại dòng 107–161 của `frontend/tests/test_pipeline.py`. |
| **Nhận xét, đánh giá** | Bao phủ tốt cả trường hợp thành công lẫn trường hợp LLM không phân tích được bản nháp. |
| **Nội dung được sử dụng** | 2 hàm test fallback quiz & draft plan trong `frontend/tests/test_pipeline.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung `assert empty["message"]` ở nhánh rỗng để đảm bảo luôn có thông báo hướng dẫn người dùng khi fallback. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_pipeline.py -k "grounded_fallback_quiz or draft_plan" -v`. |
| **Kết quả áp dụng** | 2/2 test case PASS. |

---

### AI-TV1-035 – Định nghĩa `VIETNAMESE_CASE_RULE` và `ALLOWED_PROPER_NOUNS` trong `core/constants.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-035` |
| **Thời gian** | 22/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khắc phục hiện tượng mô hình AI hay trả tiêu đề tiếng Việt dạng viết hoa tất cả chữ cái đầu (Title Case), đồng thời chốt danh sách tên riêng được phép giữ nguyên dạng viết hoa. |
| **Prompt đầy đủ** | "Trong `core/constants.py`, hãy định nghĩa hằng số quy tắc viết câu tiếng Việt `VIETNAMESE_CASE_RULE` để chèn vào các prompt AI1, và tuple `ALLOWED_PROPER_NOUNS` liệt kê các từ khóa/tên riêng kỹ thuật của dự án cần giữ nguyên cách viết hoa khi hậu xử lý tiêu đề." |
| **Phản hồi đầy đủ** | Claude đề xuất `VIETNAMESE_CASE_RULE = ("Viết tiếng Việt đúng chính tả, chỉ viết hoa chữ cái đầu câu và tên riêng, không viết hoa kiểu Title Case.")` và `ALLOWED_PROPER_NOUNS` gồm `"AI"`, `"RAG"`, `"Pareto"`, `"Pomodoro"`, `"Socratic"`, `"Streamlit"`, `"IBM"`, `"Plex"`, `"Mono"`, `"IBM Plex Mono"`. |
| **Nhận xét, đánh giá** | Đặt tập trung trong `core/constants.py` giúp cả AI1, AI2 và Frontend dùng chung một chuẩn văn bản tiếng Việt nhất quán. |
| **Nội dung được sử dụng** | `VIETNAMESE_CASE_RULE` và `ALLOWED_PROPER_NOUNS` trong `core/constants.py` (dòng 15–31). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung cả cụm `"IBM Plex Mono"` lẫn từng thành phần `"IBM"`, `"Plex"`, `"Mono"` để bộ tách từ theo từng từ không hạ chữ thường nhầm. |
| **Cách kiểm chứng** | Kiểm tra import hai hằng số từ `core.constants` vào `core/text.py` và các file AI1. |
| **Kết quả áp dụng** | Chuẩn hóa hằng số ngôn ngữ tại `core/constants.py`. |

---

### AI-TV1-036 – Chèn `VIETNAMESE_CASE_RULE` vào 5 file prompt của phân hệ AI1

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-036` |
| **Thời gian** | 22/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Đồng bộ chèn `VIETNAMESE_CASE_RULE` vào toàn bộ system prompt sinh nội dung tiếng Việt của TV1 (`knowledge_map.py`, `quiz_generator.py`, `draft_scanner.py`, `review_quiz.py`, `section_translator.py`). |
| **Prompt đầy đủ** | "Hướng dẫn cách chèn `{VIETNAMESE_CASE_RULE}` vào các file `knowledge_map.py`, `quiz_generator.py`, `draft_scanner.py`, `review_quiz.py` và `section_translator.py` sao cho an toàn với chuỗi chứa ví dụ JSON nhiều dấu ngoặc nhọn `{}`." |
| **Phản hồi đầy đủ** | Claude giải thích: với 4 file đã dùng f-string (`knowledge_map.py`, `quiz_generator.py`, `review_quiz.py`, `section_translator.py`), nội suy trực tiếp `{VIETNAMESE_CASE_RULE}`; riêng `draft_scanner.py` đang dùng chuỗi thường chứa nhiều `{ }` JSON mẫu nên giữ chuỗi thường và nối `.replace("{VIETNAMESE_CASE_RULE}", VIETNAMESE_CASE_RULE)` để không phải escape hàng loạt dấu ngoặc nhọn. |
| **Nhận xét, đánh giá** | Rất cẩn thận; nếu đổi `draft_scanner.py` sang f-string mà quên double `{{ }}` cho phần JSON mẫu sẽ gây `NameError`/`KeyError` ngay khi chạy. |
| **Nội dung được sử dụng** | Cách nội suy ở cả 5 file prompt của `ai/tv1_parsing_quiz/`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không viết lại toàn bộ JSON mẫu trong `draft_scanner.py` sang `{{ }}`; dùng `.replace()` giữ nguyên mẫu JSON dễ đọc và sạch diff. |
| **Cách kiểm chứng** | Sinh test bắt `system_prompt` ở mục `AI-TV1-038`. |
| **Kết quả áp dụng** | Cả 5 file prompt AI1 đều mang quy tắc viết hoa câu tiếng Việt thống nhất. |

---

### AI-TV1-037 – Xây dựng `normalize_title_case` giữ chữ viết tắt và tên riêng (`core/text.py`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-037` |
| **Thời gian** | 23/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Tạo hàm hậu xử lý tự động chuyển các tiêu đề tiếng Việt bị viết hoa dạng Title Case về sentence case nhưng giữ nguyên từ viết tắt (`AI`, `RAG`, `SQL`) và `ALLOWED_PROPER_NOUNS`. |
| **Prompt đầy đủ** | "Viết hàm `normalize_title_case(value)` trong `core/text.py`: dùng regex `_ACRONYM_RE = r'^[A-Z]{2,5}$'` và `_WORD_RE` hỗ trợ tiếng Việt có dấu `À-ỹ`. Chỉ chuẩn hóa khi tỷ lệ từ có ký tự đầu viết hoa `>= 0.6` (không tính acronym và `ALLOWED_PROPER_NOUNS`); khi chuẩn hóa thì viết hoa chữ cái đầu từ đầu tiên, giữ nguyên acronym/tên riêng và hạ chữ thường các từ còn lại." |
| **Phản hồi đầy đủ** | Claude viết `normalize_title_case` trong `core/text.py` (dòng 12–48) giữ nguyên dấu câu/khoảng trắng gốc thông qua vị trí `match.start()` / `match.end()`, sau đó tích hợp vào `roadmap.py` và `review_quiz.py`. |
| **Nhận xét, đánh giá** | Giữ nguyên ký tự phân cách gốc (`&`, `-`, dấu ngoặc) thay vì `split()` nối lại bằng khoảng trắng giúp không làm hỏng định dạng tiêu đề gốc. |
| **Nội dung được sử dụng** | Toàn bộ module `core/text.py` và các điểm gọi tại `roadmap.py`, `review_quiz.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không hạ chữ thường chuỗi khi `initial_caps / countable < 0.6` để tránh sửa nhầm các câu văn bình thường có vài danh từ riêng ở giữa câu. |
| **Cách kiểm chứng** | Chạy kiểm tra với chuỗi `"Cổng Kiểm Tra Tải Nhận Thức & Mục Tiêu Kỳ Vọng"` và `"Xây Dựng RAG Với AI"`. |
| **Kết quả áp dụng** | Tích hợp vào `core/text.py` và toàn bộ đầu ra tiêu đề chặng của AI1. |

---

### AI-TV1-038 – Dùng GitHub Copilot sinh test quy tắc tiếng Việt và giữ chữ viết tắt

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-038` |
| **Thời gian** | 23/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test xác minh `draft_scanner.py` đã thay thế đúng placeholder `{VIETNAMESE_CASE_RULE}` và `normalize_title_case` bảo toàn acronym/tên riêng. |
| **Prompt đầy đủ** | "Sinh 2 test: (1) `test_draft_scanner_interpolates_sentence_case_rule` trong `frontend/tests/test_vietnamese_prompt_rules.py` dùng `monkeypatch` bắt `system_prompt` của `draft_scanner.scan_draft_progress` kiểm tra `VIETNAMESE_CASE_RULE in system_prompt` và `'{VIETNAMESE_CASE_RULE}' not in system_prompt`; (2) `test_title_case_normalization_preserves_acronyms_and_proper_nouns` kiểm tra `normalize_title_case` giữ `RAG`, `AI`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test tại `frontend/tests/test_vietnamese_prompt_rules.py` (dòng 5–17) và ca kiểm thử `normalize_title_case` trong `frontend/tests/test_schedule_logic.py`. |
| **Nhận xét, đánh giá** | Nhờ test này đã khóa chặt lỗi sót placeholder `{VIETNAMESE_CASE_RULE}` nếu sau này có sửa lại chuỗi prompt trong `draft_scanner.py`. |
| **Nội dung được sử dụng** | File `frontend/tests/test_vietnamese_prompt_rules.py` và test tương ứng trong `test_schedule_logic.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Truyền `provider="mock"` khi gọi `scan_draft_progress` trong test để không phụ thuộc cấu hình môi trường `.env`. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_vietnamese_prompt_rules.py frontend/tests/test_schedule_logic.py::test_title_case_normalization_preserves_acronyms_and_proper_nouns -v`. |
| **Kết quả áp dụng** | 2/2 test case PASS. |

---

### AI-TV1-039 – Phối hợp TV1–TV2 xử lý xung đột làm sạch văn bản (`section["content"]`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-039` |
| **Thời gian** | 24/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Phối hợp AI Team (TV1 & TV2) đầu Tuần 3 để giải quyết xung đột khi AI2 gọi bộ clean văn bản của mình lên `section["content"]` do AI1 đã làm sạch sẵn. |
| **Prompt đầy đủ** | "Khi ghép module AI1 (`file_reader.py` + `roadmap.py`) với AI2 (`chunking.py` + `rag_assistant.py`), bộ lọc của AI2 đang xóa các dòng ngắn hoặc dòng giống số trang trong `section['content']` đã chuẩn hóa từ AI1. Hãy phân tích và đề xuất cách phân chia ranh giới dữ liệu sạch giữa TV1 và TV2." |
| **Phản hồi đầy đủ** | Claude đề xuất giữ `section["content"]` đã làm sạch từ AI1 (`clean_pdf_text` + `_page_text`) làm nguồn văn bản chuẩn; AI2 thêm tham số `clean=False` khi chunk từ `sections` của AI1, chỉ dùng cleaner của AI2 cho `doc_text` thô truyền trực tiếp. |
| **Nhận xét, đánh giá** | Giải quyết dứt điểm lỗi mất tiêu đề và lệch vị trí trích dẫn trong Trợ lý RAG tại chỗ. |
| **Nội dung được sử dụng** | Quy ước giữ nguyên `section["content"]` làm nguồn chuẩn giữa AI1 và AI2 (hạng mục C10 trong `docs/integration_report.md`). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không thực hiện bước làm sạch thứ hai trên `section["content"]` bên trong `roadmap.py` hoặc `core/pipeline.py`. |
| **Cách kiểm chứng** | Kiểm tra luồng đọc -> tạo `sections` -> truy vấn RAG trả về `source_pages` khớp `section["pages"]`. |
| **Kết quả áp dụng** | Đồng bộ thành công ranh giới văn bản giữa TV1 và TV2. |

---

### AI-TV1-040 – Kiểm tra luồng truyền `sections` từ TV1 sang `ask_assistant` và `checkout_generate`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-040` |
| **Thời gian** | 24/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm cấu trúc `sections` do `build_roadmap` xuất ra đáp ứng đầy đủ các trường mà `rag_assistant` và `checkout_verifier` của TV2 đọc vào. |
| **Prompt đầy đủ** | "Đối chiếu danh sách khóa trên mỗi `section` của `roadmap.py` (`id`, `title`, `pages`, `difficulty`, `minutes`, `passed`, `key_points`, `content`, `quiz`) với các hàm `answer_lookup` và `run_checkout` của AI2 xem có thiếu khóa hay lệch kiểu dữ liệu nào khi ghép qua `core/pipeline.py`." |
| **Phản hồi đầy đủ** | Claude kiểm tra `core/pipeline.ask_assistant` và `checkout_generate`: `ask_assistant` tra `section["id"] == source_section` để lấy `section["pages"]` gán vào `source_pages`, còn AI2 đọc `id`, `title`, `content`, `pages`, `key_points` — hoàn toàn tương thích với đầu ra của `roadmap.py`. |
| **Nhận xét, đánh giá** | Rà soát sớm đầu Tuần 3 giúp tránh lỗi `KeyError` khi TV3 ghép API và TV4 ghép giao diện. |
| **Nội dung được sử dụng** | Bảng đối chiếu trường giữa `roadmap.py` và `core/pipeline.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bảo đảm `build_draft_plan` cũng điền đủ khóa `content: ""` và `quiz: []` để cùng một schema `section` dùng chung cho cả Nhánh A và Nhánh B. |
| **Cách kiểm chứng** | Kiểm tra chạy thử hàm `ask_assistant` và `checkout_generate` trên `parsed["sections"]` từ `parse_text`. |
| **Kết quả áp dụng** | Xác nhận tương thích hoàn toàn giữa đầu ra TV1 và đầu vào TV2. |

---

### AI-TV1-041 – Thiết kế `_split_paragraphs` cắt đoạn dịch tối đa 3000 ký tự (`section_translator.py`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-041` |
| **Thời gian** | 25/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Xây dựng hàm tách văn bản `_split_paragraphs(text, max_length=MAX_CHUNK_LENGTH)` trong `ai/tv1_parsing_quiz/section_translator.py` để dịch tài liệu dài mà không vượt quá giới hạn output token. |
| **Prompt đầy đủ** | "Viết hàm `_split_paragraphs(text, max_length=3000)` trong `section_translator.py`: duyệt các dòng bằng `splitlines(keepends=True)`, gom các dòng vào chunk hiện tại đến khi sắp vượt `max_length`; nếu một dòng đơn dài hơn `max_length`, tách nhỏ thành nhiều phần không vượt `max_length` để bảo toàn tuyệt đối thứ tự và dấu xuống dòng gốc." |
| **Phản hồi đầy đủ** | Claude cài đặt `_split_paragraphs` với `MAX_CHUNK_LENGTH = 3000`, giữ nguyên ký tự xuống dòng qua `keepends=True`, cắt lát `[index:index + max_length]` cho dòng siêu dài và trả `[""]` nếu chuỗi trống. |
| **Nhận xét, đánh giá** | Dùng `splitlines(keepends=True)` tốt hơn `split("\n")` vì giữ nguyên chính xác `\n` hay `\r\n` khi ghép các chunk dịch lại bằng `"".join(translations)`. |
| **Nội dung được sử dụng** | `MAX_CHUNK_LENGTH = 3000` và `_split_paragraphs` trong `section_translator.py` (dòng 9–34). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đóng gói chunk `current` trước khi cắt dòng siêu dài để thứ tự các phần luôn tuần tự 100%. |
| **Cách kiểm chứng** | Kiểm tra độ dài mọi phần tử trả về của `_split_paragraphs` đều `<= 3000` trên văn bản trộn nhiều đoạn và dòng dài. |
| **Kết quả áp dụng** | Hoàn thiện hàm tách đoạn của `section_translator.py`. |

---

### AI-TV1-042 – Thiết kế prompt dịch thuật giữ công thức, số liệu và thuật ngữ gốc

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-042` |
| **Thời gian** | 25/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thiết kế `system_prompt` cho `translate_text` để bản dịch tiếng Việt tự nhiên, chính xác học thuật mà không làm hỏng công thức toán, đoạn code hay ký hiệu chuyên ngành. |
| **Prompt đầy đủ** | "Viết `system_prompt` cho `translate_text` trong `section_translator.py`: yêu cầu dịch sang tiếng Việt tự nhiên, giữ nguyên số liệu, công thức, ký hiệu, tên riêng và đoạn code; thuật ngữ chuyên ngành dịch sang tiếng Việt kèm từ gốc trong ngoặc ở lần xuất hiện đầu tiên mỗi đoạn; giữ nguyên xuống dòng và thứ tự đoạn, không tóm tắt, chỉ trả JSON `{'translation': '...'}` kèm `VIETNAMESE_CASE_RULE`." |
| **Phản hồi đầy đủ** | Claude tạo `system_prompt` ép chặt cấu trúc JSON `{"translation": "..."}` và đầy đủ ràng buộc giữ nguyên số liệu/code/công thức/xuống dòng. |
| **Nhận xét, đánh giá** | Yêu cầu giữ nguyên code/công thức và chú thích thuật ngữ gốc trong ngoặc rất phù hợp với sinh viên ngành CNTT đọc tài liệu tiếng Anh. |
| **Nội dung được sử dụng** | `system_prompt` trong `translate_text` (`ai/tv1_parsing_quiz/section_translator.py`, dòng 46–54). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không cho phép LLM trả văn bản thuần; bắt buộc bọc trong khóa JSON `"translation"` để tránh mô hình tự thêm lời bình luận ở đầu/cuối. |
| **Cách kiểm chứng** | Kiểm tra định dạng JSON và cấu trúc câu trả về qua `call_llm_json(..., max_tokens=4000)`. |
| **Kết quả áp dụng** | Tích hợp vào `translate_text` của `section_translator.py`. |

---

### AI-TV1-043 – Cài đặt kiểm tra lỗi và chặn trả bản dịch dở dang trong `translate_text`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-043` |
| **Thời gian** | 26/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm nếu văn bản rỗng, chưa cấu hình provider, hoặc có một chunk giữa chừng bị lỗi thì `translate_text` trả `{"error": ...}` và tuyệt đối không trả bản dịch cụt một phần. |
| **Prompt đầy đủ** | "Hoàn thiện hàm `translate_text(text, provider=None)` trong `section_translator.py`: kiểm tra `source.strip()` rỗng, kiểm tra `provider` (`provider_for('ai1')`) bị thiếu, kiểm tra `isinstance(translation, str)` sau `json.loads(raw)`, và nếu bất kỳ chunk nào ném lỗi thì trả ngay `{'error': ...}` không có khóa `'translation'`." |
| **Phản hồi đầy đủ** | Claude cài đặt các nhánh guard đầu hàm và vòng lặp chunk bọc `try...except` trả ngay `{"error": ...}`, chỉ trả `{"translation": "".join(translations)}` ở cuối hàm khi 100% chunk thành công. |
| **Nhận xét, đánh giá** | Cơ chế nguyên tử (all-or-nothing) tránh gây hiểu nhầm cho người học khi đọc phải bản dịch bị mất phần cuối. |
| **Nội dung được sử dụng** | Toàn bộ hàm `translate_text` trong `ai/tv1_parsing_quiz/section_translator.py` (dòng 37–72). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ ý định trả thêm danh sách các chunk đã dịch thành công khi gặp lỗi để giao diện xử lý nhất quán một khóa `"error"`. |
| **Cách kiểm chứng** | Kiểm tra bằng kịch bản giả lập chunk thứ 2 ném `RuntimeError` ở mục `AI-TV1-045`. |
| **Kết quả áp dụng** | Hoàn thiện toàn bộ `ai/tv1_parsing_quiz/section_translator.py`. |

---

### AI-TV1-044 – Dùng GitHub Copilot sinh test tách đoạn và ghép đúng thứ tự khi dịch

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-044` |
| **Thời gian** | 26/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test xác minh `translate_text` tách văn bản dài thành nhiều chunk không vượt `MAX_CHUNK_LENGTH` và ghép bản dịch đúng thứ tự gọi. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_reader_translation.py`, sinh hàm `test_translation_splits_paragraphs_and_joins_in_order(monkeypatch)` thay thế `provider_for` và `call_llm_json` bằng hàm giả ghi lại các `prompt`, trả về `'{\"translation\": \"T' + str(len(calls)) + '\"}'`, kiểm tra `len(calls) >= 2`, mọi chunk `<= MAX_CHUNK_LENGTH` và `result['translation']` ghép đúng `T1T2...`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test hoàn chỉnh tại dòng 20–36 của `frontend/tests/test_reader_translation.py`. |
| **Nhận xét, đánh giá** | Copilot tạo biểu thức kiểm tra `"".join(f"T{i}" for i in range(1, len(calls) + 1))` rất chính xác để phát hiện lỗi đảo hoặc mất đoạn. |
| **Nội dung được sử dụng** | Hàm `test_translation_splits_paragraphs_and_joins_in_order` trong `test_reader_translation.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đảm bảo dữ liệu mẫu trộn cả đoạn ngắn tiếng Việt và đoạn dài tiếng Anh (`"English content. " * 250`) để kiểm chứng ngưỡng 3000 ký tự. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_reader_translation.py::test_translation_splits_paragraphs_and_joins_in_order -v`. |
| **Kết quả áp dụng** | Test PASS. |

---

### AI-TV1-045 – Dùng GitHub Copilot sinh test chặn trả bản dịch dở dang khi lỗi chunk

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-045` |
| **Thời gian** | 26/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh test kiểm chứng `translate_text` không trả về bản dịch một phần nếu chunk thứ 2 gặp lỗi API. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_reader_translation.py`, sinh hàm `test_translation_returns_no_partial_result_when_one_chunk_fails(monkeypatch)` giả lập chunk 1 thành công (`'partial'`) và chunk 2 raise `RuntimeError('provider failed')`, khẳng định `'error' in result` và `'translation' not in result`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test tại dòng 39–55 của `frontend/tests/test_reader_translation.py`. |
| **Nhận xét, đánh giá** | Kịch bản test ngắn gọn, kiểm tra trực tiếp yêu cầu toàn vẹn bản dịch. |
| **Nội dung được sử dụng** | Hàm `test_translation_returns_no_partial_result_when_one_chunk_fails` trong `test_reader_translation.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Giữ nguyên ngưỡng độ dài `"Second. " * 500` (~4000 ký tự) để chắc chắn tách sang lần gọi thứ 2. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_reader_translation.py -v`. |
| **Kết quả áp dụng** | 3/3 test case trong `test_reader_translation.py` PASS. |

---

### AI-TV1-046 – Thiết kế `ReviewQuestionList` và chia lượt ôn 60/40 trong `review_quiz.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-046` |
| **Thời gian** | 27/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Khởi tạo `ai/tv1_parsing_quiz/review_quiz.py` chia các ngày ôn tập theo lượt 5 câu gồm 60% trắc nghiệm (3 câu) và 40% điền khuyết (2 câu), đồng thời giữ tương thích kiểu `list` cho API/UI. |
| **Prompt đầy đủ** | "Thiết kế phần khung của `ai/tv1_parsing_quiz/review_quiz.py`: tạo lớp `ReviewQuestionList(list)` mang thêm thuộc tính `warning` và `automatic_fallback` để không phá vỡ caller đang duyệt kết quả như một list; dùng hằng số `REVIEW_QUESTIONS_PER_DAY = 5`, `REVIEW_MCQ_MINUTES = 1`, `REVIEW_FILL_IN_BLANK_MINUTES = 1.5` từ `core.constants`; tính `round_specs` chia mỗi lượt gồm tối đa 3 MCQ và 2 điền khuyết." |
| **Phản hồi đầy đủ** | Claude viết `ReviewQuestionList(list)`, helper `_section_difficulty`, và vòng lặp `while remaining:` trong `generate_review_questions` tính `round_count = min(REVIEW_QUESTIONS_PER_DAY, remaining)` cùng tỷ lệ `(min(3, round_count), min(2, round_count - min(3, round_count)))`. |
| **Nhận xét, đánh giá** | Kế thừa `list` trong `ReviewQuestionList` là kỹ thuật rất khéo: API/Frontend dùng như mảng câu hỏi bình thường, trong khi caller cần cảnh báo vẫn đọc được `.warning` và `.automatic_fallback`. |
| **Nội dung được sử dụng** | `ReviewQuestionList`, `_section_difficulty` và cách chia `round_specs` trong `review_quiz.py` (dòng 30–42, 325–333). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Trả `ReviewQuestionList()` rỗng ngay đầu hàm nếu `total_count <= 0` hoặc `not sections`. |
| **Cách kiểm chứng** | Kiểm tra chia `round_specs` với `total_count = 5`, `10`, `12`. |
| **Kết quả áp dụng** | Hình thành khung `ai/tv1_parsing_quiz/review_quiz.py`. |

---

### AI-TV1-047 – Xây dựng chuẩn hóa Unicode NFC và lọc trùng quiz chẩn đoán đầu vào

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-047` |
| **Thời gian** | 27/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Bảo đảm bộ câu hỏi ôn tập không lặp lại bất kỳ câu hỏi nào đã dùng ở bài kiểm tra chẩn đoán đầu vào (hỗ trợ cả schema cũ `quiz` và mới `quizzes`). |
| **Prompt đầy đủ** | "Trong `review_quiz.py`, viết `_normalize_question(value)` chuẩn hóa Unicode NFC, hạ chữ thường `.casefold()` và gộp khoảng trắng; viết `_question_keys(question)` sinh khóa nhận diện trùng; và viết `_diagnostic_exclusion_keys(sections)` duyệt qua cả `section.get('quizzes')` lẫn `section.get('quiz')` (chuẩn hóa qua `core.adapters.normalize_quiz`) để trích tập khóa cần loại trừ." |
| **Phản hồi đầy đủ** | Claude cài đặt `_normalize_question` với `unicodedata.normalize("NFC", ...)`, `_question_keys` tạo khóa `("text", text_key)` và `("mcq", text_key, answer_key)`, và `_diagnostic_exclusion_keys` quét mọi câu hỏi chẩn đoán hiện có. |
| **Nhận xét, đánh giá** | Chuẩn hóa Unicode NFC giải quyết triệt để lỗi so sánh chuỗi tiếng Việt trên macOS/Windows (NFD vs NFC). |
| **Nội dung được sử dụng** | `_normalize_question`, `_question_keys`, `_diagnostic_exclusion_keys` trong `review_quiz.py` (dòng 44–72). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Lưu cả khóa `("text", ...)` lẫn `("mcq", ..., ...)` để chặn trùng kể cả khi câu hỏi bị đổi nhẹ đáp án hoặc dạng thức. |
| **Cách kiểm chứng** | Thử so khớp chuỗi NFD và NFC tiếng Việt qua `_normalize_question` và kiểm tra đọc cả `section["quiz"]` lẫn `section["quizzes"]`. |
| **Kết quả áp dụng** | Tích hợp vào `generate_review_questions` của `review_quiz.py`. |

---

### AI-TV1-048 – Xây dựng `generate_fill_in_blank_questions` tạo câu điền khuyết `____`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-048` |
| **Thời gian** | 28/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Sinh các câu hỏi điền khuyết từ nội dung từng chặng, kiểm tra chặt điều kiện đúng 1 chỗ trống `____`, danh sách `accepted_answers` và không trùng các câu đã có trong `used_keys`. |
| **Prompt đầy đủ** | "Viết hàm `generate_fill_in_blank_questions(sections, count, provider=None, used_keys=None, round_no=1)` trong `review_quiz.py`: gửi tối đa 2400 ký tự mỗi section kèm danh sách câu cần tránh (`exclusion`), yêu cầu JSON `questions` có đúng 1 `____`, `answer`, `accepted_answers`, `explanation`, `source`. Lọc bỏ câu thiếu đáp án, sai số lượng `____` hoặc trùng `used_keys`; gắn `answer_minutes = REVIEW_FILL_IN_BLANK_MINUTES`." |
| **Phản hồi đầy đủ** | Claude cài đặt `generate_fill_in_blank_questions` kiểm tra `question.count("____") == 1`, khử trùng `accepted_answers` giữ thứ tự bằng `dict.fromkeys([answer, *map(str, accepted)])`, đo thời gian gọi bằng `perf_counter()`, và tự gọi bổ sung `_fallback_fill_questions` nếu LLM trả thiếu số lượng `count`. |
| **Nhận xét, đánh giá** | Kiểm tra `question.count("____") == 1` là ràng buộc bắt buộc để khớp với bộ chấm điền khuyết trên UI và `core/review.py`. |
| **Nội dung được sử dụng** | Hàm `generate_fill_in_blank_questions` trong `review_quiz.py` (dòng 181–252). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Nếu `call_llm_json` lỗi hoặc parse sai, đặt `generated = []` và chuyển sang nhánh fallback thay vì dừng giữa chừng. |
| **Cách kiểm chứng** | Kiểm tra đầu ra câu điền khuyết có đúng 1 `____` và không trùng `used_keys`. |
| **Kết quả áp dụng** | Tích hợp vào `review_quiz.py`. |

---

### AI-TV1-049 – Xây dựng `_round_mcqs` tái sử dụng `generate_diagnostic_quiz` tránh lặp giữa các lượt

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-049` |
| **Thời gian** | 28/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Sinh phần câu trắc nghiệm ôn tập cho từng lượt ngày bằng cách tái sử dụng `generate_diagnostic_quiz` kết hợp ngữ cảnh các câu đã dùng (`used_text`). |
| **Prompt đầy đủ** | "Viết `_round_mcqs(sections, count, provider, used_keys, round_no)` trong `review_quiz.py`: ghép nội dung các chặng (tối đa 2400 ký tự/chặng) kèm chỉ dẫn lượt ôn ngày `round_no` không được lặp các câu trong `used_keys`, gọi `generate_diagnostic_quiz`, chuẩn hóa `options` (hỗ trợ cả list và dict), lọc trùng `used_keys` và gọi `_fallback_mcq` nếu thiếu." |
| **Phản hồi đầy đủ** | Claude viết `_round_mcqs` ghi log `review_mcq_llm_seconds`, chuẩn hóa `options` list thành dict `A..D`, tra đáp án đúng theo `answer_key` và gắn metadata `source`, `source_kind="llm"`, `answer_minutes=REVIEW_MCQ_MINUTES`, `difficulty`. |
| **Nhận xét, đánh giá** | Tái sử dụng `generate_diagnostic_quiz` giúp không nhân đôi logic prompt JSON trắc nghiệm giữa hai module của TV1. |
| **Nội dung được sử dụng** | Hàm `_round_mcqs` trong `review_quiz.py` (dòng 255–316). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bỏ qua item nếu thiếu `section` khớp trong `by_id` hoặc có ít hơn 3 phương án lựa chọn. |
| **Cách kiểm chứng** | Kiểm tra gọi `_round_mcqs` với `generate_diagnostic_quiz` giả lập trả rỗng sẽ rơi xuống `_fallback_mcq`. |
| **Kết quả áp dụng** | Tích hợp vào `review_quiz.py`. |

---

### AI-TV1-050 – Chạy song song `ThreadPoolExecutor`, cân bằng độ khó và lọc trùng toàn cục

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-050` |
| **Thời gian** | 29/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Giảm độ trễ sinh câu hỏi cho kế hoạch nhiều ngày ôn bằng `ThreadPoolExecutor`, đồng thời cân bằng độ khó/chặng và đảm bảo không trùng lặp xuyên suốt các lượt. |
| **Prompt đầy đủ** | "Trong `review_quiz.py`, viết `_balance_questions(questions, sections, count)` phân nhóm theo `(difficulty, section_id)` và lấy xoay vòng (round-robin) để trải đều độ khó và chặng. Trong `generate_review_questions`, dùng `ThreadPoolExecutor(max_workers=min(4, max(1, len(round_specs)*2)))` chạy song song `_round_mcqs` và `generate_fill_in_blank_questions` từng ngày, sau đó chạy lại bộ lọc trùng tuần tự trên `used_keys` dùng chung." |
| **Phản hồi đầy đủ** | Claude viết `_balance_questions` và luồng `ThreadPoolExecutor` + `as_completed(jobs)` trong `generate_review_questions`, đo thời gian mỗi lượt ngày (`review_round_%s_seconds`), rồi lọc qua `used_keys = set(diagnostic_keys)` để loại bỏ mọi câu trùng giữa các worker song song. |
| **Nhận xét, đánh giá** | Cấp bản sao `set(base_keys)` cho mỗi worker để tránh race condition khi nhiều thread cùng sửa một `set`, rồi hợp nhất và lọc trùng tuần tự ở luồng chính là thiết kế rất an toàn. |
| **Nội dung được sử dụng** | `_balance_questions` và điều phối song song trong `generate_review_questions` (`review_quiz.py`, dòng 75–95, 334–375). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bọc `future.result()` trong `try...except` và log `log.exception("review_round_worker_failed day=%s", day)` để lỗi ở một worker không làm sập các lượt ngày khác. |
| **Cách kiểm chứng** | Kiểm tra kết quả từ nhiều lượt song song không có `id` hay nội dung trùng lặp. |
| **Kết quả áp dụng** | Tối ưu hiệu năng và tính toàn vẹn của `review_quiz.py`. |

---

### AI-TV1-051 – Xây dựng `_fallback_fill_questions` và `_fallback_mcq` từ tài liệu

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-051` |
| **Thời gian** | 29/11/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Sinh câu hỏi ôn tập dự phòng offline khi LLM lỗi hoặc trả thiếu câu, đồng thời cảnh báo rõ ràng nếu tài liệu nguồn quá ngắn không đủ tạo thêm câu khác nhau. |
| **Prompt đầy đủ** | "Trong `review_quiz.py`, viết `_fallback_fill_questions` tách các câu >= 5 từ trong `section['content']`, lọc bỏ `_STOPWORDS` tiếng Việt, ưu tiên từ chứa số hoặc dài để thay đúng 1 lần thành `____`; và viết `_fallback_mcq` sinh câu hỏi từ `key_points`. Nếu sau bước lọc trùng vẫn thiếu so với `total_count`, bù thêm từ fallback và gán `warning = 'Tài liệu không đủ nội dung để tạo thêm câu khác nhau'`." |
| **Phản hồi đầy đủ** | Claude viết `_STOPWORDS`, `_fallback_fill_questions` (regex `\b[\wÀ-ỹ][\wÀ-ỹ0-9.-]{3,}\b`, `re.sub(..., "____", count=1, flags=re.IGNORECASE)`), `_fallback_mcq` và nhánh bù cuối hàm `generate_review_questions` kèm `automatic_fallback=True` khi xuất hiện câu `source_kind == "automatic"`. |
| **Nhận xét, đánh giá** | Ưu tiên che các từ có chữ số hoặc độ dài lớn (`key=lambda item: (any(char.isdigit() for char in item), len(item))`) giúp chọn đúng thuật ngữ/tham số quan trọng làm chỗ trống thay vì che các từ nối vô nghĩa. |
| **Nội dung được sử dụng** | `_STOPWORDS`, `_fallback_fill_questions`, `_fallback_mcq` và nhánh bù cảnh báo trong `review_quiz.py` (dòng 23–27, 98–178, 375–396). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Dùng `used_keys` chung ngay trong cả vòng fallback để tuyệt đối không tạo ra hai câu dự phòng giống hệt nhau. |
| **Cách kiểm chứng** | Kiểm tra với tài liệu ngắn yêu cầu `total_count=10` ở mục `AI-TV1-053`. |
| **Kết quả áp dụng** | Hoàn thiện toàn bộ `ai/tv1_parsing_quiz/review_quiz.py`. |

---

### AI-TV1-052 – Dùng GitHub Copilot sinh test sinh câu ôn tập 60/40 và loại câu đầu vào

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-052` |
| **Thời gian** | 30/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test xác minh `generate_review_questions(sections, 5)` tạo đúng 3 trắc nghiệm + 2 điền khuyết, không trùng ID và không lặp câu chẩn đoán đã lưu. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_review_quiz_generation.py`, sinh test `test_review_quiz_excludes_saved_diagnostic_mcq_and_generates_unique_rounds(monkeypatch)`: monkeypatch `provider_for` trả `None` và `generate_diagnostic_quiz` trả câu hỏi mới, kiểm tra `len(questions) == 5`, 5 ID duy nhất, không câu nào trùng `sections[0]['quizzes'][0]['question']`, đúng 3 `multiple_choice` + 2 `fill_blank`, và mỗi câu `fill_blank` có đúng 1 `____`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test hoàn chỉnh tại dòng 4–64 của `frontend/tests/test_review_quiz_generation.py`. |
| **Nhận xét, đánh giá** | Test bao phủ chính xác cả tỷ lệ 60/40 lẫn ràng buộc không lặp câu đầu vào và số chỗ trống `____`. |
| **Nội dung được sử dụng** | Hàm `test_review_quiz_excludes_saved_diagnostic_mcq_and_generates_unique_rounds` trong `test_review_quiz_generation.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đưa đầy đủ `content` tiếng Việt nhiều câu và 4 `key_points` vào dữ liệu mẫu để nhánh điền khuyết fallback chạy mượt khi `provider_for` là `None`. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_review_quiz_generation.py::test_review_quiz_excludes_saved_diagnostic_mcq_and_generates_unique_rounds -v`. |
| **Kết quả áp dụng** | Test PASS. |

---

### AI-TV1-053 – Dùng GitHub Copilot sinh test lọc trùng fallback giữa các vòng ôn

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-053` |
| **Thời gian** | 30/11/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test kiểm chứng khi yêu cầu số câu lớn (`total_count=10`) trên tài liệu ngắn và LLM trả rỗng, câu hỏi dự phòng vẫn không bị trùng lặp và trả đúng cảnh báo. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_review_quiz_generation.py`, sinh test `test_fallback_questions_are_filtered_across_rounds(monkeypatch)`: giả lập `generate_diagnostic_quiz` trả `{'quiz': []}`, gọi `generate_review_questions(sections, 10)` với `sections[0]['quiz']` cũ, khẳng định tập ID và tập nội dung `_normalize_question(...)` không có phần tử trùng, câu chẩn đoán cũ bị loại bỏ, và `questions.warning == 'Tài liệu không đủ nội dung để tạo thêm câu khác nhau'`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh test tại dòng 67–106 của `frontend/tests/test_review_quiz_generation.py`. |
| **Nhận xét, đánh giá** | Kiểm tra tốt trường hợp `sections[0]["quiz"]` dạng dict đơn (legacy) bên cạnh `quizzes` dạng list ở test trước. |
| **Nội dung được sử dụng** | Hàm `test_fallback_questions_are_filtered_across_rounds` trong `test_review_quiz_generation.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Giữ 6 `key_points` phân biệt để quan sát rõ việc lọc trùng giữa các vòng khi tài liệu vẫn thiếu đủ 10 câu. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_review_quiz_generation.py -v`. |
| **Kết quả áp dụng** | 2/2 test case trong `test_review_quiz_generation.py` PASS. |

---

### AI-TV1-054 – Nâng cấp `llm_client.py` hỗ trợ `ContextVar` runtime provider và `provider_for`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-054` |
| **Thời gian** | 01/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Cho phép nút chọn nhà cung cấp AI trên giao diện (`Gemini Free` / `OpenAI`) đổi provider theo từng phiên/luồng mà không sửa biến môi trường toàn cục, đồng thời hỗ trợ cấu hình riêng `LLM_PROVIDER_AI1` / `LLM_PROVIDER_AI2`. |
| **Prompt đầy đủ** | "Nâng cấp `ai/llm_client.py` dùng `contextvars.ContextVar('llm_runtime_provider', default=None)`: viết `set_runtime_provider(provider)` chỉ nhận `None, 'gemini', 'openai', 'mock'` (sai thì raise `ValueError`), cập nhật `_provider()` ưu tiên `_RUNTIME_PROVIDER.get()`, và viết `provider_for(module)` chỉ nhận `'ai1'` hoặc `'ai2'` theo thứ tự: runtime provider -> `LLM_PROVIDER_{MODULE}` -> `None`." |
| **Phản hồi đầy đủ** | Claude cài đặt `_RUNTIME_PROVIDER`, `set_runtime_provider`, `_provider` và `provider_for` tại dòng 34–57 của `ai/llm_client.py`. |
| **Nhận xét, đánh giá** | Dùng `ContextVar` vừa an toàn cho đa luồng/async của FastAPI, vừa giúp toàn bộ các module của TV1 chỉ cần gọi `provider_for("ai1")` là tự đồng bộ theo lựa chọn trên UI. |
| **Nội dung được sử dụng** | Toàn bộ phần quản lý runtime provider và override theo module trong `ai/llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ hoàn toàn thao tác ghi trực tiếp `os.environ["LLM_PROVIDER"] = ...` khi người dùng chuyển provider trên giao diện. |
| **Cách kiểm chứng** | Kiểm tra ưu tiên ghi đè giữa `set_runtime_provider` và biến môi trường `LLM_PROVIDER_AI1`. |
| **Kết quả áp dụng** | Tích hợp vào `ai/llm_client.py` và tất cả các hàm gọi LLM của TV1. |

---

### AI-TV1-055 – Hỗ trợ OpenAI Responses API cho `gpt-6*` trong `_call_openai`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-055` |
| **Thời gian** | 01/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Cập nhật model OpenAI mặc định `OPENAI_MODEL = "gpt-6-luna"` và chuyển `_call_openai` sang dùng OpenAI Responses API (`client.responses.create`) với tham số `reasoning` phù hợp cho dòng `gpt-6*`. |
| **Prompt đầy đủ** | "Cập nhật `_call_openai(prompt, system, temperature, max_tokens)` trong `ai/llm_client.py`: đặt `OPENAI_MODEL = 'gpt-6-luna'`, đọc `OPENAI_MODEL` từ `.env`, tạo `input_items` (role `developer` cho `system`, `user` cho `prompt`), gọi `client.responses.create` với `max_output_tokens`, `store=False`; nếu `model.startswith('gpt-6')` thì truyền `reasoning={'effort': ...}` và bỏ `temperature`, ngược lại giữ `temperature`." |
| **Phản hồi đầy đủ** | Claude viết lại `_call_openai` theo chuẩn Responses API (`resp.output_text`), đọc `OPENAI_REASONING_EFFORT` (mặc định `"medium"`) và raise `RuntimeError` nếu kết quả trả về rỗng. |
| **Nhận xét, đánh giá** | Tách nhánh `gpt-6*` bỏ `temperature` và dùng `reasoning` đúng với API của model reasoning thế hệ mới, tránh lỗi HTTP 400 từ OpenAI. |
| **Nội dung được sử dụng** | Hàm `_call_openai` trong `ai/llm_client.py` (dòng 33, 236–276). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đặt `store=False` khi gọi Responses API để không lưu lại nội dung tài liệu học tập của sinh viên trên máy chủ OpenAI. |
| **Cách kiểm chứng** | Kiểm tra payload truyền cho `OpenAI().responses.create` bằng mock test ở mục `AI-TV1-062`. |
| **Kết quả áp dụng** | Hoàn thiện `_call_openai` trong `ai/llm_client.py`. |

---

### AI-TV1-056 – Cập nhật `_call_gemini` cho `gemini-3.8-flash`, `gemini-4-hydrogen` và xử lý `MAX_TOKENS`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-056` |
| **Thời gian** | 01/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Cập nhật model mặc định `GEMINI_MODEL = "gemini-3.8-flash"`, hỗ trợ `ThinkingConfig` cho `gemini-4-hydrogen` / `gemini-2.5*`, và tự tăng giới hạn token khi Gemini chạm `MAX_TOKENS` hoặc trả rỗng. |
| **Prompt đầy đủ** | "Cập nhật `_call_gemini` trong `ai/llm_client.py`: đặt `GEMINI_MODEL = 'gemini-3.8-flash'`; với `gemini-4-hydrogen` truyền `ThinkingConfig(thinking_level=...)` (`LOW/MEDIUM/HIGH/XHIGH`, mặc định `MEDIUM`) và bỏ `temperature`; với `gemini-2.5*` đặt `thinking_budget=0` kèm `temperature`; với `gemini-3.6`/`3.8`/`4` bỏ `temperature`. Viết `_gemini_response_truncated(resp)` kiểm tra `finish_reason` chứa `MAX_TOKENS` để tự thử lại với `max(max_tokens + 1024, max_tokens * 2)`." |
| **Phản hồi đầy đủ** | Claude cài đặt `_gemini_response_truncated` và logic cấu hình `GenerateContentConfig` + vòng retry tăng `max_output_tokens` trong `_call_gemini` (dòng 32, 136–233). |
| **Nhận xét, đánh giá** | Cơ chế tự tăng `max_output_tokens` khi `finish_reason == MAX_TOKENS` đặc biệt hữu ích khi sinh Knowledge Map cho tài liệu lớn mà cấu hình token mặc định chưa đủ. |
| **Nội dung được sử dụng** | `_gemini_response_truncated` và cấu hình theo dòng model trong `_call_gemini`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Kiểm tra `GEMINI_THINKING_LEVEL` hợp lệ trong `{LOW, MEDIUM, HIGH, XHIGH}`, nếu sai giá trị thì ghi cảnh báo và fallback về `"MEDIUM"`. |
| **Cách kiểm chứng** | Kiểm chứng cấu hình cho `gemini-3.8-flash`, `gemini-4-hydrogen`, `gemini-2.5-flash` và `gemini-3.1-flash-lite` qua `test_llm_client.py`. |
| **Kết quả áp dụng** | Hoàn thiện `_call_gemini` trong `ai/llm_client.py`. |

---

### AI-TV1-057 – Tự động phục hồi khi model từ chối tham số (`_unsupported_parameter`, `_status_code`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-057` |
| **Thời gian** | 02/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Xử lý trường hợp người dùng tự đổi `GEMINI_MODEL` hoặc `OPENAI_MODEL` trong `.env` sang một model ID khác không hỗ trợ `temperature` hoặc `thinking_config`. |
| **Prompt đầy đủ** | "Trong `ai/llm_client.py`, viết `_status_code(error)` ưu tiên lấy số nguyên từ `status_code` rồi mới tới `code` (tránh crash khi `code` là chuỗi chữ như `'invalid_api_key'`); viết `_is_gemini_invalid_argument(error)` nhận diện lỗi 400 `INVALID_ARGUMENT` để thử lại chỉ với `system_instruction` và `max_output_tokens`; viết `_unsupported_parameter(error)` bóc tên tham số bị từ chối bằng regex để tự loại tham số đó và thử lại." |
| **Phản hồi đầy đủ** | Claude viết `_status_code`, `_is_gemini_invalid_argument` và `_unsupported_parameter` dùng 3 mẫu regex trích tên tham số, tích hợp vào khối `except` của `_call_gemini` và `_call_openai`. |
| **Nhận xét, đánh giá** | Nhờ bóc tham số bị từ chối dựa trên thông báo lỗi thay vì hard-code danh sách toàn bộ tên model trên thị trường, `llm_client` vẫn chạy ổn khi người dùng cấu hình model mới. |
| **Nội dung được sử dụng** | `_status_code`, `_is_gemini_invalid_argument`, `_unsupported_parameter` và nhánh retry bỏ tham số trong `ai/llm_client.py` (dòng 95–133, 183–218, 263–272). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Nếu tham số bị từ chối không nằm trong nhóm tham số cấu hình tùy chọn (`thinking_config`, `thinking_budget`, `temperature`, `reasoning`), lập tức `raise` lại lỗi thay vì nuốt lỗi. |
| **Cách kiểm chứng** | Chạy test giả lập lỗi `Unsupported parameter` và `400 INVALID_ARGUMENT` trong `test_llm_client.py`. |
| **Kết quả áp dụng** | Tăng độ bền khi cấu hình model tùy chỉnh trong `.env`. |

---

### AI-TV1-058 – Bảo mật log trong `ask_llm` và `ask_json` tránh lộ dữ liệu nhạy cảm

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-058` |
| **Thời gian** | 02/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Ngăn nguy cơ rò rỉ API key, token hoặc nội dung nhạy cảm từ thông báo lỗi của nhà cung cấp hoặc chuỗi phản hồi AI lỗi ra file log. |
| **Prompt đầy đủ** | "Rà soát toàn bộ câu lệnh `log.warning` và `log.info` trong `ai/llm_client.py`: bảo đảm khi provider ném lỗi ở `ask_llm` chỉ log tên lớp lỗi (`type(error).__name__`) và mã HTTP (`_status_code(error)`), tuyệt đối không log `str(error)`; khi `ask_json` parse lỗi chỉ log độ dài nội dung (`len(response)` ký tự), không log nội dung phản hồi." |
| **Phản hồi đầy đủ** | Claude cập nhật log trong `ask_llm` (dòng 308–314) chỉ xuất `type(error).__name__` và `[HTTP {status}]`, và `ask_json` (dòng 365) chỉ xuất `"Không parse được JSON từ LLM (độ dài nội dung: %d ký tự)."` |
| **Nhận xét, đánh giá** | Chuẩn thực hành bảo mật tốt: ngay cả khi SDK nhúng một phần API key hoặc prompt vào thông báo exception, log hệ thống vẫn sạch sẽ. |
| **Nội dung được sử dụng** | Chuẩn ghi log an toàn trong `ask_llm` và `ask_json` (`ai/llm_client.py`). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đồng bộ cách log tương tự (chỉ in độ dài ký tự / tên exception) tại `knowledge_map.py`, `quiz_generator.py` và `draft_scanner.py`. |
| **Cách kiểm chứng** | Kiểm tra với chuỗi bí mật giả lập `"sensitive-sentinel"` và `"key-secret-sentinel"` không xuất hiện trong `caplog.text`. |
| **Kết quả áp dụng** | Khóa chặt rò rỉ thông tin nhạy cảm qua log trên toàn phân hệ AI1. |

---

### AI-TV1-059 – Viết công cụ chẩn đoán API thực tế `scripts/check_llm.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-059` |
| **Thời gian** | 02/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Tạo script dòng lệnh giúp nhóm tự kiểm tra nhanh API key Gemini/OpenAI trong `.env` có hoạt động đúng ở 3 bài test: text ngắn, JSON ngắn và JSON dài 40 mục. |
| **Prompt đầy đủ** | "Viết script `scripts/check_llm.py` đặt `LLM_AUTO_FALLBACK = 'false'` trước khi import `ai.llm_client` để lỗi không bị fallback che mất. Với mỗi provider (`gemini`, `openai`), kiểm tra API key có được cấu hình chưa, đo thời gian (ms) qua `time.perf_counter()` và bắt log logger `llm_client` để phân loại nguyên nhân ngắn gọn (`401`, `403`, `404`, `429`, `400`, hoặc JSON sai định dạng)." |
| **Phản hồi đầy đủ** | Claude tạo `scripts/check_llm.py` gồm `_configured_key`, `_measure`, `_short_cause` và `_run_provider` kiểm tra lần lượt `ask_llm`, `ask_json` ngắn và `ask_json` 40 mục (`max_tokens=4000`). |
| **Nhận xét, đánh giá** | Rất tiện khi thành viên mới cài đặt `.env` hoặc khi bảo vệ trước giảng viên muốn kiểm tra nhanh trạng thái credit/quota của từng API key. |
| **Nội dung được sử dụng** | Toàn bộ file `scripts/check_llm.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bật `sys.stdout.reconfigure(encoding="utf-8")` ở đầu file để không lỗi hiển thị tiếng Việt trên terminal Windows. |
| **Cách kiểm chứng** | Kiểm tra `py_compile` và chạy thử nhánh bỏ qua khi chưa cấu hình API key trong `.env`. |
| **Kết quả áp dụng** | Hoàn thiện công cụ kiểm tra kết nối LLM thực tế `scripts/check_llm.py`. |

---

### AI-TV1-060 – Soạn thảo Mục 3 Sản phẩm 2 (Báo cáo 2): Phương pháp Parsing, Quiz & Draft Scanner

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-060` |
| **Thời gian** | 03/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Hoàn thành phần viết của TV1 trong Sản phẩm 2 (Báo cáo sản phẩm + Mã nguồn): mô tả kiến trúc kỹ thuật, thuật toán/prompt và cơ chế xử lý lỗi của phân hệ AI1 đúng như code thực tế. |
| **Prompt đầy đủ** | "Với vai trò TV1 viết Mục 3 cho Báo cáo 2 (Sản phẩm 2): dựa đúng trên mã nguồn `file_reader.py`, `knowledge_map.py`, `quiz_generator.py`, `draft_scanner.py`, `roadmap.py`, `section_translator.py`, `review_quiz.py` và `llm_client.py`, hãy hệ thống hóa quy trình xử lý, quy tắc tính phút (1.5/3/5 phút/trang cho lý thuyết; 30/60/120 phút cho yêu cầu bài tập), cơ chế fallback an toàn và lọc trùng câu hỏi ôn tập." |
| **Phản hồi đầy đủ** | Claude hệ thống hóa toàn bộ 3 lõi kỹ thuật của TV1 kèm sơ đồ luồng `read_document` -> `build_roadmap` -> `core/adapters`, bảng quy đổi thời lượng và cơ chế lọc trùng NFC + `ThreadPoolExecutor` cho `review_quiz.py`. |
| **Nhận xét, đánh giá** | Tài liệu khớp chính xác từng tên hàm, hằng số (`WORDS_PER_PAGE = 400`, `MAX_CHUNK_LENGTH = 3000`, `REVIEW_QUESTIONS_PER_DAY = 5`) đang chạy trong repo. |
| **Nội dung được sử dụng** | Toàn bộ nội dung kỹ thuật Mục 3 của TV1 cho Báo cáo 2. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Loại bỏ các mô tả cũ trước khi nâng cấp `roadmap.py` và bổ sung phần giải thích lớp `llm_client.py` dùng chung. |
| **Cách kiểm chứng** | Đối chiếu chéo từng đoạn mô tả với mã nguồn thực tế trong `ai/tv1_parsing_quiz/` và `ai/llm_client.py`. |
| **Kết quả áp dụng** | Hoàn thiện phần đóng góp của TV1 trong Sản phẩm 2 – Báo cáo sản phẩm. |

---

### AI-TV1-061 – Dùng GitHub Copilot sinh 8 test đầu `test_llm_client.py` (cấu hình & bảo mật log)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-061` |
| **Thời gian** | 03/12/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test cho các hàm cấu hình provider, `call_llm_json` và kiểm chứng bảo mật log trong `frontend/tests/test_llm_client.py`. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_llm_client.py`, sinh 8 hàm test đầu tiên: `test_model_defaults`, `test_default_provider_is_gemini`, `test_runtime_provider_overrides_global_and_module_provider`, `test_status_code_uses_http_status_when_provider_code_is_text`, `test_provider_for_returns_only_configured_module_overrides`, `test_call_llm_json_preserves_defaults_and_passes_optional_parameters`, `test_ask_json_logs_only_response_length_on_parse_failures`, `test_provider_errors_do_not_log_error_contents`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh 8 hàm test tại dòng 11–93 của `frontend/tests/test_llm_client.py` sử dụng `monkeypatch` và `caplog` (logger `"llm_client"`). |
| **Nhận xét, đánh giá** | Copilot viết rất chuẩn các assertion kiểm tra chuỗi bí mật `secret not in caplog.text` và `"not json" not in caplog.text`. |
| **Nội dung được sử dụng** | 8 hàm test đầu của `frontend/tests/test_llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung `try...finally: llm_client.set_runtime_provider(None)` trong test runtime provider để tránh rò trạng thái `ContextVar` sang các test sau. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_llm_client.py -k "defaults or default_provider or runtime_provider or status_code or provider_for or call_llm_json or ask_json or provider_errors" -v`. |
| **Kết quả áp dụng** | 8/8 test case PASS. |

---

### AI-TV1-062 – Dùng GitHub Copilot sinh test giả lập OpenAI Responses API & Gemini retry

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-062` |
| **Thời gian** | 03/12/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test giả lập SDK `openai` và `google.genai` qua `sys.modules` để kiểm tra OpenAI Responses API, retry bỏ tham số không hỗ trợ và tăng `max_output_tokens` khi Gemini trả rỗng. |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_llm_client.py`, sinh 5 test giả lập `sys.modules['openai']` và `sys.modules['google.genai']`: `test_openai_uses_responses_api_for_gpt_6`, `test_openai_retries_without_unsupported_temperature`, `test_gemini_retries_without_unsupported_thinking_config`, `test_gemini_retries_with_a_larger_output_limit_when_empty`, `test_gemini_retries_invalid_argument_with_minimal_config`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh các lớp giả `OpenAI` và `FakeClient` ghi lại `calls.append(kwargs)`, giả lập lỗi ở lần gọi 1 (`len(calls) == 1`) và trả `"ok"` ở lần gọi 2. |
| **Nhận xét, đánh giá** | Rất hiệu quả khi kiểm tra đúng hành vi retry qua từng lần gọi mà không cần tạo kết nối mạng thật. |
| **Nội dung được sử dụng** | 5 hàm test giả lập SDK trong `frontend/tests/test_llm_client.py` (dòng 96–205, 299–331). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Trong `test_gemini_retries_invalid_argument_with_minimal_config`, kiểm tra thêm `secret not in caplog.text` ngay cả khi thông báo `400 INVALID_ARGUMENT` có đính kèm chuỗi bí mật. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_llm_client.py -k "openai or retries" -v`. |
| **Kết quả áp dụng** | 5/5 test case PASS. |

---

### AI-TV1-063 – Dùng GitHub Copilot sinh test cấu hình `ThinkingConfig` cho các dòng model Gemini

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-063` |
| **Thời gian** | 03/12/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Kiểm chứng chính xác bảng ánh xạ tham số `thinking_config` và `temperature` trên từng dòng model Gemini (`gemini-3.1-flash-lite`, `gemini-3.8-flash`, `gemini-4-hydrogen`). |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_llm_client.py`, sinh 3 test kiểm tra cấu hình gửi lên Gemini SDK: (1) `test_gemini_non_25_model_omits_thinking_config` cho `gemini-3.1-flash-lite`, (2) `test_gemini_38_flash_omits_sampling_parameters` xác nhận bỏ cả `thinking_config` và `temperature`, (3) `test_gemini_hydrogen_uses_medium_thinking_and_omits_temperature` xác nhận dùng `{'thinking_level': 'MEDIUM'}`." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh 3 hàm test tại dòng 208–296 của `frontend/tests/test_llm_client.py`. |
| **Nhận xét, đánh giá** | Giúp khóa cứng hành vi cấu hình của từng model trong `llm_client.py`, tránh sửa nhầm làm hỏng model mặc định `gemini-3.8-flash`. |
| **Nội dung được sử dụng** | 3 hàm test cấu hình model Gemini trong `frontend/tests/test_llm_client.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Xóa biến môi trường `GEMINI_THINKING_LEVEL` bằng `monkeypatch.delenv(..., raising=False)` trong test `gemini-4-hydrogen` để kiểm chứng đúng giá trị mặc định `MEDIUM`. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_llm_client.py -v`. |
| **Kết quả áp dụng** | Toàn bộ 19/19 test case trong `test_llm_client.py` PASS. |

---

### AI-TV1-064 – Kết nối AI1 vào `core/pipeline.py` (`parse_document`, `parse_text`, `scan_draft`)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-064` |
| **Thời gian** | 04/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Kết nối trơn tru các hàm AI1 của TV1 vào tầng điều phối chung `core/pipeline.py` phục vụ cả lời gọi trực tiếp từ Frontend (`frontend/gateway.py`) lẫn HTTP endpoint của Backend (`backend/app/routes/parse.py`). |
| **Prompt đầy đủ** | "Rà soát các hàm `parse_document(path)`, `parse_text(title, text)` và `scan_draft(assignment_text, draft_text)` trong `core/pipeline.py`: bảo đảm `parse_document` hỗ trợ đọc thêm `.csv`, `.py`, `.json` qua `document_from_text`, bắt `DocumentReadError` trả `{'error': str(error)}`, và `scan_draft` trả `error` rõ ràng nếu `sections` rỗng." |
| **Phản hồi đầy đủ** | Claude rà soát và hoàn thiện `core/pipeline.py` (dòng 9–48): phân luồng đọc `.csv/.py/.json` bằng `Path(path).read_text(encoding="utf-8-sig")` -> `document_from_text`, các định dạng tài liệu qua `read_document`, và gọi `build_roadmap` / `build_draft_plan`. |
| **Nhận xét, đánh giá** | Việc rẽ nhánh đọc `.csv/.py/.json` tại `parse_document` giúp mở rộng hỗ trợ mã nguồn/dữ liệu khi sinh viên học môn lập trình mà không cần sửa `SUPPORTED_EXTS` của `file_reader.py`. |
| **Nội dung được sử dụng** | Các hàm `parse_document`, `parse_text`, `scan_draft` trong `core/pipeline.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không để ngoại lệ thô lọt ra khỏi `core/pipeline.py`; mọi lỗi đều chuẩn hóa về dict `{"error": "..."}` để UI/API hiển thị thống nhất. |
| **Cách kiểm chứng** | Chạy thử `parse_text` và `scan_draft` qua `core/pipeline.py`. |
| **Kết quả áp dụng** | Thông suốt luồng gọi AI1 từ cả `frontend/gateway.py` và `backend/app/routes/parse.py`. |

---

### AI-TV1-065 – Đồng bộ chuyển đổi dữ liệu AI1 sang Backend schema qua `core/adapters.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-065` |
| **Thời gian** | 04/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Giữ ổn định định dạng dữ liệu chuẩn của AI1 đồng thời tương thích hoàn toàn với các Pydantic schema cũ của Backend (TV3) như `DocumentSection` và `QuizItem`. |
| **Prompt đầy đủ** | "Kiểm tra `core/adapters.py` chuyển đổi đầu ra AI1 sang schema legacy của Backend: `difficulty_to_display` (`EASY/MEDIUM/HARD` <-> `Dễ/Trung bình/Khó`), `to_backend_sections` (bỏ qua section đã `deducted`/`passed`, tính `page_count` từ chuỗi `pages` như `'2-4' -> 3`), `to_backend_quiz_items` (đổi `options` dict + `correct_answer` chữ cái sang mảng text + nội dung đáp án) và `normalize_quiz`." |
| **Phản hồi đầy đủ** | Claude rà soát toàn bộ `core/adapters.py` (dòng 28–145), xác nhận cách chuyển đổi hai chiều cho độ khó, cách tính `abs(bounds[-1] - bounds[0]) + 1` cho `page_count`, và loại bỏ tiền tố `"A. "` / `"B) "` khi chuẩn hóa quiz cũ. |
| **Nhận xét, đánh giá** | Nhờ lớp adapter này, TV1 không phải sửa đổi schema chuẩn đã chốt, còn TV3 giữ nguyên được chữ ký các endpoint legacy trong `backend/app/routes/`. |
| **Nội dung được sử dụng** | Các hàm chuyển đổi dữ liệu AI1 trong `core/adapters.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Hỗ trợ đọc linh hoạt các tên khóa `minutes`, `duration`, `estimated_minutes` và `passed`, `deducted` để tránh lệch tên giữa các phiên bản. |
| **Cách kiểm chứng** | Kiểm tra chuyển đổi dữ liệu qua test `test_adapters_map_difficulty_and_legacy_backend_shape`. |
| **Kết quả áp dụng** | Khắc phục hoàn toàn sai lệch định dạng dữ liệu (C04, C05 trong `docs/integration_report.md`). |

---

### AI-TV1-066 – Dùng GitHub Copilot sinh test hợp đồng liên tầng trong `test_pipeline.py`

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-066` |
| **Thời gian** | 05/12/2026 |
| **Công cụ AI** | GitHub Copilot |
| **Mục đích** | Sinh unit test kiểm chứng toàn bộ hợp đồng dữ liệu liên tầng từ TV1 (`parse_text`) sang Feasibility/Schedule (`core`), AI2 (`ask_assistant`, `checkout`) và Backend FastAPI (`test_adapters`, `test_backend_routes`). |
| **Prompt đầy đủ** | "Trong `frontend/tests/test_pipeline.py`, sinh 3 test kiểm chứng hợp đồng liên tầng: (1) `test_core_pipeline_and_frontend_data_contracts` chạy thông từ `parse_text` -> `calculate_feasibility` -> `build_schedule` -> `ask_assistant` -> `checkout_generate`/`checkout_grade`; (2) `test_adapters_map_difficulty_and_legacy_backend_shape`; (3) `test_backend_routes_register_without_creating_mongo_client` xác nhận `/api/v1/parse/text` và `/api/v1/parse/document` đăng ký mà không khởi tạo MongoDB." |
| **Phản hồi đầy đủ** | GitHub Copilot sinh 3 hàm test tại dòng 164–255 và 278–289 của `frontend/tests/test_pipeline.py`. |
| **Nhận xét, đánh giá** | Test hợp đồng liên tầng bắt rất nhạy nếu một bên đổi tên trường trong `sections` hay đổi đường dẫn API parse. |
| **Nội dung được sử dụng** | 3 test liên tầng trong `frontend/tests/test_pipeline.py`. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Dùng `monkeypatch` tại 3 ranh giới LLM (`roadmap`, `rag_assistant`, `checkout_verifier`) để chạy hoàn toàn offline trong vài chục mili-giây. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python -m pytest frontend/tests/test_pipeline.py -v`. |
| **Kết quả áp dụng** | 11/11 test case trong `test_pipeline.py` PASS. |

---

### AI-TV1-067 – Kiểm thử chéo Tuần 4: Nhánh A trên tài liệu `C3_2.pdf` và trạng thái Mới / Học tiếp

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-067` |
| **Thời gian** | 05/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thực hiện hoạt động kiểm thử chéo Tuần 4 của TV1 cho Nhánh A (Học lý thuyết): kiểm tra đọc slide `C3_2.pdf`, ánh xạ cấu trúc chặng, độ khó, số phút và khấu trừ quiz đầu vào khi nối sang Feasibility Gate. |
| **Prompt đầy đủ** | "Lập bảng kiểm thử chéo Tuần 4 cho các kịch bản thuộc Nhánh A của TV1: (1) Trạng thái Mới 0% trên tài liệu `C3_2.pdf` (111 trang); (2) Trạng thái Học tiếp / Học lại khi sinh viên trả lời đúng một phần câu quiz chẩn đoán (`passed=True`); đối chiếu tổng phút còn lại đưa sang cổng Feasibility Gate." |
| **Phản hồi đầy đủ** | Claude liệt kê các điểm kiểm tra đầu vào/đầu ra: kiểm chứng `read_document("data/theory_docs/C3_2.pdf")` trích đủ `111 trang, 8955 từ`, xác minh các chặng có `passed=True` bị loại khỏi `remaining_required_minutes` trong `calculate_feasibility` và `to_backend_sections` nhưng vẫn giữ lại cho RAG/ôn tập. |
| **Nhận xét, đánh giá** | Xác nhận logic khấu trừ chặng từ Quiz chẩn đoán của TV1 khớp chính xác với công thức tính $T_{min}$ của TV3 và giao diện của TV4. |
| **Nội dung được sử dụng** | Bộ tiêu chí kiểm thử chéo Nhánh A cho TV1 trong Tuần 4. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Bổ sung kiểm tra dữ liệu thực tế bằng `scripts/try_file_reader.py` song song với unit test giả lập. |
| **Cách kiểm chứng** | Chạy `.venv/bin/python scripts/try_file_reader.py data/theory_docs/C3_2.pdf` và kiểm tra luồng `parse_text` -> `calculate_feasibility`. |
| **Kết quả áp dụng** | Đạt yêu cầu kiểm thử chéo Nhánh A của TV1 (`C3_2.pdf`: `111 trang, 8955 từ`). |

---

### AI-TV1-068 – Kiểm thử chéo Tuần 4: Nhánh B (Draft Scanner & khấu trừ yêu cầu bản nháp)

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-068` |
| **Thời gian** | 06/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Thực hiện kiểm thử chéo Tuần 4 của TV1 cho Nhánh B (Chạy deadline bài tập lớn): kiểm chứng `scan_draft` đánh dấu `passed=True` cho yêu cầu đã làm trong bản nháp và xử lý an toàn khi thiếu đề bài hoặc AI trả rỗng. |
| **Prompt đầy đủ** | "Kiểm tra các kịch bản biên của Nhánh B (`draft_scanner.py` + `roadmap.build_draft_plan` + `core/pipeline.scan_draft`): (1) Đề bài trống -> trả thông báo lỗi tiếng Việt; (2) Bản nháp đã hoàn thành `REQ_01` (`is_completed=True`) -> chuyển thành `passed=True` để trừ phút khỏi kế hoạch; (3) AI trả `draft_analysis: []` -> `source == 'fallback'`, `sections == []` không sinh dòng giả." |
| **Phản hồi đầy đủ** | Claude đối chiếu 3 kịch bản qua `core/pipeline.scan_draft` và `roadmap.build_draft_plan`, xác nhận từng điều kiện kiểm tra và thông báo lỗi trả về. |
| **Nhận xét, đánh giá** | Đảm bảo Nhánh B không bị cộng nhầm thời gian của phần việc sinh viên đã hoàn thành trong bản nháp, đồng thời không tạo yêu cầu ảo khi phân tích thất bại. |
| **Nội dung được sử dụng** | Bộ tiêu chí kiểm thử chéo Nhánh B cho TV1 trong Tuần 4. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Giữ nguyên rào chắn kiểm tra `if not str(assignment_text or "").strip()` ở `core/pipeline.scan_draft` trước khi gọi LLM để tiết kiệm chi phí API. |
| **Cách kiểm chứng** | Kiểm tra qua `test_draft_plan_maps_completed_requirements_without_fake_rows` và lời gọi `core/pipeline.scan_draft`. |
| **Kết quả áp dụng** | Đạt yêu cầu kiểm thử chéo Nhánh B của TV1. |

---

### AI-TV1-069 – Chạy toàn bộ 37 unit test AI1 (`pytest`) xác nhận không hồi quy

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-069` |
| **Thời gian** | 06/12/2026 |
| **Công cụ AI** | GitHub Copilot & Claude |
| **Mục đích** | Tổng hợp và chạy thực nghiệm toàn bộ các bộ unit test do GitHub Copilot sinh và nhóm rà soát cho phần việc AI1 trước khi đóng gói bàn giao. |
| **Prompt đầy đủ** | "Tổng hợp danh sách đầy đủ các file test trong `frontend/tests/` bao phủ toàn bộ mã nguồn thuộc phạm vi AI1 (`test_llm_client.py`, `test_pipeline.py`, `test_reader_translation.py`, `test_review_quiz_generation.py`, `test_vietnamese_prompt_rules.py`, test chuẩn hóa tiêu đề) và chạy `pytest` xác nhận 100% test case đạt." |
| **Phản hồi đầy đủ** | Kết quả thực thi trực tiếp: `test_llm_client.py` (19 test), `test_pipeline.py` (11 test), `test_reader_translation.py` (3 test), `test_review_quiz_generation.py` (2 test), `test_vietnamese_prompt_rules.py` (1 test), `test_title_case_normalization_preserves_acronyms_and_proper_nouns` (1 test) -> tổng 37 test case đều PASS trong `0.21s`. |
| **Nhận xét, đánh giá** | Toàn bộ chức năng lõi của TV1 (gọi LLM, đọc/chuẩn hóa tài liệu, Knowledge Map, Quiz chẩn đoán, Draft Scanner, dịch đoạn, ôn tập 60/40, quy tắc tiếng Việt và adapter) đều có test tự động bảo vệ hồi quy. |
| **Nội dung được sử dụng** | Kết quả chạy thực tế 37 test case làm bằng chứng kiểm chứng mã nguồn TV1. |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Không suy rộng kết quả test dùng `monkeypatch` thành chứng minh kết nối mạng API thực tế (phần API thực tế kiểm chứng riêng qua `scripts/check_llm.py` khi cấu hình `.env`). |
| **Cách kiểm chứng** | Chạy lệnh: `.venv/bin/python -m pytest frontend/tests/test_llm_client.py frontend/tests/test_pipeline.py frontend/tests/test_reader_translation.py frontend/tests/test_review_quiz_generation.py frontend/tests/test_vietnamese_prompt_rules.py frontend/tests/test_schedule_logic.py::test_title_case_normalization_preserves_acronyms_and_proper_nouns -v`. |
| **Kết quả áp dụng** | `37 passed in 0.21s` – toàn bộ 37 test case đạt PASS. |

---

### AI-TV1-070 – Chạy kiểm tra tích hợp offline và chốt hồ sơ Nhật ký AI của TV1

| Trường thông tin | Nội dung |
|---|---|
| **Mã tương tác** | `AI-TV1-070` |
| **Thời gian** | 07/12/2026 |
| **Công cụ AI** | Claude |
| **Mục đích** | Chạy kịch bản kiểm tra tích hợp cuối cùng (`scripts/check_integration.py`) xác nhận không có lỗi biên dịch, thiếu thư viện hay đứt gãy luồng dữ liệu từ AI1 sang các tầng khác, và rà soát hoàn thiện Sản phẩm 3 (Nhật ký sử dụng AI của TV1 đủ 11 trường chuẩn). |
| **Prompt đầy đủ** | "Kiểm tra lại toàn bộ điều kiện bàn giao của module AI1 trước khi nộp: biên dịch toàn bộ file Python, import các module, đối chiếu phụ thuộc trong `requirements.txt`, chạy luồng end-to-end offline (`parse_text -> feasibility -> schedule -> assistant -> checkout -> system state`) và rà soát toàn bộ 70 mã tương tác của TV1 bảo đảm đủ 11 trường thông tin theo quy định của nhóm." |
| **Phản hồi đầy đủ** | Bộ kiểm tra `scripts/check_integration.py` xác nhận 4 hạng mục: `py_compile`, `module imports`, `AST requirements` và `offline end-to-end` đều đạt PASS; rà soát đủ 70 mã tương tác `AI-TV1-001` đến `AI-TV1-070` khớp chính xác với mã nguồn và phân công nhiệm vụ của TV1. |
| **Nhận xét, đánh giá** | Toàn bộ mã nguồn AI1 (`ai/llm_client.py` và 7 file trong `ai/tv1_parsing_quiz/`) đã đồng bộ chuẩn hóa, có cơ chế fallback an toàn, không xung đột import hay schema với TV2, TV3 và TV4. |
| **Nội dung được sử dụng** | Kết quả kiểm tra tích hợp offline và bộ hồ sơ 70 mục nhật ký AI của TV1 (Hoàng Phương Trang – 25023537). |
| **Nội dung chỉnh sửa hoặc loại bỏ** | Đối chiếu lại toàn bộ tên file, tên hàm, mã tương tác (`AI-TV1-001` – `AI-TV1-070`) và số liệu kiểm chứng khớp 100% với mã nguồn hiện hành tại thời điểm bàn giao. |
| **Cách kiểm chứng** | Chạy lệnh: `.venv/bin/python scripts/check_integration.py`. |
| **Kết quả áp dụng** | PASS toàn bộ 4 hạng mục (`83 files compiled`, `55 modules imported`, `13 third-party imports covered`, `offline end-to-end` PASS) và hoàn thiện file `docs/ai_usage_log/AI-TV1.md`. |
