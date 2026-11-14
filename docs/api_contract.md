# API contract

The Streamlit app calls `frontend.gateway` in-process by default. Setting `BACKEND_URL` (for example `http://localhost:8000`) switches gateway operations to the HTTP endpoints below. JSON uses UTF-8; no route accepts or returns API keys.

## Document parsing

`POST /api/v1/parse/text`

```json
{"title": "Lecture notes", "text": "Document text"}
```

Returns the normalized AI1 roadmap object: `document_title`, `filename`, `page_count`, `pages_estimated`, `word_count`, `sections`, and `source`. Each section uses canonical difficulty (`EASY`, `MEDIUM`, `HARD`) and includes `id`, `title`, `pages`, `minutes`, `passed`, `key_points`, `content`, and `quiz`. Service errors return `{"error": "..."}`.

`POST /api/v1/parse/document` accepts a multipart `file` upload and returns the same normalized roadmap object.

## Draft plan

`POST /api/v1/plan/draft`

```json
{"assignment_text": "Assignment requirements", "draft_text": "Optional existing draft"}
```

Returns the AI1 draft scan and planned sections, including an `error` field if parsing cannot complete.

## Assistant

`POST /api/v1/assistant/ask`

```json
{
  "question": "Công thức ... là gì?",
  "sections": [{"id": "SEC_01", "title": "Topic", "content": "...", "pages": "1-2"}],
  "assignment_text": null
}
```

Returns `answer`, `word_count`, `mode` (`lookup` or `guide`), `refused`, `reason`, `found`, `source_section`, `sources`, and `source_pages`. The assistant uses the AI2 guardrail and document context; it does not solve assignments.

## Schedule API (legacy schema)

- `POST /api/v1/schedule/validate-dates`: accepts `start_date` (`YYYY-MM-DD`), `deadline_at` (ISO datetime), and optional app-local `now`; validates the plan dates and returns the normalized start and end values. The shared app timezone is `Asia/Ho_Chi_Minh`.
- `POST /api/v1/schedule/build-plan`: accepts canonical sections, `target_tier`, `daily_minutes`, `start_date`, `deadline_at`, and optional prior schedule/review data. It returns the shared core schedule, with every learning/review/free task dated from the plan start.
- `POST /api/v1/schedule/check-feasibility`: accepts a `DocumentSection[]` JSON body plus query parameters `available_hours_per_day` and `days_left`; returns `is_tier_1_locked` and `warning_message`.
- `POST /api/v1/schedule/generate`: accepts a `DocumentSection[]` body and query parameter `days_left`; returns `DailySchedule[]`.
- `POST /api/v1/schedule/plan`: accepts a `DocumentSection[]` body plus query parameters `available_hours_per_day` and `days_left`; returns the legacy `ScheduleResponse`.
- `POST /api/v1/generate-schedule`: retained legacy mock/demo response. It is not the source of truth for live scheduling.

`DocumentSection` retains legacy field names: `section_name`, `page_count`, localized `difficulty` (`Dễ`, `Trung bình`, `Khó`), and `estimated_minutes`. It also accepts `deducted`, `content`, and `key_points`; deducted sections are excluded from new-learning tasks but remain available as review material. Shared core adapters translate canonical AI1 section fields. `QuizItem.options` is a list of option text and its `correct_answer` is answer text; AI1's keyed options and answer letter must pass through `to_backend_quiz_items`.

The canonical plan state persists both `start_date` and `end_date` (the existing deadline). SQLite migration fills missing starts from the earliest saved scheduled date, otherwise the account creation date, without rewriting the existing schedule or progress. A future start receives full daily-budget capacity for each date from start through deadline; a plan starting today uses the actual remaining time today. `NOT_STARTED` is derived from the shared core app clock and does not trigger overdue or streak loss.

The legacy scheduler now adapts the shared core plan builder and may return `study`, `review`, and `free` task types. Each task carries its scheduled date; review tasks include their persisted `review_questions` when supplied. This legacy endpoint does not itself persist plans.

## Review quizzes

`POST /api/v1/review/generate` creates a document-grounded pool once at plan creation. Persist the returned `questions` with the plan and reuse them after reload or re-planning; do not call generation just to render a saved plan.

```json
{
  "sections": [
    {
      "id": "SEC_01",
      "title": "Học máy",
      "pages": "1-3",
      "content": "Nội dung tài liệu...",
      "key_points": ["Ý chính trong tài liệu"]
    }
  ],
  "count": 12
}
```

The response contains `questions` and `automatic_fallback`. MCQs have `type: "multiple_choice"`, `options`, `correct_answer`, `explanation`, and a page/section `source`. Fill-in questions have `type: "fill_blank"`, one `____` blank, `accepted_answers`, `explanation`, and `source`. Automatic fallback masks terms in source sentences and is indicated by `automatic_fallback: true`.

`POST /api/v1/review/grade` grades one saved question without an LLM:

```json
{"question": {"type": "fill_blank", "accepted_answers": ["học máy"]}, "answer": " HỌC   MÁY "}
```

Returns `{"correct": true}` when the normalized answer matches an accepted variant.

## Checkout

`POST /api/v1/checkout`

```json
{"branch": "A", "stage": "generate", "payload": {"sections": [], "n": 3}}
```

`branch` is `A` or `B`; `stage` is `generate` or `grade`. `payload` contains the corresponding TV2 checkout arguments. The response includes `branch` and `stage` and either generated questions or grading fields (`score`, `passed`, `feedback`). Invalid branch/stage returns HTTP 400; service errors return HTTP 422.

## Mongo-backed endpoints

- `POST /quiz/start`, `POST /quiz/{session_id}/submit`
- `POST /chat/send`, `GET /chat/{session_id}`

These endpoints require a reachable MongoDB configured by `MONGO_URL` when called. Importing the API, calling `/`, schedule routes, parse, or assistant does not open a MongoDB connection. The standalone frontend persists its user state in SQLite.

The legacy chat request uses `user_id`, `message`, and optional `session_id`, and returns `reply`; it is separate from `/api/v1/assistant/ask`, which accepts document sections and returns the structured AI2 lookup result.
### POST `/api/v1/plan/quota-check`

Kiểm tra quỹ phút theo từng ngày cho các kế hoạch của một tài khoản. Backend
không lưu kế hoạch; client gửi danh sách kế hoạch hiện có và kế hoạch cần kiểm.
Phản hồi gồm `allowed`, thông báo ngày vượt mức và `max_quota`.
