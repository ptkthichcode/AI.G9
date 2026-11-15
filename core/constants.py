"""Canonical values shared by the AI, backend, and frontend layers."""

ASSISTANT_MAX_WORDS = 500
POMODORO_MINUTES = 25
PASS_SCORE = 6
OVERDUE_GRACE_HOURS = 24
HOURS_PER_DAY = 24
APP_TIMEZONE = "Asia/Ho_Chi_Minh"
MAX_REVIEW_DAYS = 7
REVIEW_QUESTIONS_PER_DAY = 5
REVIEW_PASS_SCORE = 4
REVIEW_MCQ_MINUTES = 1
REVIEW_FILL_IN_BLANK_MINUTES = 1.5
MAX_DAILY_MINUTES_ALL_PLANS = 480

ALLOWED_PROPER_NOUNS = (
    "AI",
    "RAG",
    "Pareto",
    "Pomodoro",
    "Socratic",
    "Streamlit",
    "IBM",
    "Plex",
    "Mono",
    "IBM Plex Mono",
)

VIETNAMESE_CASE_RULE = (
    "Viết tiếng Việt đúng chính tả, chỉ viết hoa chữ cái đầu câu và tên riêng, "
    "không viết hoa kiểu Title Case."
)

TIER_RATIOS = {
    "tier_1": 1.0,
    "tier_2": 0.65,
    "tier_3": 0.35,
    "TIER_1_FULL": 1.0,
    "TIER_2_PARETO": 0.65,
    "TIER_3_MVP": 0.35,
}
