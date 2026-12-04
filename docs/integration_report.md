# Integration conflict report

## Recovery point (captured before edits)

- `git stash create`: `445c3899b5fafbc1f03c701d5f7ca9c7921deeb6`
- `git status --short`:
  ```
   M .env.example
  A  Adaptive_Study_Flow.pdf
   M ai/llm_client.py
   M ai/tv1_parsing_quiz/draft_scanner.py
   M ai/tv1_parsing_quiz/knowledge_map.py
   M ai/tv1_parsing_quiz/quiz_generator.py
   M frontend/app.py
   M frontend/auth_db.py
   M frontend/requirements.txt
  A  run.md
  A  run.sh
  ?? .DS_Store
  ?? .streamlit/
  ?? ai/tv1_parsing_quiz/roadmap.py
  ?? ai/tv2_rag_checkout/_llm.py
  ?? core/
  ?? data/.DS_Store
  ?? frontend/checkout_logic.py
  ?? frontend/feasibility_logic.py
  ?? frontend/gateway.py
  ?? frontend/schedule_logic.py
  ?? frontend/tests/
  ?? scripts/check_llm.py
  ```
- Initial branch: `double-check`.

## Scan before fixes

- Conflict markers: none found in scanned Python, Markdown, TXT, JSON, or `.env.example` files.
- Baseline `py_compile`: 52 Python files compiled, no errors.
- Baseline `pytest`: 33 passed, 4 subtests passed.
- Baseline imports: 35/41 passed. `rag_assistant` failed on missing guardrail compatibility names; backend imports failed because `fastapi` and `motor` were not installed in the current environment.
- `docs/api_contract.md` and `docs/json_schema.json` exist but are empty.
- Root requirements omit backend runtime packages and Streamlit; frontend requirements do not declare the AI/document stack it imports.

## Conflicts and decisions

| ID | Group | Severity | Related files / parts | Description | Decision | Status |
|---|---|---|---|---|---|---|
| C01 | A. Imports | Blocks startup | `ai/tv2_rag_checkout/{guardrail,chunking,rag_assistant}.py`, `core/pipeline.py` / TV2, TV4 | Guardrail names/return fields and chunking's `strategy` parameter did not match `rag_assistant`; imports depended on a `core.pipeline` monkeypatch. | Added backward-compatible mode/prompt aliases and optional `strategy` in AI2's defining modules; removed the import-order shim. | Đã sửa |
| C02 | A. Imports | Blocks startup | `frontend/app.py` / TV4 | Streamlit launch path did not ensure repository root was importable. | Add repository root before project imports and use `frontend.auth_db` package import. | Đã sửa |
| C03 | A/D. Dependencies | Blocks startup | `requirements.txt`, `frontend/requirements.txt` / TV3, TV4 | Backend imports initially failed because FastAPI/Motor were absent; manifests did not cover all runtime imports or align Streamlit minimums. | Root requirements now declares backend, AI, document, test, and Streamlit packages; frontend requirements includes root manifest. Installed the declared dependencies for verification. | Đã sửa |
| C04 | B. Data formats | Data mismatch | `roadmap.py`, `core/adapters.py`, `backend/app/schemas.py`, `schedule_logic.py` / TV1, TV3, TV4 | Canonical AI1 fields/difficulty differed from localized legacy backend fields and frontend `duration`/`deducted`; AI2 needs section `content`. | Keep AI1 canonical; map page counts, difficulty and legacy fields in core adapters. AI1 roadmap content flows through to AI2. | Đã sửa |
| C05 | B. Quiz | Data mismatch | `quiz_generator.py`, `core/adapters.py`, `frontend/app.py` / TV1, TV3, TV4 | AI1 keyed options/letter answer differed from legacy option arrays/content answers; old UI data could crash when options were a list. | Added normalization for keyed and list-based quizzes, including content-to-letter answer mapping; legacy backend conversion emits answer text. | Đã sửa |
| C06 | B. State labels | Inconsistent behavior | `core/{adapters,feasibility}.py`, `frontend/checkout_logic.py`, `docs/json_schema.json` / TV3, TV4 | Tier IDs, branches, input states, matrix categories and section IDs were not fully canonical/documented; state builder replaced actual section IDs with positional IDs. | Documented wire enums and JSON schema, retained legacy tier aliases, mapped branch/input states, and preserved actual section IDs. | Đã sửa |
| C07 | C. Feasibility | Inconsistent behavior | `core/feasibility.py`, `backend/app/services/feasibility_scheduler.py`, frontend adapter / TV3, TV4 | Backend multiplied AI minutes by difficulty while frontend used the already-estimated minutes, risking double counting. | `core.feasibility` is the source of truth using AI1 minutes and minute budgets; backend keeps its existing request signature and adapts to it. This intentionally removes the old difficulty multiplier. | Đã sửa |
| C08 | C. Scheduling | Inconsistent behavior | `core/schedule_logic.py`, `backend/app/services/matrix_4x3.py`, frontend adapter / TV3, TV4 | Backend's fixed 25-minute blocks differed from sequential budget fitting and split behavior in frontend. | Moved the scheduler implementation to core and made backend adapt its result to existing Pydantic types. Legacy API preserves route/response shape; final partial tasks now use actual minutes rather than overstated 25-minute duration. | Đã sửa |
| C09 | C. Constants | Inconsistent behavior | `core/constants.py`, AI2 and frontend callers / TV2, TV4 | Word cap, Pomodoro duration, pass threshold, overdue grace period, and tier ratios had duplicated values; Pareto copy suggested 70% while scheduling used 65%. | Shared values now live in `core/constants.py`; callers import them and UI text says 65%. | Đã sửa |
| C10 | C. Text cleaning | Data mismatch | `file_reader.py`, `chunking.py`, `rag_assistant.py`, `roadmap.py` / TV1, TV2 | AI2 cleaning can remove repeated lines/page-like headings and alter text already normalized by AI1. | AI1's section content remains authoritative; RAG chunks section content with `clean=False`, avoiding a second destructive clean. Raw `doc_text` retains the AI2 cleaner. | Đã sửa |
| C11 | D. LLM configuration | Inconsistent behavior | `.env.example`, `llm_client.py`, TV1 callers, `_llm.py` / TV1, TV2 | TV1 defaults hard-coded Gemini and bypassed provider overrides; model IDs were silently defaulted in code. | Provider defaults resolve through the per-session UI selector, then AI1/global settings. Gemini API with free-tier-capable `gemini-3.8-flash` is the default; OpenAI `gpt-6-luna` remains available as an optional, separately billed provider. Model IDs are overridable through `.env`, and automatic fallback is disabled by default so configuration failures stay visible. Function parameter names/order remain unchanged. | Đã sửa |
| C12 | E. API routes | Incomplete contract | `backend/app/{main.py,routes/*}`, `docs/api_contract.md`, `docs/json_schema.json` / TV3, TV4 | Parse/assistant route modules and API/schema docs were empty; those routes were not registered. Schedule routes have distinct paths (no collision). A legacy generate-schedule endpoint remains mock data. | Implemented and registered parse-text and assistant endpoints; documented paths and payloads. Kept the legacy demo response for compatibility and explicitly marked it non-authoritative. | Đã sửa |
| C13 | D. Persistence | Inconsistent deployment | `backend/app/db/database.py`, quiz/chat routes, SQLite frontend / TV3, TV4 | Quiz/chat require MongoDB, while frontend uses SQLite; eager DB setup could block API startup. | Mongo client creation is lazy and legacy collection imports remain supported. Root, schedule, parse, and assistant routes import without a Mongo server; quiz/chat operations still require `MONGO_URL` and a reachable MongoDB. | Đã sửa |
| C14 | Verification | Blocks release confidence | `scripts/check_integration.py`, tests / TV1–TV4 | No offline check covered compilation, imports, AST requirements, and cross-layer data flow. | Added the checker; it monkeypatches both LLM boundaries, prints PASS/FAIL, and exits nonzero on failure. | Đã sửa |

## Files changed/created in this pass

- Configuration/docs: `.env.example`, `README.md`, `requirements.txt`, `frontend/requirements.txt`, `docs/api_contract.md`, `docs/json_schema.json`, this report.
- Shared core: `core/constants.py`, `core/feasibility.py`, `core/schedule_logic.py`, `core/adapters.py`, `core/pipeline.py`; frontend compatibility exports in `frontend/feasibility_logic.py` and `frontend/schedule_logic.py`.
- AI integration: `ai/llm_client.py`, `ai/tv1_parsing_quiz/{knowledge_map.py,quiz_generator.py,draft_scanner.py}`, `ai/tv2_rag_checkout/{guardrail.py,chunking.py,rag_assistant.py,checkout_verifier.py,verbal_check.py}`.
- Backend: `backend/app/db/database.py`, `backend/app/main.py`, `backend/app/routes/{assistant.py,chat.py,parse.py,quiz.py,schedule.py}`, `backend/app/services/{feasibility_scheduler.py,matrix_4x3.py}`.
- UI/tests/checks: `frontend/app.py`, `frontend/checkout_logic.py`, `frontend/tests/{test_pipeline.py,test_llm_client.py}`, `scripts/check_integration.py`.

The pre-existing worktree changes and untracked artifacts shown in the recovery status were retained; unrelated PDF, run files, SQLite/database artifacts, and `.DS_Store` files were not cleaned or reverted.

## Public interface and compatibility notes

- AI1 function parameter lists are unchanged; `provider` now defaults to `None` in `generate_knowledge_map`, `generate_diagnostic_quiz`, and `scan_draft_progress`, allowing the configured provider to take effect. Explicit provider arguments remain supported.
- AI2 `chunk_text`/`chunk_sections` gained a trailing optional `strategy="sentence"` argument, and `validate_answer` gained a trailing optional `mode`; existing positional callers remain valid. `rag_assistant` is updated to use those contracts.
- No existing backend request/response field was renamed. New endpoints are `POST /api/v1/parse/text` (`title`, `text`) and `POST /api/v1/assistant/ask` (`question`, `sections`, optional `assignment_text`); legacy schedule payloads remain supported through adapters.
- Mongo module compatibility names (`client`, `db`, and legacy collection names) are still available lazily; existing in-repository callers now use `get_database()`.

## Verification before and after

| Check | Before | After |
|---|---|---|
| Conflict marker scan | No markers found | No markers found, including hidden files |
| Python compilation | 52 files, pass | 56 files, pass |
| Full pytest | 33 passed, 4 subtests passed | 35 passed, 4 subtests passed |
| Module imports | 35/41; AI2 guardrail mismatch and missing FastAPI/Motor | 44 modules pass; Streamlit script `frontend.app` intentionally excluded from plain import |
| AST imports vs requirements | Not covered; backend packages missing | Pass; all 11 direct third-party import roots are declared |
| Offline end-to-end | Not covered | Pass: parse_text -> feasibility -> schedule -> assistant -> checkout -> system state |
| Streamlit UI smoke | Not covered in this pass | Steps 01, 03, and 04 render without exceptions |
| API/Mongo startup | Backend import unavailable | 11 OpenAPI paths registered; Mongo client remains uninitialized on import |
| JSON schema / diff checks | Empty schema; not covered | JSON parses; `git diff --check` passes |

## Remaining mocks and intentional boundaries

- `POST /api/v1/generate-schedule` remains a documented legacy demo response; live planning uses the shared core scheduler.
- `backend/app/services/ai_service.py` still returns mock quiz/chat content. These routes also require MongoDB for persistence.
- Provider calls and AI fallback behavior were not exercised against external services; tests and integration checks use monkeypatches only.

## Final branch confirmation

`git branch --show-current` returned `double-check`; no branch-changing or commit commands were run.

## Follow-up audit: calendar consistency and HTTP gateway

This follow-up retained the existing checkout/streak policy and made its data source shared:

- Added canonical `current_study_date`, schedule-window partitioning, checkout eligibility, and per-day verified status helpers in `core/schedule_logic.py`. Step 03 now uses the shared today + two-day window and counts the whole plan; Step 04's selector and discipline list use the same verified-task rules. A completed study day requires every task to have `checkout_verified`, never merely `status == "done"`.
- Overdue timing remains anchored to `OVERDUE_GRACE_HOURS`; feasibility's short-deadline category now uses that same threshold. `HOURS_PER_DAY` is a distinct conversion constant, preserving the existing hours-to-days calculation. The scheduler consumes AI1's estimated minutes as-is; it does not apply a second difficulty multiplier.
- Added HTTP transport in `frontend/gateway.py` behind optional `BACKEND_URL`, keeping in-process calls as the default. Added upload parsing, draft-plan, and checkout routes and registered them in the FastAPI app. Expanded `docs/api_contract.md` to the actual routes and payloads.
- Added test coverage for four-day window states, checkout eligibility, streak statuses, overdue threshold, minute weighting, SQLite round-trip persistence, HTTP gateway selection, and the new API route contracts.

Verification after this follow-up: `python3 -m pytest -q` passed (49 tests, 4 subtests); `PYTHONPATH=. python3 scripts/check_integration.py` passed (60 files compiled, 45 modules imported, dependency scan and offline pipeline passed); `python3 -m compileall -q frontend core ai backend` passed; `git diff --check` was rerun after cleanup. Streamlit `AppTest` rendered all four steps in both themes with no exceptions. A local FastAPI server using `LLM_PROVIDER=mock` returned HTTP 200 on parse-text, draft, assistant, checkout, and document-upload routes; the draft scanner correctly returned its documented friendly fallback error when the mock provider supplied no analysis. No external API or MongoDB was used.

The local server smoke test is not a visual browser review. Manually inspect the four-step UI in both themes, the admin overdue simulation and reschedule path, an actual checkout reflected in Step 03/04, account re-login persistence, and Streamlit icons at laptop and narrow widths.

## Follow-up: plan start dates and not-started state

- Added one app-local clock (`Asia/Ho_Chi_Minh`) and `plan_calendar_state` in `core/schedule_logic.py`; the admin day-offset control uses this same source. `NOT_STARTED` plans do not enter Step 03/04 work lists, accrue overdue state, or lose streaks, and automatically become `RUNNING` when the effective date reaches `start_date`.
- Added core validation and capacity calculations in `core/feasibility.py`. A start date in the future counts each calendar date through the deadline as one full daily budget; a start date today uses the real remaining hours. Same-day deadlines must be later than the current app-local time.
- SQLite migration is repeatable and backfills only missing values from the earliest saved scheduled date, or account creation date when there is no schedule. It does not rebuild schedules or alter progress/streak fields. Start dates are persisted with plan state.
- Added shared local/HTTP gateway support and backend routes for date validation and core plan construction. Plan schedules and UI date labels now originate from the persisted `start_date`; overdue rescheduling resets it to the effective current date.
- The main new policy choice is treating a future start date as a full-capacity calendar day even if its start hour is not represented; start times remain out of scope. The fixed app timezone is Vietnam time, matching the Vietnamese-language app.
- Verification for this follow-up: `pytest` passes (72 tests, 4 subtests); the integration checker passes (70 files compiled, 49 modules imported, dependency scan and offline pipeline); `compileall` passes; all four steps render in both themes with a future start; the contrast audit reports zero measured failures in light and dark themes. Manual visual inspection is still needed for the start-date control, locked state, not-started notices, and admin day-offset behavior in both themes.

## Follow-up: feasibility, confirmation, and review days

- Feasibility now comes from `core.feasibility.calculate_feasibility`: it totals only non-deducted section minutes and multiplies the daily minute budget by the fractional hours remaining until the selected deadline. Each tier is locked independently and carries a required-vs-capacity reason. The four matrix labels use this same result.
- The legacy calculation used `max(1, (deadline_date - today).days)`, treating any same-day deadline as a full available day and ignoring its clock time. A document requiring 487 minutes with a 15-minute daily budget and a deadline later today is still correctly infeasible for Tier 1; the prior screenshot's lock by itself was not proof of an erroneous lock. Farther deadlines are now calculated from their actual remaining hours and tested to unlock all tiers when capacity is sufficient.
- Step 2 stores `plan_confirmed` and the complete schedule in SQLite. Its read-only deadline/capacity line, locked goal card, and all-date table use the same persisted plan as Step 3. Re-planning after overdue work preserves review questions and refreshes the selected tier and schedule.
- Deducted sections are excluded from required minutes and new-learning tasks, while remaining in the full-document review pool. Core scheduling appends up to `MAX_REVIEW_DAYS = 7` review days after all learning days; additional dates are marked free. Review quizzes target about 60% multiple choice and 40% fill-in-the-blank at estimates of 1 and 1.5 minutes per question. Question sets are stored with the plan, fill answers are graded locally, and quiz score does not gate completion.
- Review generation and grading are available through both `frontend.gateway` transports and are described in `docs/api_contract.md`. The local fallback reuses saved diagnostic quizzes and masks terms in source sentences; no external LLM request was made during this verification.
- Current follow-up checks: the full pytest suite, integration checker, Python compilation, eight AppTest step/theme smoke cases (including a plan with review days), and contrast audit all pass. The contrast audit reports zero measured failures in either theme.
Multi-plan quota validation is implemented in `core/plans.py` and is shared by
the local gateway and the stateless `POST /api/v1/plan/quota-check` endpoint.
The 480-minute limit is evaluated for every overlapping calendar day; completed
plans are excluded from load calculations.
