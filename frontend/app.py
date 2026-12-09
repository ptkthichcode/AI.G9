import streamlit as st
from streamlit_cookies_controller import CookieController
import datetime
import html
import json
import logging
import math
import time
import os
import random
import re
import sys
import tempfile
from time import perf_counter

# Add the repository root before importing project packages when launched by Streamlit.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.constants import (
    ASSISTANT_MAX_WORDS,
    MAX_DAILY_MINUTES_ALL_PLANS,
    OVERDUE_GRACE_HOURS,
    POMODORO_MINUTES,
)
from core.review import grade_review_question, review_question_count
from core.review import review_pass_threshold
from core.text import normalize_title_case
from core.schedule_logic import (
    checkout_eligible_tasks,
    current_study_datetime,
    current_study_date,
    plan_calendar_state,
    study_day_is_checked_out,
    study_days_status,
    study_schedule_window,
    tasks_for_study_date,
    review_day_capacity,
)
from frontend.auth_db import (
    init_db, register_user, login_user,
    load_user_data, save_user_data,
    create_auth_session, get_user_by_session, revoke_auth_session,
    get_all_users_for_admin, get_deleted_users_for_admin,
    delete_user_by_admin, restore_user_by_admin, reset_all_test_data_by_admin
)
from core.adapters import difficulty_to_display, normalize_quiz
from frontend import gateway, auth_db as auth_db_module
from frontend.review_cache import (
    get_review_questions,
    put_review_questions,
)
from frontend.diagnostic_logic import (
    apply_diagnostic_result,
    diagnostic_items,
    grade_diagnostic,
    is_diagnostic_locked,
)
from frontend.reader_logic import (
    can_translate,
    clamp_reader_index,
    default_reader_index,
    reader_label,
)
from frontend.feasibility_logic import (
    calculate_feasibility,
    normalize_selected_tier,
    tier_key_for_selection,
)
from core.feasibility import validate_plan_dates
from core.plans import (
    can_add_plan,
    create_plan,
    daily_load,
    delete_plan,
    get_active_plan,
    list_plans,
    max_quota_for,
    plan_status,
    rename_plan,
    set_active_plan,
)
from frontend.schedule_logic import (
    active_task,
    build_schedule,
    build_plan_schedule,
    credit_minutes,
    finish_timer_session,
    is_current_schedule,
    schedule_day_counts,
    scheduled_date_for_task,
    timer_controls,
)
from frontend.checkout_logic import (
    apply_overdue,
    build_system_state,
    reschedule_after_overdue,
    update_streak_after_checkout,
)
from ai.llm_client import GEMINI_MODELS, set_runtime_gemini_model, set_runtime_provider

# Khởi tạo cơ sở dữ liệu SQLite cục bộ
init_db()
log = logging.getLogger(__name__)
COOKIE_NAME = "adaptive_study_session"
cookie_controller = CookieController(key="adaptive_study_session_controller")

# ==============================================================================
# PLANPULSE AI - NỀN TẢNG LẬP LỊCH THÍCH ỨNG & CHỐNG TRÌ HOÃN
# Giao diện chuẩn mực SaaS tối giản, chuyên nghiệp (Tuân thủ PROJECT_RULES.md)
# ==============================================================================

st.set_page_config(
    page_title="Adaptive Study Flow",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def fmt_mono(text):
    escaped = html.escape(str(text))
    return re.sub(
        r'(?<![\w])[-+]?\d+(?:[.,:/-]\d+)*(?:%)?',
        lambda match: f'<span class="mono">{match.group(0)}</span>',
        escaped,
    )


def ui_alert(kind, text):
    """Render an alert whose colors follow the active light/dark palette."""
    if kind not in {"success", "info", "warning", "danger"}:
        raise ValueError(f"Unknown alert kind: {kind}")
    st.markdown(
        f'<div class="asf-alert asf-alert-{kind}" role="{"alert" if kind in {"warning", "danger"} else "status"}">{text}</div>',
        unsafe_allow_html=True,
    )


THEME_PALETTES = {
    "light": {
        "bg": "#F7F8FC", "page-bg": "#F7F8FC",
        "surface": "#FFFFFF", "surface-2": "#EEF2F8", "surface-muted": "#F2F5FA",
        "input-bg": "#FFFFFF", "border": "#CFD8E7", "border-strong": "#AEBBD0",
        "text": "#13233F", "text-primary": "#13233F", "text-secondary": "#43536B",
        "text-muted": "#52627A", "text-subtle": "#52627A",
        "accent": "#3157D5", "accent-strong": "#2447B6", "accent-soft": "#EEF2FF",
        "accent-border": "#9FB0E9", "accent-hover": "#2447B6", "on-accent": "#FFFFFF",
        "success": "#13715B", "success-soft": "#EAF7F3", "success-border": "#8BC7B8",
        "warning": "#7A5815", "warning-soft": "#FFF7DE", "warning-border": "#E5C365",
        "danger": "#A93647", "danger-soft": "#FFF0F2", "danger-border": "#E6A4AE",
        "info": "#3157D5", "info-soft": "#EEF2FF", "info-border": "#9FB0E9",
        "code-bg": "#13233F", "code-text": "#EAF0FA",
        "disabled-bg": "#DFE6F1", "disabled-text": "#52627A",
    },
    "dark": {
        "bg": "#0D1628", "page-bg": "#0D1628",
        "surface": "#14223A", "surface-2": "#1B2A45", "surface-muted": "#1A2942",
        "input-bg": "#101C31", "border": "#344A68", "border-strong": "#506887",
        "text": "#F2F6FC", "text-primary": "#F2F6FC", "text-secondary": "#D7E0ED",
        "text-muted": "#AEBBD0", "text-subtle": "#AEBBD0",
        "accent": "#6D8FFF", "accent-strong": "#AFC0FF", "accent-soft": "#202F59",
        "accent-border": "#607DD7", "accent-hover": "#5878E6", "on-accent": "#091226",
        "success": "#7DD6BC", "success-soft": "#173C37", "success-border": "#39796B",
        "warning": "#F1CE72", "warning-soft": "#3A301B", "warning-border": "#8D7430",
        "danger": "#FFADB8", "danger-soft": "#40212B", "danger-border": "#914959",
        "info": "#9BB2FF", "info-soft": "#202F59", "info-border": "#607DD7",
        "code-bg": "#091226", "code-text": "#EAF0FA",
        "disabled-bg": "#263752", "disabled-text": "#B8C4D6",
    },
}
_active_palette = THEME_PALETTES["dark" if st.session_state.get("dark_mode", False) else "light"]
_theme_vars = "\n".join(f"    --{name}: {value};" for name, value in _active_palette.items())
_theme_vars += f"\n    color-scheme: {'dark' if st.session_state.get('dark_mode', False) else 'light'};"

# ------------------------------------------------------------------------------
# HỆ THỐNG GIAO DIỆN CHUẨN MỰC TỐI GIẢN (MINIMALIST DESIGN SYSTEM)
# ------------------------------------------------------------------------------
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500;600&display=swap&subset=vietnamese');
html, body, .stApp,
p, h1, h2, h3, h4, h5, h6, label, button, input, textarea, select,
li, table, th, td, summary, [role="tab"], [role="option"],
[data-testid="stCaptionContainer"], [data-testid="stMarkdownContainer"],
[data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stChatMessage"],
[data-testid="stChatInput"], [data-testid="stPopover"], [data-baseweb="popover"],
[data-baseweb="menu"], [data-baseweb="select"], [data-baseweb="input"],
[data-testid="stSlider"], [data-testid="stExpander"] {
    font-family: var(--font-sans);
}
html, body, .stApp { line-height: 1.5; }
p, li { line-height: 1.5; }
h1, h2, h3, h4, h5, h6 { line-height: 1.25; }
.mono, code, pre, .timer-text, [data-testid="stMetricValue"],
input[type="date"], input[type="time"], input[type="number"] {
    font-family: var(--font-mono);
    font-variant-numeric: tabular-nums;
}
[data-testid="stIconMaterial"], span[class*="material" i], .material-icons,
.material-symbols-rounded, .material-symbols-outlined {
    font-family: "Material Symbols Rounded", "Material Symbols Outlined", "Material Icons" !important;
    font-feature-settings: "liga" !important;
}
:root {
    --font-sans: "Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", sans-serif;
    --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

/* Tiêu đề trang chính */
.main-banner {
    background: var(--code-bg);
    border: 1px solid var(--border);
    padding: 24px 28px;
    border-radius: 12px;
    color: var(--on-accent);
    margin-bottom: 24px;
}
.main-title {
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.3px;
    margin: 0;
    color: var(--code-text);
}
.main-desc {
    font-size: 13px;
    color: var(--text-subtle);
    margin-top: 4px;
    line-height: 1.5;
}

/* User Card Sidebar */
.user-info-box {
    background: var(--surface-muted);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 14px;
}
.user-name {
    font-weight: 700;
    font-size: 13px;
    color: var(--text-primary);
}
.user-role {
    font-size: 11px;
    color: var(--text-subtle);
    margin-top: 2px;
}

/* Chuỗi học tập tối giản (Không Emoji) */
.streak-pill-active {
    background: var(--success-soft);
    border: 1px solid var(--success-border);
    color: var(--success);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.3px;
    display: inline-block;
}
.streak-pill-zero {
    background: var(--surface-muted);
    border: 1px solid var(--border);
    color: var(--text-subtle);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    display: inline-block;
}
.streak-pill-dead {
    background: var(--danger-soft);
    border: 1px solid var(--danger-border);
    color: var(--danger);
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    display: inline-block;
}

/* Thẻ Mục tiêu */
.tier-box {
    border-radius: 12px;
    padding: 20px;
    background: var(--surface);
    border: 1px solid var(--border);
    height: 100%;
}
.tier-box-active {
    border: 2px solid var(--info) !important;
    background: var(--surface-muted) !important;
}
.tier-box-locked {
    background: var(--surface-muted) !important;
    border: 1px dashed var(--border-strong) !important;
    color: var(--text-subtle) !important;
}

/* Huy hiệu trạng thái */
.tag {
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    display: inline-block;
}
.tag-hard { background: var(--danger-soft); color: var(--danger); border: 1px solid var(--danger-border); }
.tag-med { background: var(--warning-soft); color: var(--warning); border: 1px solid var(--warning-border); }
.tag-easy { background: var(--success-soft); color: var(--success); border: 1px solid var(--success-border); }

/* Thẻ công việc */
.task-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--info);
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}
.task-card-done {
    background: var(--success-soft);
    border: 1px solid var(--success-border);
    border-left: 4px solid var(--success);
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
}
.task-card-dead {
    background: var(--surface-muted);
    border: 1px solid var(--border);
    border-left: 4px solid var(--danger);
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 12px;
    color: var(--text-subtle);
}

/* Đồng hồ số */
.timer-text {
    font-size: 52px;
    font-weight: 800;
    text-align: center;
    color: var(--text-primary);
    letter-spacing: -1px;
    margin: 12px 0;
}

.stApp { background: var(--surface-muted); }
[data-testid="stSidebar"] { display: none; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface);
    border-color: var(--border);
    border-radius: 12px;
}
.asf-status {
    background: var(--surface-muted); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);
    padding: 10px 4px; margin: 0 0 18px; color: var(--text-muted); font-size: 13px;
}
.mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
.asf-hero-title {
    max-width: 26ch; margin: 0 0 24px; padding: 2px 0 3px;
    font-family: var(--font-sans); font-size: clamp(2.2rem, 4vw, 2.6rem);
    line-height: 1.25; font-weight: 800; letter-spacing: -0.5px;
    overflow-wrap: break-word;
}
.st-key-asf_step_hero {
    margin: 0 0 22px; padding: clamp(22px, 4vw, 40px);
    background: var(--accent-soft); border: 1px solid var(--accent-border);
    border-radius: 28px; box-sizing: border-box; color: var(--text-primary);
}
.st-key-asf_step_hero [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 20px; padding: clamp(16px, 2.5vw, 26px);
    box-sizing: border-box;
}
.asf-hero-label { color: var(--text-subtle); font-size: 13px; }
.asf-hero-stat { color: var(--accent-strong); font-size: clamp(1.5rem, 3vw, 2rem); font-weight: 700; }
.asf-hero-primary-stat { color: var(--accent-strong); font-size: clamp(1.6rem, 3vw, 2.15rem); font-weight: 600; }
.asf-hero-divider { border: 0; border-top: 1px solid var(--border); margin: 15px 0; }
.asf-hero-stat-row { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.asf-hero-stat-end { color: var(--text-primary); font-size: 15px; font-weight: 700; text-align: right; }
.asf-hero-subtle { color: var(--text-subtle); font-size: 13px; }
.asf-hero-lock { color: var(--warning); font-size: 14px; font-weight: 700; }
.asf-hero-lock { line-height: 1.5; padding: 2px 0; overflow-wrap: anywhere; }
.asf-hero-streak { display: inline-flex; margin-top: 12px; }
.asf-discipline-header {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: 16px; flex-wrap: wrap; margin-bottom: 18px;
}
.asf-discipline-title { color: var(--text-primary); font-size: 1.15rem; font-weight: 750; }
.asf-discipline-subtitle { color: var(--text-muted); font-size: 13px; margin-top: 3px; }
.asf-discipline-header .streak-pill-active,
.asf-discipline-header .streak-pill-zero,
.asf-discipline-header .streak-pill-dead { margin-top: 0; white-space: nowrap; }
.asf-day-checkout-row {
    display: flex; justify-content: space-between; align-items: center;
    gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--border);
}
.asf-day-checkout-row:last-child { border-bottom: 0; }
.asf-hero-timer-heading { color: var(--text-primary); font-weight: 700; font-size: 14px; }
.asf-hero-timer-day { color: var(--text-muted); font-weight: 600; text-align: right; }
.asf-hero-hourglass {
    display: grid; place-items: center; width: 76px; height: 76px; margin: 12px auto;
    border-radius: 20px; background: var(--accent-soft); border: 1px solid var(--accent-border);
}
.asf-clock-state { color: var(--accent); font-size: 13px; font-weight: 600; text-align: center; }
div[class*="st-key-hourglass_reset"] button {
    width: 44px; min-width: 44px; height: 44px; padding: 0;
}
@media (max-width: 760px) {
    .asf-hero-title { max-width: 100%; font-size: clamp(2rem, 8vw, 2.35rem); }
    .st-key-asf_step_hero [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    .st-key-asf_step_hero [data-testid="stColumn"] { min-width: min(100%, 220px); }
}
.asf-card-title { color: var(--text-primary); font-size: 17px; font-weight: 700; }
.asf-chip {
    border: 1px solid var(--border); background: var(--surface); border-radius: 10px;
    padding: 9px 10px; height: 100%; color: var(--text-secondary); font-size: 12px;
}
.asf-roadmap-row { display: flex; align-items: center; gap: 12px; margin-bottom: 8px; }
.asf-roadmap-title { flex: 1 1 240px; color: var(--text-primary); font-weight: 700; }
.asf-roadmap-meta { flex: 0 0 auto; }
.asf-chip-active { border-color: var(--accent); background: var(--accent-soft); }
.asf-timeline { border-left: 2px solid var(--accent-border); padding-left: 16px; }
.asf-section-title { font-size: 15px; font-weight: 700; color: var(--text-primary); }
.asf-caption { color: var(--text-subtle); font-size: 12px; }
.asf-done { color: var(--success); font-size: 12px; font-weight: 700; }
.asf-warning { color: var(--danger); font-weight: 600; }
.asf-clock-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 14px; margin-bottom: 12px;
}
.asf-clock-time {
    color: var(--text-primary); font-family: var(--font-mono);
    font-size: 34px; font-weight: 700; font-variant-numeric: tabular-nums;
    letter-spacing: -1px; text-align: center; line-height: 1.2; margin: 8px 0;
}
.asf-clock-state { color: var(--text-subtle); font-size: 12px; text-align: center; }
.asf-task-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
    padding: 15px; margin: 10px 0;
}
.asf-task-card-active { border: 2px solid var(--accent); background: var(--accent-soft); }
.asf-task-card-done { background: var(--success-soft); border-color: var(--success-border); }
.asf-task-card-dead { background: var(--surface-muted); border-color: var(--border-strong); color: var(--text-subtle); }
.asf-task-head { display: flex; justify-content: space-between; gap: 8px; align-items: flex-start; }
.asf-task-meta { color: var(--text-subtle); font-size: 11px; }
.asf-task-status { white-space: nowrap; font-size: 11px; font-weight: 700; }
.asf-task-active-label { color: var(--info); }
.asf-task-done-label { color: var(--success); }
.asf-task-dead-label { color: var(--text-subtle); }
.asf-task-title { color: var(--text-primary); font-size: 15px; font-weight: 700; margin: 8px 0 4px; }
.asf-task-goal { color: var(--text-subtle); font-size: 12px; margin-bottom: 10px; }
.asf-task-progress { display: flex; justify-content: space-between; gap: 8px; align-items: center; }
.asf-task-progress-label { color: var(--text-muted); font-size: 12px; }
.asf-task-progress-bar { height: 7px; background: var(--border); border-radius: 99px; overflow: hidden; margin-top: 7px; }
.asf-task-progress-fill { height: 100%; background: var(--accent); border-radius: inherit; }
.asf-chat-message { background: var(--surface-muted); border: 1px solid var(--border); border-radius: 10px; padding: 11px; margin: 8px 0; color: var(--text-secondary); font-size: 13px; white-space: pre-wrap; }
.asf-chat-user { background: var(--accent-soft); border-color: var(--accent-border); color: var(--text-primary); }
.asf-chat-meta { display: flex; justify-content: space-between; gap: 8px; color: var(--text-subtle); font-size: 10px; margin: -2px 2px 8px; }
.asf-assistant-warning {
    display: block; position: relative; max-width: 100%; margin: 0 0 8px;
    color: var(--danger); font-size: 10px; font-weight: 700;
    line-height: 1.4; text-align: right; overflow-wrap: anywhere;
}
.asf-reader-text {
    white-space: pre-wrap; overflow-wrap: anywhere; color: var(--text);
    font-size: 14px; line-height: 1.7;
}
@media (max-width: 900px) { .asf-clock-time { font-size: 28px; } }
.asf-feasibility-warning {
    background: var(--warning-soft); border: 1px solid var(--warning-border); border-radius: 12px;
    color: var(--warning); padding: 14px 16px; margin: 12px 0 20px; line-height: 1.55;
}
.asf-feasibility-ok {
    background: var(--success-soft); border: 1px solid var(--success-border); border-radius: 12px;
    color: var(--success); padding: 14px 16px; margin: 12px 0 20px;
}
.asf-tier-card {
    min-height: 280px; height: 100%; padding: 18px; border: 1px solid var(--border);
    border-radius: 12px; background: var(--surface); display: flex; flex-direction: column;
}
.asf-tier-card-selected { border: 2px solid var(--accent); background: var(--accent-soft); }
.asf-tier-card-locked { border: 1px dashed var(--border-strong); background: var(--surface-muted); color: var(--text-subtle); }
.asf-tier-card-head { display: flex; justify-content: space-between; gap: 8px; align-items: flex-start; }
.asf-tier-minutes { font-size: 12px; color: var(--text-subtle); white-space: nowrap; }
.asf-tier-state { color: var(--success); font-size: 12px; font-weight: 700; white-space: nowrap; }
.asf-tier-locked-label { color: var(--danger); font-size: 12px; font-weight: 700; white-space: nowrap; }
.asf-tier-card h3 { font-size: 16px; line-height: 1.45; color: var(--text-primary); margin: 14px 0 8px; }
.asf-tier-summary { color: var(--accent); font-size: 13px; font-weight: 600; margin-bottom: 10px; }
.asf-tier-description { color: var(--text-muted); font-size: 12px; line-height: 1.6; flex: 1; }
.asf-category { color: var(--text-primary); font-size: 15px; font-weight: 700; line-height: 1.45; }
.asf-lock-state { color: var(--warning); font-size: 12px; font-weight: 700; margin-top: 10px; }
.asf-tier-card-locked h3 { color: var(--text-subtle); }
.asf-tier-card-locked .asf-tier-summary,
.asf-tier-card-locked .asf-tier-description { color: var(--text-subtle); }
@media (max-width: 900px) { .asf-tier-card { min-height: 0; } }
div[data-testid="stButton"] > button[kind="primary"] {
    background: var(--accent); border-color: var(--accent);
}
.st-key-app_brand_row [data-testid="stHorizontalBlock"] { align-items: center; }
.asf-brand-title { color: var(--accent-strong); font-size: 1.7rem; font-weight: 800; line-height: 1.25; }
.st-key-account_popover button,
.st-key-account_popover button:hover,
.st-key-account_popover button:focus,
.st-key-account_popover button:active {
    background: var(--accent-soft) !important; color: var(--accent-strong) !important;
    border: 1px solid var(--accent-border) !important; border-radius: 999px !important;
    background-image: none !important; box-shadow: none !important;
    font-weight: 600; white-space: nowrap; overflow: hidden;
}
.st-key-account_popover button :is(span, div, p) {
    background: transparent !important; color: inherit !important;
}
.st-key-account_popover [data-testid="stVerticalBlock"] {
    min-width: min(360px, calc(100vw - 32px));
}
.st-key-account_popover .st-key-plan_card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 8px;
    margin: 6px 0;
}
.st-key-account_popover .st-key-plan_card [data-testid="stCaptionContainer"] {
    color: var(--text-muted);
    font-size: 11px;
}
.st-key-account_popover .st-key-plan_card [data-testid="stButton"] button {
    min-height: 34px;
    border-radius: 8px !important;
}
.st-key-account_popover .st-key-plan_card [data-testid="stButton"]:last-child {
    border-left: 1px solid var(--border);
    padding-left: 6px;
}
.asf-plan-table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 12px; }
.asf-plan-table { width: 100%; border-collapse: collapse; background: var(--surface); color: var(--text); }
.asf-plan-table th, .asf-plan-table td {
    padding: 11px 12px; border-bottom: 1px solid var(--border);
    text-align: left; vertical-align: middle; color: var(--text);
}
.asf-plan-table th { background: var(--surface-2); color: var(--text-secondary); font-weight: 600; }
.asf-plan-table tr:last-child td { border-bottom: 0; }
.asf-plan-table tr.asf-plan-today td { background: var(--accent-soft); }
.asf-plan-table tr.asf-plan-complete td { color: var(--success); }
.asf-plan-review-tag {
    display: inline-block; margin-left: 8px; padding: 2px 7px;
    border-radius: 999px; background: var(--info-soft); color: var(--info);
    font-size: 11px; font-weight: 600;
}
.st-key-app_navigation {
    background: var(--surface-muted);
    border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);
    padding: 10px 12px; margin: 8px 0 16px;
}
.st-key-app_navigation [data-testid="stHorizontalBlock"] { align-items: center; gap: 8px; }
.st-key-app_navigation button {
    border-radius: 999px; white-space: nowrap; line-height: 1.25;
    min-height: 42px; padding: 7px 12px; font-weight: 600;
}
.st-key-app_navigation button[kind="secondary"] {
    background: var(--surface); color: var(--text-secondary);
    border: 1px solid var(--border);
}
.st-key-app_navigation button[kind="primary"] {
    background: var(--accent) !important; color: var(--on-accent) !important;
    border: 1px solid var(--accent) !important;
}
@media (max-width: 860px) {
    .st-key-app_navigation [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    .st-key-app_navigation [data-testid="stColumn"] { flex: 1 1 42%; min-width: 150px; }
    .st-key-app_navigation button { width: 100%; }
}
[data-testid="stSegmentedControl"] button[aria-pressed="true"] {
    color: var(--accent); background: var(--accent-soft); border-color: var(--accent);
}
div[data-testid="stButton"] > button:focus:not(:active) {
    border-color: var(--accent); color: var(--accent);
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior: auto !important; } }
/*__THEME_VARS__*/
[data-testid="stAppViewContainer"], [data-testid="stMain"], .stApp {
    background: var(--page-bg); color: var(--text-primary);
}
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
[data-testid="stMain"] h4, [data-testid="stMain"] h5, [data-testid="stMain"] h6 {
    color: inherit;
}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stPopover"],
[data-testid="stExpander"], [data-testid="stFileUploader"],
[data-testid="stChatMessage"], [data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"] {
    background-color: var(--surface) !important;
    color: var(--text-primary) !important;
    border-color: var(--border) !important;
}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input, [data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input, [data-testid="stSelectbox"] [role="combobox"],
[data-testid="stMultiSelect"] [role="combobox"] {
    background: var(--input-bg) !important;
    color: var(--text-primary) !important;
    border-color: var(--border-strong) !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--text-subtle) !important;
    opacity: 1;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] details,
[data-testid="stChatInput"], [data-testid="stDataFrame"],
[data-testid="stTable"], [data-testid="stMarkdownContainer"] {
    color: var(--text-primary);
}
[data-testid="stDataFrame"] [role="columnheader"],
[data-testid="stDataFrame"] [role="gridcell"], table, th, td {
    color: var(--text-primary);
}
[data-testid="stCodeBlock"], [data-testid="stCode"], pre, code {
    background-color: var(--code-bg) !important;
    color: var(--code-text) !important;
}
[data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
    color: var(--text-primary);
    border-color: var(--border-strong);
}
[data-testid="stButton"] button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stForm"] label,
[data-testid="stTabs"] button[role="tab"] {
    color: var(--text-primary) !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--accent) !important;
}
[data-testid="stSlider"] [role="slider"] { background: var(--accent); }
.auth-title { color: var(--accent-strong); }
.auth-desc, .asf-caption, .asf-hero-label, .asf-task-meta,
.asf-clock-state, .asf-chat-meta, .asf-tier-minutes { color: var(--text-subtle); }
.asf-card-title, .asf-section-title, .asf-task-title,
.asf-work-title, .asf-category, .asf-tier-card h3 { color: var(--text-primary); }
.asf-status { background: var(--surface-muted); border-color: var(--border); color: var(--text-muted); }
.asf-chip, .asf-clock-card, .asf-task-card, .asf-tier-card,
.asf-checkout-card { background: var(--surface); border-color: var(--border); color: var(--text-primary); }
.asf-chip-active, .asf-task-card-active, .asf-tier-card-selected {
    background: var(--accent-soft); border-color: var(--accent);
}
.asf-task-card-done, .asf-checkout-success { background: var(--success-soft); border-color: var(--success-border); color: var(--success); }
.asf-task-card-dead, .asf-tier-card-locked, .asf-work-task-dead { background: var(--surface-muted); border-color: var(--border-strong); color: var(--text-subtle); }
.asf-task-active-label, .asf-checkout-active { color: var(--info); }
.asf-task-done-label, .asf-done, .asf-tier-state, .asf-checkout-completed { color: var(--success); }
.asf-task-dead-label, .asf-checkout-dead { color: var(--text-subtle); }
.asf-task-progress-bar, .asf-work-progress { background: var(--border); }
.asf-task-progress-fill, .asf-work-progress > div { background: var(--accent); }
.asf-chat-message, .asf-verbal-question { background: var(--surface-muted); border-color: var(--border); color: var(--text-secondary); }
.asf-chat-user { background: var(--accent-soft); border-color: var(--accent-border); color: var(--text-primary); }
.asf-feasibility-warning, .asf-lock-state { background: var(--warning-soft); border-color: var(--warning-border); color: var(--warning); }
.asf-feasibility-ok { background: var(--success-soft); border-color: var(--success-border); color: var(--success); }
.asf-warning, .asf-assistant-warning { color: var(--danger); }
.asf-overdue-banner { background: var(--danger-soft); border-color: var(--danger-border); color: var(--danger); }
.asf-overdue-banner div { color: var(--danger); }
.asf-verbal-question blockquote { border-color: var(--border-strong); color: var(--text-muted); }
.asf-hero-stat, .asf-tier-summary { color: var(--accent); }
.asf-tier-description { color: var(--text-muted); }
.streak-pill-active { background: var(--success-soft); border-color: var(--success-border); color: var(--success); }
.streak-pill-zero { background: var(--surface-muted); border-color: var(--border); color: var(--text-muted); }
.streak-pill-dead { background: var(--danger-soft); border-color: var(--danger-border); color: var(--danger); }
div[class*="st-key-checkout_overdue_simulation"] button {
    background: var(--warning); border-color: var(--warning); color: var(--on-accent);
}

/* Streamlit theme styles set colors directly on nested nodes; scoped important
   overrides keep text controls readable without affecting Material icon fonts. */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    color: var(--text) !important;
}
[data-testid="stMarkdownContainer"] :is(p, li, label, h1, h2, h3, h4, h5, h6, span, a):not([class*="asf-"]):not([class*="material" i]),
[data-testid="stExpander"] :is(summary, p, li, label, span):not([class*="asf-"]):not([class*="material" i]),
[data-testid="stTabs"] :is([role="tab"], [role="tab"] *),
[data-testid="stFileUploader"] :is(p, span, label, small):not([class*="material" i]),
[data-testid="stDataFrame"] :is([role="columnheader"], [role="gridcell"]),
[data-testid="stTable"] :is(th, td), [data-testid="stCaptionContainer"] {
    color: var(--text) !important;
}
[data-testid="stCaptionContainer"] :not([class*="asf-"]),
[data-testid="stMarkdownContainer"] .asf-caption,
[data-testid="stMarkdownContainer"] .asf-hero-label,
[data-testid="stMarkdownContainer"] .asf-hero-subtle,
[data-testid="stMarkdownContainer"] .asf-task-meta,
[data-testid="stMarkdownContainer"] .asf-task-goal,
[data-testid="stMarkdownContainer"] .asf-chat-meta,
[data-testid="stMarkdownContainer"] .asf-tier-minutes,
[data-testid="stMarkdownContainer"] .asf-tier-description {
    color: var(--text-muted) !important;
}
[data-testid="stPopover"], [data-baseweb="popover"], [data-baseweb="menu"],
[role="listbox"], [role="option"], [data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stFileUploader"] {
    background-color: var(--surface) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
}
[data-testid="stPopover"] *, [data-baseweb="popover"] *, [data-baseweb="menu"] *,
[role="listbox"] *, [role="option"] * {
    color: var(--text) !important;
}
[data-testid="stTooltipContent"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
}
[data-testid="stTooltipContent"] * { color: var(--text) !important; }
[data-testid="stAlert"] {
    background: var(--surface-2) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}
[data-testid="stAlert"] :is(p, span, div, li) {
    color: var(--text) !important;
}
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploader"] button {
    background: var(--surface-2) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
}
[data-testid="stFileUploader"] :is(p, span, label, small, button *) {
    color: var(--text) !important;
}
[data-testid="stTabs"] li {
    background: transparent !important;
    color: var(--text) !important;
}
[data-testid="stTabs"] [role="tab"],
[data-testid="stTabs"] [role="tab"] * {
    background: transparent !important;
    color: var(--text) !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"],
[data-testid="stTabs"] [role="tab"][aria-selected="true"] * {
    color: var(--accent-strong) !important;
}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input, [data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input, [data-testid="stSelectbox"] [role="combobox"],
[data-testid="stMultiSelect"] [role="combobox"], [data-testid="stChatInput"] textarea {
    background-color: var(--input-bg) !important;
    color: var(--text) !important;
    border-color: var(--border-strong) !important;
}
[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--text-muted) !important;
    opacity: 1 !important;
}
[data-testid="stButton"] > button, [data-testid="stDownloadButton"] > button,
[data-testid="stFormSubmitButton"] > button {
    background: var(--surface) !important;
    border: 1px solid var(--border-strong) !important;
    color: var(--text) !important;
    opacity: 1 !important;
}
[data-testid="stButton"] > button :is(p, span, div),
[data-testid="stDownloadButton"] > button :is(p, span, div),
[data-testid="stFormSubmitButton"] > button :is(p, span, div) {
    color: inherit !important;
}
[data-testid="stButton"] > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stButton"] > button[kind="primary"] :is(p, span, div),
[data-testid="stFormSubmitButton"] > button[kind="primary"] :is(p, span, div),
body [data-testid="stButton"] > button[kind="primary"] [data-testid="stMarkdownContainer"] :is(p, span),
body [data-testid="stFormSubmitButton"] > button[kind="primary"] [data-testid="stMarkdownContainer"] :is(p, span),
body button[kind="primary"] [data-testid="stMarkdownContainer"] :is(p, span),
body button[kind="primaryFormSubmit"] [data-testid="stMarkdownContainer"] :is(p, span),
[data-testid="stAppViewContainer"] [data-testid="stMain"] button[kind="primary"] [data-testid="stMarkdownContainer"] :is(p, span),
[data-testid="stAppViewContainer"] [data-testid="stMain"] button[kind="primaryFormSubmit"] [data-testid="stMarkdownContainer"] :is(p, span) {
    color: var(--on-accent) !important;
}
[data-testid="stButton"] > button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button:hover:not(:disabled) {
    background: var(--surface-2) !important;
}
[data-testid="stButton"] > button[kind="primary"]:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover:not(:disabled) {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
}
[data-testid="stButton"] > button:disabled,
[data-testid="stFormSubmitButton"] > button:disabled,
[data-testid="stDownloadButton"] > button:disabled {
    background: var(--disabled-bg) !important;
    border-color: var(--border-strong) !important;
    color: var(--disabled-text) !important;
    opacity: 1 !important;
}
[data-testid="stButton"] > button:disabled :is(p, span, div),
[data-testid="stFormSubmitButton"] > button:disabled :is(p, span, div),
[data-testid="stDownloadButton"] > button:disabled :is(p, span, div) {
    color: var(--disabled-text) !important;
}
[data-testid="stChatMessage"] {
    background: var(--surface-2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] *,
[data-testid="stChatMessage"] :is(p, span, div, li):not([class*="material" i]) {
    background-color: transparent !important;
    color: var(--text) !important;
}
[data-testid="stSlider"] label, [data-testid="stDateInput"] label,
[data-testid="stTimeInput"] label, [data-testid="stSelectbox"] label,
[data-testid="stTextInput"] label, [data-testid="stTextArea"] label,
[data-testid="stNumberInput"] label, [data-testid="stRadio"] label,
[data-testid="stSegmentedControl"] label {
    color: var(--text) !important;
}
[data-testid="stSlider"] [role="slider"] {
    background: var(--accent) !important;
    border-color: var(--surface) !important;
}
[data-testid="stSliderThumbValue"],
[data-testid="stAppViewContainer"] [data-testid="stMain"] [data-testid="stSliderThumbValue"] [data-testid="stMarkdownContainer"] :is(p, span) {
    color: var(--on-accent) !important;
}
[data-testid="stSegmentedControl"] button {
    background: var(--surface) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
}
[data-testid="stSegmentedControl"] button *,
[data-testid="stSegmentedControl"] input {
    color: var(--text) !important;
}
[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stSegmentedControl"] button[aria-checked="true"],
[data-testid="stSegmentedControl"] button[data-selected="true"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stSegmentedControl"] button[aria-pressed="true"] *,
[data-testid="stSegmentedControl"] button[aria-checked="true"] *,
[data-testid="stSegmentedControl"] button[data-selected="true"] * {
    color: var(--on-accent) !important;
}
[role="radio"][data-variant="segmented_control"][aria-checked="true"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[role="radio"][data-variant="segmented_control"][aria-checked="true"] [data-testid="stMarkdownContainer"] p {
    color: var(--on-accent) !important;
}
input[type="radio"], input[type="checkbox"] { accent-color: var(--accent) !important; }
.asf-tier-summary { color: var(--accent-strong) !important; }
.asf-work-task {
    display: block; box-sizing: border-box; width: 100%; margin: 10px 0;
    padding: 14px 16px; border: 1px solid var(--border);
    border-radius: 12px; background: var(--surface); color: var(--text);
}
.asf-work-task-active {
    border: 2px solid var(--accent); background: var(--accent-soft);
}
.asf-work-task-preview { background: var(--surface); border-color: var(--border); }
.asf-work-task-dead { background: var(--surface-2); border-color: var(--border-strong); }
.asf-task-row {
    display: flex; justify-content: space-between; align-items: center;
    gap: 12px; width: 100%;
}
.asf-task-row > :last-child { flex: 0 0 auto; text-align: right; }
.asf-work-title { margin: 8px 0 4px; color: var(--text); font-weight: 700; }
.asf-work-progress {
    height: 7px; margin-top: 7px; overflow: hidden;
    border-radius: 999px; background: var(--border);
}
.asf-work-progress > div { height: 100%; border-radius: inherit; background: var(--accent); }
.asf-task-done-label { color: var(--success) !important; }
.asf-task-active-label { color: var(--info) !important; }
.asf-task-dead-label { color: var(--text-muted) !important; }
.asf-warning, .asf-assistant-warning, .asf-task-done-label,
.asf-task-active-label, .asf-task-dead-label, .asf-tier-state,
.asf-tier-locked-label, .asf-checkout-active, .asf-checkout-completed,
.asf-checkout-dead, .asf-done, .asf-hero-lock, .asf-lock-state,
.asf-feasibility-warning, .asf-feasibility-ok {
    color: inherit;
}
[data-testid="stMarkdownContainer"] .asf-warning,
[data-testid="stMarkdownContainer"] .asf-assistant-warning,
[data-testid="stMarkdownContainer"] .asf-tier-locked-label,
[data-testid="stMarkdownContainer"] .asf-checkout-dead {
    color: var(--danger) !important;
}
[data-testid="stMarkdownContainer"] .asf-task-done-label,
[data-testid="stMarkdownContainer"] .asf-tier-state,
[data-testid="stMarkdownContainer"] .asf-checkout-completed,
[data-testid="stMarkdownContainer"] .asf-done {
    color: var(--success) !important;
}
[data-testid="stMarkdownContainer"] .asf-task-active-label,
[data-testid="stMarkdownContainer"] .asf-checkout-active {
    color: var(--info) !important;
}
[data-testid="stMarkdownContainer"] .asf-feasibility-warning,
[data-testid="stMarkdownContainer"] .asf-lock-state,
[data-testid="stMarkdownContainer"] .asf-hero-lock {
    color: var(--warning) !important;
}
[data-testid="stMarkdownContainer"] .asf-feasibility-ok {
    color: var(--success) !important;
}
/* Streamlit form submits use primaryFormSubmit, not primary. */
[data-testid="stFormSubmitButton"] > button:is(
    [kind="primary"],
    [kind="primaryFormSubmit"],
    [data-testid="stBaseButton-primaryFormSubmit"]
):not(:disabled) {
    background: var(--accent) !important;
    background-image: none !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stFormSubmitButton"] > button:is(
    [kind="primary"],
    [kind="primaryFormSubmit"],
    [data-testid="stBaseButton-primaryFormSubmit"]
):not(:disabled) :is(p, span, div) {
    color: var(--on-accent) !important;
}
[data-testid="stFormSubmitButton"] > button:is(
    [kind="primary"],
    [kind="primaryFormSubmit"],
    [data-testid="stBaseButton-primaryFormSubmit"]
):hover:not(:disabled) {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
}

/* Keep Streamlit's native containers in sync with the app theme. */
html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"],
[data-testid="stSidebar"],
[data-testid="stSidebarContent"],
[data-testid="stBottomBlockContainer"] {
    background-color: var(--bg) !important;
}
[data-testid="stMainBlockContainer"],
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"],
[data-testid="stForm"] {
    background-color: transparent !important;
}
[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stExpander"],
[data-testid="stPopover"],
[data-testid="stDialog"],
[data-testid="stModal"],
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stMetric"],
[data-testid="stStatusWidget"] {
    background-color: var(--surface) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="select"],
[data-baseweb="input"],
[role="listbox"],
[role="option"] {
    background-color: var(--surface) !important;
    color: var(--text) !important;
}
[data-testid="stPopoverBody"] {
    background-color: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stPopoverBody"] [data-testid="stButton"] button {
    background-color: var(--input-bg) !important;
    border: 1px solid var(--border-strong) !important;
    color: var(--text) !important;
}
[data-testid="stPopoverBody"] [data-testid="stButton"] button:hover:not(:disabled) {
    border-color: var(--accent-border) !important;
    background-color: var(--accent-soft) !important;
}
[data-testid="stPopoverBody"] [data-testid="stButton"] button:disabled {
    background-color: var(--disabled-bg) !important;
    color: var(--disabled-text) !important;
}
[data-testid="stExpander"] details,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background-color: var(--surface) !important;
    color: var(--text) !important;
}
[data-testid="stTextInput"] > div,
[data-testid="stTextArea"] > div,
[data-testid="stNumberInput"] > div,
[data-testid="stDateInput"] > div,
[data-testid="stTimeInput"] > div,
[data-testid="stSelectbox"] > div,
[data-testid="stMultiSelect"] > div,
[data-testid="stChatInput"] > div {
    background-color: transparent !important;
}
.asf-alert {
    box-sizing: border-box;
    width: 100%;
    margin: 8px 0;
    padding: 10px 12px;
    border: 1px solid;
    border-radius: 10px;
    color: var(--text) !important;
}
.asf-alert-success {
    background: var(--success-soft) !important;
    border-color: var(--success-border) !important;
    color: var(--success) !important;
}
.asf-alert-info {
    background: var(--info-soft) !important;
    border-color: var(--info-border) !important;
    color: var(--info) !important;
}
.asf-alert-warning {
    background: var(--warning-soft) !important;
    border-color: var(--warning-border) !important;
    color: var(--warning) !important;
}
.asf-alert-danger {
    background: var(--danger-soft) !important;
    border-color: var(--danger-border) !important;
    color: var(--danger) !important;
}
.asf-alert * { color: inherit !important; background: transparent !important; }
[data-testid="stSegmentedControl"] [role="radio"],
[data-testid="stSegmentedControl"] button,
[data-testid="stRadio"] [role="radio"],
[data-testid="stCheckbox"] label,
[data-testid="stToggle"] label {
    background: var(--surface) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
}
[data-testid="stSegmentedControl"] [role="radio"] *,
[data-testid="stSegmentedControl"] button *,
[data-testid="stRadio"] [role="radio"] *,
[data-testid="stCheckbox"] label *,
[data-testid="stToggle"] label * {
    color: inherit !important;
}
[data-testid="stSegmentedControl"] [role="radio"]:hover,
[data-testid="stSegmentedControl"] button:hover,
[data-testid="stRadio"] [role="radio"]:hover,
[data-testid="stCheckbox"] label:hover,
[data-testid="stToggle"] label:hover {
    background: var(--surface-2) !important;
}
[data-testid="stSegmentedControl"] [role="radio"][aria-checked="true"],
[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stRadio"] [role="radio"][aria-checked="true"] {
    background: var(--accent-soft) !important;
    border-color: var(--accent) !important;
    color: var(--accent-strong) !important;
}
[data-testid="stSegmentedControl"] [role="radio"][aria-disabled="true"],
[data-testid="stRadio"] [role="radio"][aria-disabled="true"],
[data-testid="stCheckbox"] input:disabled,
[data-testid="stToggle"] input:disabled {
    background: var(--disabled-bg) !important;
    color: var(--disabled-text) !important;
    opacity: 1 !important;
}
[data-testid="stProgress"] > div,
[data-testid="stProgress"] [role="progressbar"] {
    background: var(--surface-2) !important;
}
[data-testid="stProgress"] [role="progressbar"] > div {
    background: var(--accent) !important;
}
[data-testid="stStatusWidget"],
[data-testid="stToast"] {
    background: var(--surface) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}
[data-testid="stStatusWidget"] *,
[data-testid="stToast"] * {
    color: var(--text) !important;
}
[data-testid="stTextInput"] input:disabled,
[data-testid="stTextArea"] textarea:disabled,
[data-testid="stNumberInput"] input:disabled,
[data-testid="stDateInput"] input:disabled,
[data-testid="stTimeInput"] input:disabled,
[data-testid="stSelectbox"] [aria-disabled="true"] {
    background: var(--disabled-bg) !important;
    color: var(--disabled-text) !important;
    -webkit-text-fill-color: var(--disabled-text) !important;
    opacity: 1 !important;
}

/* Streamlit >= 1.57 renders segmented controls as stButtonGroup. Keep both
   test ids so normal, selected and locked choices remain readable in either
   theme and across supported Streamlit patch versions. */
:is([data-testid="stSegmentedControl"], [data-testid="stButtonGroup"])
[role="radio"][data-variant="segmented_control"] {
    background: var(--surface) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
    opacity: 1 !important;
}
:is([data-testid="stSegmentedControl"], [data-testid="stButtonGroup"])
[role="radio"][data-variant="segmented_control"] * {
    color: inherit !important;
    -webkit-text-fill-color: currentColor !important;
}
:is([data-testid="stSegmentedControl"], [data-testid="stButtonGroup"])
[role="radio"][data-variant="segmented_control"]:is(:disabled, [data-disabled="true"], [aria-disabled="true"]):not([aria-checked="true"]) {
    background: var(--disabled-bg) !important;
    border-color: var(--border-strong) !important;
    color: var(--disabled-text) !important;
}
:is([data-testid="stSegmentedControl"], [data-testid="stButtonGroup"])
[role="radio"][data-variant="segmented_control"]:is([aria-checked="true"], [data-selected="true"]) {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stDateInputField"],
[data-testid="stTimeInputTimeDisplay"] {
    background: var(--input-bg) !important;
    border-color: var(--border-strong) !important;
    color: var(--text) !important;
}
[data-testid="stDateInputField"][data-disabled="true"],
[data-testid="stTimeInputTimeDisplay"][data-disabled="true"] {
    background: var(--disabled-bg) !important;
    border-color: var(--border-strong) !important;
    color: var(--disabled-text) !important;
    opacity: 1 !important;
}
:is([data-testid="stDateInputField"], [data-testid="stTimeInputTimeDisplay"])
:is([role="group"], [role="spinbutton"], span, button, svg) {
    color: inherit !important;
    fill: currentColor !important;
    -webkit-text-fill-color: currentColor !important;
    opacity: 1 !important;
}
[data-testid="stDateInputField"] [data-testid="stDateInputCalendarButton"] {
    background: transparent !important;
    border-color: transparent !important;
}
[data-testid="stDateInputCalendar"],
[data-testid="stDateInputHeaderPickerPopover"],
[data-testid="stDateInputQuickSelectPopover"] {
    background: var(--surface) !important;
    background-color: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stDateInputCalendar"] :is(
    .react-aria-Calendar,
    .react-aria-RangeCalendar,
    .react-aria-CalendarGrid,
    .react-aria-CalendarGridHeader,
    .react-aria-CalendarGridBody,
    header,
    thead,
    tbody,
    tr,
    th,
    td
) {
    background-color: transparent !important;
    color: var(--text) !important;
}
[data-testid="stDateInputCalendar"] :is(button, .react-aria-Button, .react-aria-SelectValue) {
    background-color: transparent !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
}
[data-testid="stDateInputCalendar"] button:hover:not(:disabled) {
    background-color: var(--surface-2) !important;
}
[data-testid="stDateInputCalendar"] svg {
    fill: currentColor !important;
    color: var(--text) !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarHeaderCell {
    color: var(--text-muted) !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell {
    color: var(--text) !important;
    background-color: transparent !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell:is([data-disabled], [data-unavailable], [data-outside-month]) {
    color: var(--text-subtle) !important;
    opacity: 0.65 !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell[data-today]:not([data-outside-month]) {
    text-decoration-color: var(--accent) !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell:not([data-disabled]):not([data-unavailable]):not([data-selected]):is([data-hovered], :hover) {
    background-color: var(--accent-soft) !important;
    box-shadow: inset 0 0 0 1px var(--accent) !important;
    color: var(--text) !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell:is([data-selected], [aria-selected="true"], [data-selection-start], [data-selection-end]) {
    background-color: var(--accent) !important;
    color: var(--on-accent) !important;
}
[data-testid="stDateInputCalendar"] .react-aria-CalendarCell[data-selected]:not([data-selection-start]):not([data-selection-end]) {
    background-color: var(--accent-soft) !important;
    color: var(--accent-strong) !important;
}
:is([data-testid="stDateInputHeaderPickerPopover"], [data-testid="stDateInputQuickSelectPopover"])
:is([role="listbox"], .react-aria-ListBox) {
    background-color: var(--surface) !important;
    color: var(--text) !important;
}
:is([data-testid="stDateInputHeaderPickerPopover"], [data-testid="stDateInputQuickSelectPopover"])
:is([role="option"], .react-aria-ListBoxItem) {
    background-color: transparent !important;
    color: var(--text) !important;
}
:is([data-testid="stDateInputHeaderPickerPopover"], [data-testid="stDateInputQuickSelectPopover"])
:is([role="option"], .react-aria-ListBoxItem):is([data-hovered], [data-focused], :hover) {
    background-color: var(--surface-2) !important;
    color: var(--text) !important;
}
:is([data-testid="stDateInputHeaderPickerPopover"], [data-testid="stDateInputQuickSelectPopover"])
:is([role="option"], .react-aria-ListBoxItem):is([data-selected], [aria-selected="true"]) {
    background-color: var(--accent-soft) !important;
    color: var(--accent-strong) !important;
}
:is([data-testid="stDateInputHeaderPickerPopover"], [data-testid="stDateInputQuickSelectPopover"])
:is([role="option"], .react-aria-ListBoxItem)[data-disabled] {
    color: var(--text-subtle) !important;
}

/* Campus Grid visual system ------------------------------------------------- */
::selection { background: var(--accent); color: var(--on-accent); }
* { scrollbar-color: var(--border-strong) transparent; scrollbar-width: thin; }
*::-webkit-scrollbar { width: 10px; height: 10px; }
*::-webkit-scrollbar-thumb { background: var(--border-strong); border: 3px solid transparent; background-clip: padding-box; }
input, textarea { caret-color: var(--accent); }
:focus-visible { outline: 3px solid var(--accent-border) !important; outline-offset: 3px !important; }
a { color: var(--accent-strong); text-underline-offset: 3px; text-decoration-thickness: 1px; }

[data-testid="stMainBlockContainer"] {
    max-width: 1480px;
    padding: 4.5rem 2.75rem 3.5rem;
}
.st-key-app_brand_row {
    position: relative;
    isolation: isolate;
    width: auto;
    max-width: none;
    margin: 0;
    padding: 18px 0 16px;
    background-color: #13233F !important;
    background-image:
        linear-gradient(rgba(174, 187, 208, 0.055) 1px, transparent 1px),
        linear-gradient(90deg, rgba(174, 187, 208, 0.055) 1px, transparent 1px);
    background-size: 34px 34px;
    box-shadow: 0 0 0 100vmax #13233F;
    clip-path: inset(0 -100vmax);
    border-bottom: 1px solid #334867;
    color: var(--code-text);
}
.st-key-app_brand_row [data-testid="stHorizontalBlock"] { align-items: center; }
.asf-brand-lockup {
    display: flex;
    align-items: center;
    gap: 14px;
    min-height: 54px;
}
.asf-brand-mark {
    display: grid;
    place-items: center;
    flex: 0 0 50px;
    width: 50px;
    height: 50px;
    color: #FFFFFF;
    background: #3157D5;
    border: 1px solid #7897FF;
    border-radius: 10px;
    box-shadow: 0 10px 24px rgba(4, 16, 38, 0.28);
}
.asf-brand-mark svg { width: 30px; height: 30px; }
.asf-brand-copy { min-width: 0; padding-top: 1px; }
.asf-brand-title {
    color: #FFFFFF !important;
    font-size: clamp(1.3rem, 2vw, 1.65rem);
    font-weight: 800;
    line-height: 1.08;
    letter-spacing: -0.035em;
}
.asf-brand-subtitle {
    margin-top: 4px;
    color: #AEBBD0 !important;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.st-key-app_brand_row .st-key-account_popover button,
.st-key-app_brand_row .st-key-llm_provider_popover button {
    min-height: 42px;
    background: #1C2E4B !important;
    border: 1px solid #425878 !important;
    border-radius: 8px !important;
    color: #F5F8FD !important;
    box-shadow: none !important;
}
.st-key-app_brand_row .st-key-account_popover button:hover,
.st-key-app_brand_row .st-key-llm_provider_popover button:hover {
    background: #263A59 !important;
    border-color: #7E96B8 !important;
}
.st-key-app_brand_row .st-key-account_popover button *,
.st-key-app_brand_row .st-key-llm_provider_popover button * { color: inherit !important; }
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_brand_row :is(.st-key-account_popover, .st-key-llm_provider_popover)
button :is([data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] *) {
    color: #F8FAFF !important;
    -webkit-text-fill-color: #F8FAFF !important;
    opacity: 1 !important;
}
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_brand_row :is(.st-key-account_popover, .st-key-llm_provider_popover)
button :is([data-testid="stIconMaterial"], svg) {
    color: #DCE6F5 !important;
    fill: currentColor !important;
    opacity: 1 !important;
}

.st-key-app_navigation {
    position: relative;
    isolation: isolate;
    width: auto;
    max-width: none;
    margin: 0 0 24px;
    padding: 10px 0 14px;
    background: #13233F !important;
    box-shadow: 0 0 0 100vmax #13233F;
    clip-path: inset(0 -100vmax -5px);
    border: 0;
    border-bottom: 5px solid var(--accent);
}
.st-key-app_navigation [data-testid="stHorizontalBlock"] { gap: 10px; }
.st-key-app_navigation button {
    min-height: 40px;
    border-radius: 7px !important;
    font-size: 0.78rem;
    letter-spacing: -0.01em;
}
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_navigation [data-testid="stButton"] button[kind="secondary"] {
    background: transparent !important;
    border-color: #425878 !important;
    color: #C8D3E3 !important;
}
.st-key-app_navigation button[kind="secondary"] * { color: inherit !important; }
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_navigation button[kind="secondary"]
[data-testid="stMarkdownContainer"] :is(p, span) {
    color: #C8D3E3 !important;
    -webkit-text-fill-color: #C8D3E3 !important;
    opacity: 1 !important;
}
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_navigation [data-testid="stButton"] button[kind="secondary"]:hover:not(:disabled) {
    background: #2A4164 !important;
    border-color: #A9BBDA !important;
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
.st-key-app_navigation button[kind="secondary"]:hover:not(:disabled) * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_navigation button[kind="secondary"]:hover:not(:disabled)
[data-testid="stMarkdownContainer"] :is(p, span) {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
body [data-testid="stAppViewContainer"] [data-testid="stMain"]
.st-key-app_navigation [data-testid="stButton"] button[kind="primary"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: var(--on-accent) !important;
    box-shadow: 0 7px 18px rgba(20, 45, 110, 0.25);
}

.asf-status {
    display: inline-flex;
    max-width: 100%;
    margin: 0 8px 10px 0;
    padding: 7px 10px;
    background: var(--surface) !important;
    border: 1px solid var(--border);
    border-radius: 6px;
    color: var(--text-muted);
    font-size: 0.73rem;
    line-height: 1.35;
}
.st-key-asf_step_hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    margin: 10px 0 32px;
    padding: clamp(24px, 4vw, 44px);
    background-color: var(--accent-soft);
    background-image: linear-gradient(var(--border) 1px, transparent 1px), linear-gradient(90deg, var(--border) 1px, transparent 1px);
    background-size: 48px 48px;
    border: 1px solid var(--accent-border);
    border-radius: 10px;
    box-shadow: 0 18px 50px rgba(24, 45, 85, 0.09);
}
.st-key-asf_step_hero::after {
    content: "";
    position: absolute;
    z-index: -1;
    inset: 0 0 auto auto;
    width: 34%;
    height: 8px;
    background: var(--accent);
}
.asf-hero-title {
    max-width: 21ch;
    margin-bottom: 26px;
    color: var(--text-primary);
    font-size: clamp(2.25rem, 4.7vw, 3.8rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1.04;
    text-wrap: balance;
}
.st-key-asf_step_hero [data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 8px;
    box-shadow: 0 12px 34px rgba(24, 45, 85, 0.08);
}
.st-key-asf_step_hero:has(.asf-hero-title-3_workspace) {
    margin-bottom: 24px;
    padding: 24px 28px;
    background-size: 36px 36px;
}
.st-key-asf_step_hero:has(.asf-hero-title-3_workspace) .asf-hero-title {
    max-width: 34ch;
    margin-bottom: 16px;
    font-size: clamp(2rem, 3.4vw, 2.85rem);
    line-height: 1.08;
}
.st-key-asf_step_hero:has(.asf-hero-title-3_workspace) .asf-hero-hourglass {
    width: 58px;
    height: 58px;
    margin: 6px auto;
}
.st-key-asf_step_hero:has(.asf-hero-title-3_workspace) .timer-text {
    margin: 5px 0;
    font-size: clamp(2rem, 3vw, 2.5rem);
}
.asf-hero-primary-stat, .asf-hero-stat {
    letter-spacing: -0.035em;
    font-variant-numeric: tabular-nums;
}
.asf-hero-hourglass { border-radius: 8px; }

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stExpander"],
.asf-chip, .asf-clock-card, .asf-task-card, .asf-tier-card,
.asf-checkout-card, .asf-work-task, .asf-chat-message,
.asf-alert, .asf-feasibility-warning, .asf-feasibility-ok,
.asf-plan-table-wrap { border-radius: 8px; }
[data-testid="stVerticalBlockBorderWrapper"] { box-shadow: 0 10px 30px rgba(24, 45, 85, 0.055); }
[data-testid="stButton"] > button,
[data-testid="stDownloadButton"] > button,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stPopover"] > button,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-testid="stSelectbox"] [role="combobox"] { border-radius: 8px !important; }
[data-testid="stButton"] > button,
[data-testid="stDownloadButton"] > button,
[data-testid="stFormSubmitButton"] > button {
    min-height: 42px;
    font-weight: 700;
    transition: border-color 160ms ease-out, background-color 160ms ease-out, box-shadow 160ms ease-out, transform 160ms ease-out;
}
[data-testid="stButton"] > button:hover:not(:disabled),
[data-testid="stDownloadButton"] > button:hover:not(:disabled),
[data-testid="stFormSubmitButton"] > button:hover:not(:disabled) {
    border-color: var(--accent) !important;
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(24, 45, 85, 0.10);
}

.st-key-workspace_grid { margin-top: 4px; }
.st-key-workspace_grid > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] { align-items: stretch; }
.st-key-workspace_grid > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
    min-width: 0;
    padding: clamp(18px, 2vw, 26px);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    box-shadow: 0 16px 42px rgba(24, 45, 85, 0.07);
}
.st-key-workspace_grid > [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) { background: var(--surface-muted); }
.asf-work-task {
    margin: 12px 0;
    padding: 17px 18px;
    border-radius: 8px;
}
.asf-work-task-active {
    background: var(--accent-soft);
    border: 2px solid var(--accent);
    box-shadow: 0 16px 34px rgba(49, 87, 213, 0.12);
    animation: asf-focus-lane 520ms cubic-bezier(.2,.8,.2,1) both;
}
.asf-work-title { font-size: 1rem; letter-spacing: -0.015em; }
.asf-work-progress, .asf-task-progress-bar { height: 6px; border-radius: 2px; }
.asf-work-progress > div, .asf-task-progress-fill { border-radius: 2px; }
.asf-task-status {
    padding: 4px 7px;
    border: 1px solid currentColor;
    border-radius: 5px;
    font-size: 0.64rem;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
.asf-chat-message { padding: 14px 15px; }
[data-testid="stChatMessage"] { border-radius: 8px !important; box-shadow: none; }
.asf-plan-table th { font-size: 0.69rem; letter-spacing: 0.055em; text-transform: uppercase; }
.asf-tier-card { border-radius: 8px; }
.asf-tier-card-selected { box-shadow: 0 14px 32px rgba(49, 87, 213, 0.10); }
.streak-pill-active, .streak-pill-zero, .streak-pill-dead,
.asf-plan-review-tag { border-radius: 5px; }

@keyframes asf-focus-lane {
    from { box-shadow: 0 5px 12px rgba(49, 87, 213, 0.05); filter: saturate(.86); }
    to { box-shadow: 0 16px 34px rgba(49, 87, 213, 0.12); filter: saturate(1); }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; transition-duration: 0.01ms !important; }
}
@media (max-width: 900px) {
    [data-testid="stMainBlockContainer"] { padding: 4.5rem 1.2rem 2.5rem; }
    .st-key-asf_step_hero { padding: 24px 20px; background-size: 36px 36px; }
    .asf-hero-title { font-size: clamp(2rem, 8vw, 3rem); }
}
@media (max-width: 640px) {
    .asf-brand-subtitle { display: none; }
    .asf-brand-mark { flex-basis: 44px; width: 44px; height: 44px; }
    .asf-brand-mark svg { width: 26px; height: 26px; }
    .st-key-app_brand_row [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    .st-key-app_brand_row [data-testid="stColumn"] { min-width: min(100%, 190px); }
    .st-key-app_navigation { padding-bottom: 12px; }
    .st-key-app_navigation [data-testid="stColumn"] { min-width: calc(50% - 8px); }
    .st-key-app_navigation button { min-height: 44px; font-size: 0.72rem; }
    .asf-task-row { align-items: flex-start; flex-direction: column; }
    .asf-task-row > :last-child { text-align: left; }
    .asf-status { display: block; margin-right: 0; }
}
</style>""".replace("/*__THEME_VARS__*/", f":root {{\n{_theme_vars}\n}}"), unsafe_allow_html=True)

# ------------------------------------------------------------------------------
# QUẢN LÝ PHIÊN NGƯỜI DÙNG
# ------------------------------------------------------------------------------
if "current_user" not in st.session_state:
    st.session_state.current_user = None

LLM_PROVIDER_LABELS = {
    "gemini": "Gemini Free",
    "openai": "ChatGPT",
}
GEMINI_MODEL_OPTIONS = ("auto", *GEMINI_MODELS)
GEMINI_MODEL_LABELS = {
    "auto": "Tự động (3 model Gemini)",
    **{model_name: model_name for model_name in GEMINI_MODELS},
}
configured_provider = os.getenv("LLM_PROVIDER", "gemini").strip().lower()
if "llm_provider" not in st.session_state:
    st.session_state.llm_provider = (
        configured_provider if configured_provider in LLM_PROVIDER_LABELS else "gemini"
    )
if "gemini_model" not in st.session_state:
    st.session_state.gemini_model = "auto"
set_runtime_provider(st.session_state.llm_provider)
set_runtime_gemini_model(st.session_state.gemini_model)


def _default_timer_state():
    return {
        "mode": "pomodoro",
        "status": "idle",
        "total_seconds": POMODORO_MINUTES * 60,
        "pomodoro_seconds": POMODORO_MINUTES * 60,
        "daily_budget_seconds": 90 * 60,
        "end_ts": None,
        "remaining_seconds": POMODORO_MINUTES * 60,
        "credited_seconds": 0,
        "free_study_minutes": 0,
    }


def _display_task_date(task):
    task_date = scheduled_date_for_task(
        task,
        current_study_date(
            day_offset=st.session_state.get("today_offset_days", 0)
        ),
    )
    return task_date.strftime("%d/%m")


def _normalized_timer_state(value):
    timer = _default_timer_state()
    if isinstance(value, dict):
        timer.update(value)
    if timer.get("mode") not in {"pomodoro", "daily_budget"}:
        timer["mode"] = "pomodoro"
    if timer.get("status") not in {"idle", "running", "paused", "finished"}:
        timer["status"] = "idle"
    for key in ("total_seconds", "remaining_seconds", "credited_seconds"):
        try:
            timer[key] = max(0, float(timer.get(key, 0)))
        except (TypeError, ValueError):
            timer[key] = 0
    try:
        timer["end_ts"] = float(timer["end_ts"]) if timer.get("end_ts") is not None else None
    except (TypeError, ValueError):
        timer["end_ts"] = None
        timer["status"] = "idle"
    if timer["status"] == "running" and timer["end_ts"] is None:
        timer["status"] = "idle"
        timer["remaining_seconds"] = timer["total_seconds"]
    return timer


def persist_current_user_state():
    if st.session_state.current_user:
        started = perf_counter()
        save_user_data(
            user_id=st.session_state.current_user["id"],
            streak_days=st.session_state.streak_days,
            streak_lit=st.session_state.streak_lit,
            target_tier=st.session_state.target_tier,
            deadline_date=st.session_state.deadline_date,
            daily_time_budget=st.session_state.daily_time_budget,
            sections=st.session_state.sections,
            schedule=st.session_state.schedule,
            simulated_overdue=st.session_state.simulated_overdue,
            step=st.session_state.step,
            deadline_time=st.session_state.deadline_time,
            study_branch=st.session_state.study_branch,
            study_status=st.session_state.study_status,
            document_text=st.session_state.get("document_text", ""),
            timer_state=st.session_state.get("timer_state", {}),
            streak_last_credited_day=st.session_state.get("streak_last_credited_day"),
            document_title=st.session_state.get("document_title", ""),
            assignment_text=st.session_state.get("assignment_text", ""),
            plan_confirmed=st.session_state.get("plan_confirmed", False),
            start_date=st.session_state.get("start_date", current_study_date()),
        )
        log.info("persist_current_user_state_seconds=%.3f", perf_counter() - started)


def _get_review_questions_cached(sections, count):
    cached = get_review_questions(sections, count)
    if cached is not None:
        return {
            "questions": cached,
            "automatic_fallback": False,
            "cache_hit": True,
        }
    result = gateway.generate_review_questions(sections, count)
    questions = result.get("questions") or []
    put_review_questions(
        sections,
        questions,
        warning=result.get("warning"),
        automatic_fallback=result.get("automatic_fallback", False),
    )
    return result


def _generate_and_build_review_schedule(
    sections,
    question_count,
    target_tier,
    daily_minutes,
    current_deadline,
    start_date,
    now,
):
    question_result = (
        _get_review_questions_cached(sections, question_count)
        if question_count else {"questions": []}
    )
    review_questions = question_result.get("questions") or []
    planned_schedule = gateway.build_plan_schedule(
        sections,
        target_tier,
        daily_minutes,
        deadline_at=current_deadline,
        start_date=start_date,
        review_questions=review_questions,
        review_sections=sections,
        now=now,
    )
    return question_result, planned_schedule

def _difficulty_label(value):
    return difficulty_to_display(value)

def _normalize_saved_sections(sections):
    normalized = []
    for index, item in enumerate(sections or []):
        if not isinstance(item, dict):
            continue
        section = dict(item)
        section["title"] = normalize_title_case(section.get("title", ""))
        section.setdefault("id", index + 1)
        section.setdefault("pages", "Chưa xác định")
        section.setdefault("key_points", [])
        section["difficulty"] = _difficulty_label(section.get("difficulty"))
        try:
            section["duration"] = max(1, int(float(section.get("duration") or 15)))
        except (TypeError, ValueError):
            section["duration"] = 15
        section["deducted"] = bool(section.get("deducted", False))
        quiz = section.get("quiz")
        if not isinstance(section.get("quizzes"), list):
            section["quizzes"] = [quiz] if isinstance(quiz, dict) and quiz.get("question") else []
        section["quiz"] = section["quizzes"][0] if section["quizzes"] else []
        normalized.append(section)
    return normalized

def _parse_time(value):
    try:
        return datetime.datetime.strptime(str(value), "%H:%M").time()
    except (TypeError, ValueError):
        return datetime.time(23, 59)


def _safe_date_input_value(key, fallback, minimum):
    """Keep persisted Streamlit widget state inside the current valid range."""
    value = st.session_state.get(key, fallback)
    if isinstance(value, datetime.datetime):
        value = value.date()
    if not isinstance(value, datetime.date):
        value = fallback
    if value < minimum:
        value = minimum
    st.session_state[key] = value
    return value


def _initialize_authenticated_user(user):
    st.session_state.current_user = user
    user_data = load_user_data(user["id"])
    if user_data:
        st.session_state.active_plan_id = user_data.get("plan_id")
        for key in (
            "streak_days", "streak_lit", "target_tier", "deadline_date",
            "start_date", "daily_time_budget", "sections", "schedule",
            "simulated_overdue", "step", "study_branch", "study_status",
            "document_text", "document_title", "assignment_text",
            "streak_last_credited_day",
        ):
            if key in user_data:
                st.session_state[key] = user_data[key]
        st.session_state.deadline_time = _parse_time(user_data.get("deadline_time"))
        st.session_state.daily_time_budget_minutes = min(
            180, max(15, int(round(float(user_data["daily_time_budget"]) * 60 / 15) * 15))
        )
        st.session_state.sections = _normalize_saved_sections(user_data["sections"])
        st.session_state.plan_confirmed = bool(user_data.get("plan_confirmed", False))
        st.session_state.timer_state = _normalized_timer_state(user_data.get("timer_state", {}))
    else:
        st.session_state.active_plan_id = None
        st.session_state.streak_days = 0
        st.session_state.streak_lit = False
        st.session_state.target_tier = "tier_2"
        st.session_state.deadline_date = current_study_date() + datetime.timedelta(days=3)
        st.session_state.start_date = current_study_date()
        st.session_state.deadline_time = datetime.time(23, 59)
        st.session_state.daily_time_budget = 1.5
        st.session_state.daily_time_budget_minutes = 90
        st.session_state.sections = []
        st.session_state.schedule = []
        st.session_state.plan_confirmed = False
        st.session_state.simulated_overdue = False
        st.session_state.step = "1_input"
        st.session_state.study_branch = "theory"
        st.session_state.study_status = "new"
        st.session_state.document_text = ""
        st.session_state.document_title = ""
        st.session_state.assignment_text = ""
        st.session_state.streak_last_credited_day = None
        st.session_state.timer_state = _default_timer_state()
    status_values = {"new": "Mới học (0%)", "continue": "Học tiếp", "review": "Ôn lại lỗ hổng"}
    st.session_state.study_status_selector = status_values.get(
        st.session_state.study_status, "Mới học (0%)"
    )
    st.session_state.study_branch_selector = (
        "Nhánh B: chạy deadline"
        if st.session_state.study_branch == "deadline"
        else "Nhánh A: học lý thuyết"
    )
    st.session_state.deadline_date_ui = st.session_state.deadline_date
    st.session_state.start_date_ui = st.session_state.start_date
    st.session_state.deadline_time_ui = st.session_state.deadline_time
    st.session_state.budget_minutes_ui = st.session_state.daily_time_budget_minutes
    st.session_state.timer_mode_selector = (
        "Theo quỹ ngày" if st.session_state.timer_state["mode"] == "daily_budget"
        else f"Pomodoro {POMODORO_MINUTES} phút"
    )
    st.session_state.assistant_messages = []
    st.session_state.document_title_input = st.session_state.document_title
    st.session_state.document_text_input = ""
    st.session_state.assignment_text_input = st.session_state.assignment_text


def _clear_plan_widget_state(plan_id):
    """Clear transient widget values before loading another plan."""
    prefixes = (
        "review_answer_", "review_submit_", "review_form_", "review_redo_",
        "diagnostic_", "credit_10_",
        "checkout_task_", "checkout_answer_", "checkout_confirm_",
        "checkout_free_", "verbal_", "roadmap_quiz_",
        "assistant_", "chat_", "study_uploaded_file", "document_title_input",
        "document_text_input", "assignment_text_input", "draft_text_input",
        "reader_",
        "start_date_ui", "deadline_date_ui", "deadline_time_ui",
        "budget_minutes_ui", "study_branch_selector", "study_status_selector",
        "timer_", "hourglass_", "tier_select_", "confirm_study_goal",
    )
    for key in list(st.session_state.keys()):
        if any(str(key).startswith(prefix) for prefix in prefixes):
            st.session_state.pop(key, None)
    if plan_id is not None:
        st.session_state.pop(f"p{plan_id}_assistant_messages", None)


def switch_plan(plan_id):
    """Persist the current plan, activate one plan, clear stale widgets and load it."""
    current_user = st.session_state.current_user
    if not current_user:
        return
    old_plan_id = st.session_state.get("active_plan_id")
    if old_plan_id == plan_id:
        return
    persist_current_user_state()
    set_active_plan(current_user, plan_id, db_path=auth_db_module.DB_PATH)
    _clear_plan_widget_state(old_plan_id)
    _initialize_authenticated_user(current_user)
    st.session_state.plan_switch_notice = "Đã chuyển kế hoạch."


nav_options = [
    ("1_input", "01. Roadmap & Khấu trừ"),
    ("2_feasibility", "02. Cổng kiểm tra tải & mục tiêu"),
    ("3_workspace", "03. Không gian làm việc"),
    ("4_discipline", "04. Nghiệm thu & chuyển xám"),
]


def render_app_header():
    current_user = st.session_state.current_user
    with st.container(key="app_brand_row"):
        brand_cols = st.columns([3.4, 1.4, 1.3] if current_user else [4, 1.3])
        with brand_cols[0]:
            st.markdown(
                '<div class="asf-brand-lockup">'
                '<div class="asf-brand-mark" aria-hidden="true">'
                '<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">'
                '<path d="M5 8.5C8.4 8.1 12.1 9 16 11.4V25C12.3 22.7 8.6 21.8 5 22.3V8.5Z" '
                'stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
                '<path d="M27 8.5C23.6 8.1 19.9 9 16 11.4V25C19.7 22.7 23.4 21.8 27 22.3V8.5Z" '
                'stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
                '<path d="M10 6L11 3.8L12 6L14.2 7L12 8L11 10.2L10 8L7.8 7L10 6Z" fill="currentColor"/>'
                '<path d="M8.5 13C10.5 13.1 12.1 13.6 13.5 14.4M8.5 16.5C10.5 16.6 12.1 17.1 13.5 17.9" '
                'stroke="currentColor" stroke-width="1.4" stroke-linecap="round" opacity=".72"/>'
                '<path d="M23.5 13C21.5 13.1 19.9 13.6 18.5 14.4M23.5 16.5C21.5 16.6 19.9 17.1 18.5 17.9" '
                'stroke="currentColor" stroke-width="1.4" stroke-linecap="round" opacity=".72"/>'
                '</svg></div>'
                '<div class="asf-brand-copy">'
                '<div class="asf-brand-title">Adaptive Study Flow</div>'
                '<div class="asf-brand-subtitle">Không gian học tập thích ứng</div>'
                '</div></div>',
                unsafe_allow_html=True,
            )
        if current_user:
            with brand_cols[1]:
                selected_provider = st.session_state.get("llm_provider", "gemini")
                provider_label = LLM_PROVIDER_LABELS.get(selected_provider, "Chọn AI")
                with st.popover(
                    provider_label,
                    icon=":material/smart_toy:",
                    key="llm_provider_popover",
                    use_container_width=True,
                ):
                    st.markdown("**AI xử lý nội dung**")
                    selected_provider = st.segmented_control(
                        "Chọn nhà cung cấp AI",
                        options=list(LLM_PROVIDER_LABELS),
                        format_func=LLM_PROVIDER_LABELS.get,
                        key="llm_provider",
                        label_visibility="collapsed",
                    ) or "gemini"
                    set_runtime_provider(selected_provider)
                    if selected_provider == "gemini":
                        selected_gemini_model = st.selectbox(
                            "Model Gemini",
                            options=list(GEMINI_MODEL_OPTIONS),
                            format_func=lambda item: GEMINI_MODEL_LABELS.get(item, item),
                            key="gemini_model",
                        )
                        set_runtime_gemini_model(selected_gemini_model)
                        if selected_gemini_model == "auto":
                            st.caption("Tự thử 3 model Gemini theo thứ tự · free tier nếu project đủ điều kiện")
                        else:
                            st.caption(f"Ưu tiên {selected_gemini_model} · tự chuyển model khác nếu lỗi")
                        key_variable = "GEMINI_API_KEY"
                    else:
                        st.caption("GPT-6 Luna · OpenAI tính phí API riêng")
                        key_variable = "OPENAI_API_KEY"
                    if os.getenv(key_variable, "").strip():
                        st.caption(f"Đã nhận cấu hình {key_variable}")
                    else:
                        ui_alert(
                            "warning",
                            f"Chưa có {key_variable} trong file .env.",
                        )
        with brand_cols[-1]:
            account_label = (
                str(current_user.get("username") or "Tài khoản")
                if current_user else "Đăng nhập"
            )
            with st.popover(
                account_label,
                icon=":material/person:",
                key="account_popover",
                use_container_width=True,
            ):
                if current_user:
                    st.markdown(f"**{html.escape(current_user['full_name'])}**")
                    st.caption(f"@{html.escape(current_user['username'])}")
                    user_plans = list_plans(current_user, db_path=auth_db_module.DB_PATH)
                    pending = st.session_state.get("plan_delete_pending", {})
                    now = time.time()
                    pending = {
                        str(plan_id): stamp for plan_id, stamp in pending.items()
                        if now - stamp <= 10
                    }
                    st.session_state.plan_delete_pending = pending
                    st.markdown("**Kế hoạch học tập**")
                    for plan in user_plans:
                        plan_id = plan["id"]
                        status = plan_status(
                            {
                                **plan,
                                "start_date": plan.get("start_date"),
                                "schedule": json.loads(plan.get("schedule_json") or "[]"),
                            },
                            current_study_date(),
                        )
                        card = st.container(key=f"plan_card_{plan_id}")
                        with card:
                            plan_cols = st.columns([4, 0.8])
                            with plan_cols[0]:
                                marker = " · Đang dùng" if plan_id == st.session_state.get("active_plan_id") else ""
                                if st.button(
                                    f"{plan['name']}{marker}",
                                    key=f"plan_switch_{plan_id}",
                                    use_container_width=True,
                                    help=f"Trạng thái: {status}",
                                ):
                                    switch_plan(plan_id)
                                    st.rerun()
                                st.caption(status)
                            with plan_cols[1]:
                                if str(plan_id) in pending:
                                    if st.button(
                                        "Xác nhận xóa?",
                                        key=f"plan_delete_confirm_{plan_id}",
                                        use_container_width=True,
                                    ):
                                        delete_plan(
                                            current_user,
                                            plan_id,
                                            db_path=auth_db_module.DB_PATH,
                                        )
                                        st.session_state.plan_delete_pending.pop(str(plan_id), None)
                                        _initialize_authenticated_user(current_user)
                                        st.rerun()
                                elif st.button(
                                    "",
                                    key=f"plan_delete_{plan_id}",
                                    icon=":material/delete:",
                                    help="Xóa kế hoạch",
                                    use_container_width=True,
                                ):
                                    st.session_state.plan_delete_pending[str(plan_id)] = time.time()
                                    st.rerun()
                    if st.button(
                        "",
                        key="plan_add",
                        icon=":material/add:",
                        help="Thêm kế hoạch",
                        disabled=not can_add_plan(
                            current_user["id"],
                            current_study_date(),
                            db_path=auth_db_module.DB_PATH,
                        )[0],
                        use_container_width=True,
                    ):
                        st.session_state.plan_add_open = True
                    can_add, add_message = can_add_plan(
                        current_user["id"],
                        current_study_date(),
                        db_path=auth_db_module.DB_PATH,
                    )
                    if not can_add:
                        st.caption(add_message)
                    if st.session_state.get("plan_add_open"):
                        default_name = f"Kế hoạch {len(user_plans) + 1}"
                        new_plan_quota = max_quota_for(
                            user_plans,
                            current_study_date(),
                            current_study_date() + datetime.timedelta(days=3),
                        )
                        st.text_input(
                            "Tên kế hoạch mới",
                            value=default_name,
                            max_chars=40,
                            key="plan_new_name",
                        )
                        if st.button("Tạo", key="plan_create", use_container_width=True):
                            try:
                                new_plan = create_plan(
                                    current_user,
                                    st.session_state.plan_new_name,
                                    db_path=auth_db_module.DB_PATH,
                                    daily_time_budget=(
                                        min(90, new_plan_quota) // 15 * 15
                                    ) / 60,
                                    start_date=current_study_date(),
                                )
                                set_active_plan(
                                    current_user,
                                    new_plan["id"],
                                    db_path=auth_db_module.DB_PATH,
                                )
                                st.session_state.plan_add_open = False
                                _initialize_authenticated_user(current_user)
                                st.rerun()
                            except ValueError as error:
                                ui_alert("danger", str(error))
                    st.markdown("---")
                    if current_user.get("role") == "admin" and st.button(
                        "Cổng quản trị", key="account_admin_portal", use_container_width=True
                    ):
                        st.session_state.step = "admin_portal"
                        persist_current_user_state()
                        st.rerun()
                    if st.button("Đăng xuất", key="account_logout", use_container_width=True):
                        persist_current_user_state()
                        revoke_auth_session(st.session_state.get("remembered_session_token"))
                        cookie_controller.remove(COOKIE_NAME)
                        st.session_state.pop("remembered_session_token", None)
                        st.session_state.current_user = None
                        st.rerun()
                else:
                    ui_alert("info", "Đăng nhập để tiếp tục học tập.")

    if current_user:
        active_plan = get_active_plan(
            current_user,
            db_path=auth_db_module.DB_PATH,
        )
        if active_plan:
            st.markdown(
                f'<div class="asf-caption">Kế hoạch: <strong>{html.escape(active_plan["name"])}</strong></div>',
                unsafe_allow_html=True,
            )
        nav_icons = {
            "1_input": ":material/layers:",
            "2_feasibility": ":material/shield:",
            "3_workspace": ":material/schedule:",
            "4_discipline": ":material/check_box:",
        }
        nav_labels = {
            "1_input": "1. Roadmap",
            "2_feasibility": "2. Mục tiêu",
            "3_workspace": "3. Làm việc",
            "4_discipline": "4. Nghiệm thu",
        }
        with st.container(key="app_navigation"):
            nav_cols = st.columns([1, 1, 1, 1, 1.35])
            for column, (step_key, _) in zip(nav_cols[:4], nav_options):
                with column:
                    if st.button(
                        nav_labels[step_key],
                        key=f"app_nav_{step_key}",
                        icon=nav_icons[step_key],
                        type="primary" if st.session_state.step == step_key else "secondary",
                        use_container_width=True,
                        help=nav_labels[step_key],
                    ):
                        st.session_state.step = step_key
                        persist_current_user_state()
                        st.rerun()
            with nav_cols[4]:
                dark_mode = st.session_state.get("dark_mode", False)
                if st.button(
                    "Chế độ sáng" if dark_mode else "Chế độ tối (giảm mỏi mắt)",
                    key="dark_mode_toggle",
                    icon=":material/light_mode:" if dark_mode else ":material/dark_mode:",
                    use_container_width=True,
                ):
                    st.session_state.dark_mode = not dark_mode
                    st.rerun()

# Khôi phục phiên từ cookie sau khi Streamlit tạo session mới do reload trang.
if st.session_state.current_user is None:
    remembered_token = st.session_state.get("remembered_session_token")
    if not remembered_token:
        remembered_token = cookie_controller.get(COOKIE_NAME)
    remembered_user = get_user_by_session(remembered_token)
    if remembered_user:
        st.session_state.remembered_session_token = remembered_token
        _initialize_authenticated_user(remembered_user)

# ==============================================================================
# MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ
# ==============================================================================
if st.session_state.current_user is None:
    render_app_header()

    _, c_auth, _ = st.columns([1, 1.1, 1])
    with c_auth:
        with st.container(border=True):
            tab_login, tab_register = st.tabs(["Đăng nhập", "Đăng ký tài khoản"])

            with tab_login:
                with st.form("login_form"):
                    login_username = st.text_input("Tên đăng nhập:", placeholder="Nhập tên đăng nhập...")
                    login_password = st.text_input("Mật khẩu:", type="password", placeholder="Nhập mật khẩu...")
                    submit_login = st.form_submit_button("Đăng nhập", type="primary", use_container_width=True)

                    if submit_login:
                        success, res = login_user(login_username, login_password)
                        if success:
                            _initialize_authenticated_user(res)
                            st.session_state.remembered_session_token = create_auth_session(res["id"])
                            cookie_controller.set(
                                COOKIE_NAME,
                                st.session_state.remembered_session_token,
                                max_age=30 * 24 * 60 * 60,
                                expires=datetime.datetime.now()
                                + datetime.timedelta(days=30),
                                same_site="lax",
                            )
                            ui_alert("success", f"Xác thực thành công: {res['full_name']}")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            ui_alert("danger", res)

            with tab_register:
                with st.form("register_form"):
                    reg_fullname = st.text_input("Họ và tên:", placeholder="Nhập họ và tên...")
                    reg_username = st.text_input("Tên đăng nhập mới:", placeholder="Tên tài khoản không dấu...")
                    reg_pwd = st.text_input("Mật khẩu:", type="password", placeholder="Tối thiểu 6 ký tự...")
                    reg_pwd_confirm = st.text_input("Xác nhận mật khẩu:", type="password", placeholder="Nhập lại mật khẩu...")
                    submit_reg = st.form_submit_button("Tạo tài khoản", type="primary", use_container_width=True)

                    if submit_reg:
                        if reg_pwd != reg_pwd_confirm:
                            ui_alert("danger", "Mật khẩu xác nhận không trùng khớp.")
                        else:
                            success, msg = register_user(reg_username, reg_pwd, reg_fullname)
                            if success:
                                ui_alert("success", msg)
                            else:
                                ui_alert("danger", msg)
    st.stop()


# ==============================================================================
# GIAO DIỆN CHÍNH KHI ĐÃ ĐĂNG NHẬP
# ==============================================================================
if "timer_state" not in st.session_state:
    st.session_state.timer_state = _default_timer_state()
else:
    st.session_state.timer_state = _normalized_timer_state(st.session_state.timer_state)
if "daily_time_budget_minutes" not in st.session_state:
    st.session_state.daily_time_budget_minutes = min(
        180,
        max(15, int(round(float(st.session_state.daily_time_budget) * 60 / 15) * 15)),
    )
if "document_text" not in st.session_state:
    st.session_state.document_text = ""
if "document_title" not in st.session_state:
    st.session_state.document_title = ""
if "assignment_text" not in st.session_state:
    st.session_state.assignment_text = ""
if "assignment_text_input" not in st.session_state:
    st.session_state.assignment_text_input = st.session_state.assignment_text
if "streak_last_credited_day" not in st.session_state:
    st.session_state.streak_last_credited_day = None
if "schedule" not in st.session_state or st.session_state.schedule is None:
    st.session_state.schedule = []
if "plan_confirmed" not in st.session_state:
    st.session_state.plan_confirmed = False
if "start_date" not in st.session_state:
    st.session_state.start_date = current_study_date()
if "today_offset_days" not in st.session_state:
    st.session_state.today_offset_days = 0
if "start_date_ui" not in st.session_state:
    st.session_state.start_date_ui = st.session_state.start_date

def get_streak_badge_html():
    if st.session_state.simulated_overdue:
        return '<span class="streak-pill-dead">Chuỗi gián đoạn: 0 ngày</span>'
    elif st.session_state.streak_lit and st.session_state.streak_days > 0:
        if st.session_state.streak_days == 1:
            return '<span class="streak-pill-active">Ngày 1: thắp chuỗi</span>'
        else:
            return f'<span class="streak-pill-active">Chuỗi kỷ luật: {st.session_state.streak_days} ngày liên tiếp</span>'
    else:
        return '<span class="streak-pill-zero">Chuỗi học tập: 0 ngày</span>'


def _timer_remaining_seconds(timer, now_ts=None):
    now_ts = time.time() if now_ts is None else now_ts
    if timer["status"] == "running" and timer.get("end_ts") is not None:
        return max(0.0, timer["end_ts"] - now_ts)
    if timer["status"] == "paused":
        return max(0.0, timer["remaining_seconds"])
    return max(0.0, timer["total_seconds"])


def _credit_elapsed_timer_minutes(timer):
    elapsed_seconds = max(
        0.0,
        timer["total_seconds"] - _timer_remaining_seconds(timer),
    )
    elapsed_whole_minutes = int(elapsed_seconds // 60)
    already_credited_minutes = int(timer["credited_seconds"] // 60)
    new_minutes = max(0, elapsed_whole_minutes - already_credited_minutes)
    today = current_study_date(
        day_offset=st.session_state.today_offset_days
    )
    today_tasks = tasks_for_study_date(st.session_state.schedule, today)
    overflow = credit_minutes(today_tasks, new_minutes)
    timer["credited_seconds"] = elapsed_whole_minutes * 60
    return overflow


def _refresh_study_schedule():
    if not st.session_state.plan_confirmed:
        return
    current = st.session_state.schedule
    schedule_start = st.session_state.start_date
    deadline_at = datetime.datetime.combine(
        st.session_state.deadline_date, st.session_state.deadline_time
    )
    existing_review_tasks = [
        task for task in current
        if isinstance(task, dict) and task.get("task_type") == "review"
    ]
    review_questions = []
    seen_question_ids = set()
    for task in existing_review_tasks:
        for question in task.get("review_questions", []):
            if not isinstance(question, dict):
                continue
            question_id = str(question.get("id") or "")
            if question_id not in seen_question_ids:
                review_questions.append(question)
                seen_question_ids.add(question_id)
    if not existing_review_tasks:
        study_preview = build_schedule(
            st.session_state.sections,
            st.session_state.target_tier,
            int(st.session_state.daily_time_budget_minutes),
            start_date=schedule_start,
        )
        review_capacity = review_day_capacity(
            study_preview,
            deadline_at,
            now=current_study_datetime(
                day_offset=st.session_state.today_offset_days
            ),
            start_date=schedule_start,
        )
        question_count = (
            review_capacity["review_days"]
            * review_question_count(st.session_state.daily_time_budget_minutes)
        )
        if question_count:
            with st.spinner(
                "Đang tạo câu hỏi ôn tập từ tài liệu, có thể mất vài chục giây..."
            ):
                generated = _get_review_questions_cached(
                    st.session_state.sections, question_count
                )
            review_questions = generated.get("questions") or []
            if generated.get("automatic_fallback"):
                st.session_state.review_question_notice = (
                    "warning",
                    "Đang dùng bộ câu hỏi tạo tự động.",
                )
            if generated.get("warning"):
                st.session_state.review_question_notice = (
                    "warning",
                    f"Đang dùng bộ câu hỏi tạo tự động. {generated['warning']}",
                )
    incorrect_question_ids = [
        question_id
        for task in existing_review_tasks
        for question_id in task.get("incorrect_question_ids", [])
    ]
    rebuilt = gateway.build_plan_schedule(
        st.session_state.sections,
        st.session_state.target_tier,
        int(st.session_state.daily_time_budget_minutes),
        deadline_at=deadline_at,
        previous_schedule=current,
        start_date=schedule_start,
        review_questions=review_questions,
        incorrect_question_ids=incorrect_question_ids,
        review_sections=st.session_state.sections,
        now=current_study_datetime(day_offset=st.session_state.today_offset_days),
        allow_past_start=True,
    )
    if isinstance(rebuilt, dict) and rebuilt.get("error"):
        st.session_state.schedule_error = rebuilt["error"]
        return
    st.session_state.pop("schedule_error", None)
    if st.session_state.simulated_overdue:
        rebuilt = apply_overdue(
            rebuilt,
            now=current_study_datetime(
                day_offset=st.session_state.today_offset_days
            ),
            simulated_overdue=True,
            start_date=st.session_state.start_date,
        )
        timer = st.session_state.timer_state
        timer.update({
            "status": "idle",
            "end_ts": None,
            "remaining_seconds": timer["total_seconds"],
            "credited_seconds": 0,
        })
    if rebuilt != current or not is_current_schedule(current):
        st.session_state.schedule = rebuilt
        persist_current_user_state()


def _answer_assistant_question(question):
    history = [
        {"role": msg.get("role"), "text": msg.get("text")}
        for msg in st.session_state.get("assistant_messages", [])[:-1]
        if isinstance(msg, dict)
        and msg.get("role") in {"user", "assistant"}
        and msg.get("text")
    ][-6:]
    result = gateway.ask_assistant(
        question,
        sections=st.session_state.sections,
        assignment_text=st.session_state.get("assignment_text", ""),
        history=history or None,
    )
    if result.get("error"):
        return {
            "text": "Trợ lý tạm thời chưa phản hồi, thử lại sau",
            "refused": False,
            "found": False,
            "mode": "lookup",
            "reason": "unavailable",
            "source_pages": "",
            "unavailable": True,
        }
    return {
        "text": str(result.get("answer", "")),
        "refused": bool(result.get("refused")),
        "found": bool(result.get("found")),
        "mode": str(result.get("mode") or "lookup"),
        "reason": str(result.get("reason") or "none"),
        "source_pages": str(result.get("source_pages") or ""),
        "sources": result.get("sources") or [],
        "unavailable": False,
    }


def _mark_task_checked_out(task, section, quiz_id=None):
    task["status"] = "completed"
    task["checkout_verified"] = True
    if quiz_id:
        used = section.setdefault("checkout_used_questions", [])
        if quiz_id not in used:
            used.append(quiz_id)
    previous_streak_days = st.session_state.streak_days
    streak = update_streak_after_checkout(
        st.session_state.schedule,
        task.get("id"),
        st.session_state.streak_days,
        st.session_state.streak_lit,
        st.session_state.streak_last_credited_day,
        start_date=st.session_state.start_date,
        now=current_study_datetime(
            day_offset=st.session_state.today_offset_days
        ),
    )
    (
        st.session_state.streak_days,
        st.session_state.streak_lit,
        st.session_state.streak_last_credited_day,
    ) = streak
    if streak[0] > previous_streak_days:
        task["checkout_success_message"] = (
            "Ngày 1: thắp chuỗi thành công"
            if streak[0] == 1
            else f"Chuỗi kỷ luật: {streak[0]} ngày liên tiếp"
        )
    timer = st.session_state.timer_state
    if timer.get("status") in {"running", "paused", "finished"}:
        if timer.get("status") == "running":
            timer["remaining_seconds"] = _timer_remaining_seconds(timer)
        timer["daily_budget_seconds"] = int(st.session_state.daily_time_budget_minutes) * 60
        timer["pomodoro_seconds"] = POMODORO_MINUTES * 60
        finish_timer_session(timer, st.session_state.schedule, "checkout")
        st.session_state.timer_mode_selector = (
            "Theo quỹ ngày" if timer["mode"] == "daily_budget" else "Pomodoro"
        )
        st.session_state.timer_notice = "Đã nghiệm thu, đồng hồ đã đặt lại."
    persist_current_user_state()


def _render_review_question(task, question, key, question_index):
    st.markdown(f"**Câu {question_index + 1}.** {html.escape(str(question.get('question') or ''))}")
    st.caption(f"Nguồn: {question.get('source') or 'Tài liệu'}")
    if question.get("type") == "fill_blank":
        return st.text_input(
            "Nhập đáp án",
            key=f"{key}_answer",
        )
    return st.radio(
        "Chọn một đáp án",
        options=question.get("options") or [],
        index=None,
        key=f"{key}_answer",
    )


def _render_review_task(task, already_checked_out, is_dead):
    questions = task.get("review_questions") or []
    if not questions:
        ui_alert("danger", "Ngày ôn tập chưa có câu hỏi được lưu. Hãy tái lập lịch để tạo bộ câu hỏi.")
        return
    session = task.setdefault("review_session", {})
    for legacy_key in (
        "index", "attempts", "responses", "retry_token",
        "retry_started", "retry_index", "retry_results", "retry_completed",
    ):
        session.pop(legacy_key, None)
    attempt_no = int(session.get("attempt_no", 0) or 0)

    if already_checked_out:
        result = task.get("review_result") or {}
        ui_alert("success",
            f'Đã hoàn thành bài ôn tập · Điểm: '
            f'{fmt_mono(f"{result.get("score", 0)}/{result.get("total", len(questions))}")}'
        )
        for detail in result.get("details", []):
            if detail.get("correct"):
                continue
            st.markdown(
                f'**Câu hỏi:** {html.escape(str(detail.get("question", "")))}<br>'
                f'**Đáp án đúng:** {html.escape(str(detail.get("correct_answer", "")))}<br>'
                f'{html.escape(str(detail.get("explanation", "")))}<br>'
                f'<span class="asf-caption">Nguồn: {html.escape(str(detail.get("source", "")))}</span>',
                unsafe_allow_html=True,
            )
        return

    if is_dead:
        return
    total = len(questions)
    pass_threshold = review_pass_threshold(total)
    last_score = session.get("last_score")
    if last_score is not None:
        incorrect_indexes = session.get("incorrect_indexes") or []
        st.markdown(
            f"**Điểm: {last_score}/{total} · Chưa đạt "
            f"(cần tối thiểu {pass_threshold}/{total})**"
        )
        st.caption(
            "Câu sai: " + ", ".join(str(index) for index in incorrect_indexes)
        )
        if st.button(
            "Làm lại",
            key=f"review_redo_all_{task['id']}_{attempt_no}",
        ):
            session["attempt_no"] = attempt_no + 1
            session.pop("last_score", None)
            session.pop("incorrect_indexes", None)
            persist_current_user_state()
            st.rerun()
        return
    form_key = f"review_form_{task['id']}_{attempt_no}"
    answers = []
    with st.form(form_key):
        for index, question in enumerate(questions):
            answers.append(
                _render_review_question(
                    task, question, f"{form_key}_{index}", index
                )
            )
        submitted = st.form_submit_button(
            "Nộp bài",
            type="primary",
            use_container_width=True,
        )
    if not submitted:
        return

    try:
        details = []
        for question, answer in zip(questions, answers):
            correct = grade_review_question(question, answer)
            details.append({
                "correct": correct,
                "question": question.get("question", ""),
                "correct_answer": (
                    (question.get("accepted_answers") or [""])[0]
                    if question.get("type") == "fill_blank"
                    else question.get("correct_answer", "")
                ),
                "explanation": question.get("explanation", ""),
                "source": question.get("source", ""),
            })
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        ui_alert("danger", f"Không thể chấm bài: {exc}")
        return
    score = sum(bool(detail["correct"]) for detail in details)
    if score >= pass_threshold:
        task["review_result"] = {
            "score": score,
            "total": total,
            "passed": True,
            "details": details,
        }
        task["incorrect_question_ids"] = [
            str(question.get("id") or index)
            for index, (question, detail) in enumerate(zip(questions, details))
            if not detail["correct"]
        ]
        _mark_task_checked_out(task, {})
        st.rerun()
    session["last_score"] = score
    session["incorrect_indexes"] = [
        index + 1 for index, detail in enumerate(details) if not detail["correct"]
    ]
    persist_current_user_state()
    st.rerun()


def _format_timer(seconds, show_hours):
    total = max(0, int(math.ceil(seconds)))
    if show_hours:
        hours, remainder = divmod(total, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    minutes, seconds = divmod(total, 60)
    return f"{minutes:02d}:{seconds:02d}"


def _render_hourglass_timer_body():
    timer = st.session_state.timer_state
    app_now = current_study_datetime(
        day_offset=st.session_state.today_offset_days
    )
    plan_state = plan_calendar_state(st.session_state.start_date, app_now)
    if timer["status"] == "running" and _timer_remaining_seconds(timer) <= 0:
        _credit_elapsed_timer_minutes(timer)
        timer["status"] = "finished"
        timer["end_ts"] = None
        timer["remaining_seconds"] = 0
        persist_current_user_state()

    today = plan_state["today"]
    today_tasks = tasks_for_study_date(st.session_state.schedule, today)
    current_task = next(
        (task for task in today_tasks if task.get("status") == "active"),
        None,
    )
    no_work = not today_tasks or all(
        task.get("status") in {"done", "completed"}
        or task.get("checkout_verified")
        for task in today_tasks
    )
    frozen = st.session_state.simulated_overdue or any(
        task.get("status") == "dead" for task in st.session_state.schedule
    )
    controls = timer_controls(timer, st.session_state.schedule, frozen)
    timer["pomodoro_seconds"] = POMODORO_MINUTES * 60
    timer["daily_budget_seconds"] = daily_minutes * 60
    mode_options = [
        "Pomodoro",
        "Theo quỹ ngày",
    ]
    expected_mode = mode_options[1] if timer["mode"] == "daily_budget" else mode_options[0]
    if st.session_state.get("timer_mode_selector") not in mode_options:
        st.session_state.timer_mode_selector = expected_mode

    with st.container(border=True, key="hero_timer_stats"):
        if current_task:
            percent = min(
                100,
                int(current_task["studied_minutes"] * 100 / max(1, current_task["plan_minutes"])),
            )
            current_day = int(current_task["day"])
        else:
            percent = 100 if no_work and today_tasks else 0
            current_day = int(today_tasks[0].get("day", 1)) if today_tasks else 1
        heading_cols = st.columns([1.2, 1])
        with heading_cols[0]:
            st.markdown('<div class="asf-hero-timer-heading">Đồng hồ cát</div>', unsafe_allow_html=True)
        with heading_cols[1]:
            st.markdown(
                f'<div class="asf-hero-timer-day">Ngày {fmt_mono(current_day)} · '
                f'{fmt_mono(_display_task_date(current_task or (today_tasks[0] if today_tasks else {})))} · '
                f'{fmt_mono(f"{percent}%")} thời lượng</div>',
                unsafe_allow_html=True,
            )

        timer_cols = st.columns([1.3, 0.7])
        with timer_cols[0]:
            selected_mode = st.radio(
                "Chế độ đồng hồ",
                mode_options,
                horizontal=True,
                key="timer_mode_selector",
                disabled=timer["status"] in {"running", "paused"} or plan_state["status"] == "NOT_STARTED",
                label_visibility="collapsed",
            )
            st.markdown(
                f'<div class="asf-caption">{fmt_mono(f"Pomodoro {POMODORO_MINUTES} phút") if timer["mode"] == "pomodoro" else fmt_mono(f"Quỹ ngày {daily_minutes} phút")}</div>',
                unsafe_allow_html=True,
            )
            selected_timer_mode = "daily_budget" if selected_mode == mode_options[1] else "pomodoro"
            if selected_timer_mode != timer["mode"]:
                timer["mode"] = selected_timer_mode
                timer["status"] = "idle"
                timer["total_seconds"] = (
                    daily_minutes * 60 if selected_timer_mode == "daily_budget" else POMODORO_MINUTES * 60
                )
                timer["remaining_seconds"] = timer["total_seconds"]
                timer["end_ts"] = None
                timer["credited_seconds"] = 0
                persist_current_user_state()

            if timer["status"] == "idle":
                timer["total_seconds"] = (
                    daily_minutes * 60 if timer["mode"] == "daily_budget" else POMODORO_MINUTES * 60
                )
                timer["remaining_seconds"] = timer["total_seconds"]
            remaining_seconds = _timer_remaining_seconds(timer)
            st.markdown(
                f'<div class="asf-clock-time">{fmt_mono(_format_timer(remaining_seconds, remaining_seconds >= 3600))}</div>',
                unsafe_allow_html=True,
            )
            status_messages = {
                "idle": "Sẵn sàng lật đồng hồ cát",
                "running": "Đang tập trung...",
                "paused": "Đã tạm dừng",
                "finished": "Đã hoàn thành phiên",
            }
            st.markdown(
                f'<div class="asf-clock-state">{status_messages[timer["status"]]}</div>',
                unsafe_allow_html=True,
            )
        with timer_cols[1]:
            hourglass = (
                '<svg width="30" height="36" viewBox="0 0 26 30" aria-hidden="true">'
                '<path d="M5 2h16M5 28h16M7 3c0 6 6 8 6 12s-6 6-6 12m12-24c0 6-6 8-6 12s6 6 6 12" '
                'fill="none" stroke="var(--accent)" stroke-width="2" stroke-linecap="round"/>'
                '<path d="M10 8h6l-3 4-3-4zm0 14h6l-3-4-3 4z" fill="var(--accent-border)"/></svg>'
            )
            st.markdown(f'<div class="asf-hero-hourglass">{hourglass}</div>', unsafe_allow_html=True)

        if no_work and timer["status"] == "idle":
            ui_alert("info", "Đã đủ thời lượng, hãy nghiệm thu.")
        elif timer["status"] == "finished":
            ui_alert("success", "Đã hoàn thành phiên tập trung.")
        if frozen:
            st.caption("Lộ trình đang đóng băng; đồng hồ tạm thời không khả dụng.")

        action_cols = st.columns([1, 0.16])
        with action_cols[0]:
            if timer["status"] == "running":
                action_label = "Tạm dừng"
            elif timer["status"] == "paused":
                action_label = "Tiếp tục"
            else:
                action_label = "Lật đồng hồ cát"
            action_disabled = (
                plan_state["status"] == "NOT_STARTED"
                or (timer["status"] == "idle" and not controls["can_start"])
            )
            if st.button(
                action_label,
                type="primary",
                use_container_width=True,
                disabled=action_disabled,
                icon=":material/hourglass_top:",
                key="hourglass_action",
            ):
                now_ts = time.time()
                if timer["status"] == "running":
                    timer["remaining_seconds"] = _timer_remaining_seconds(timer, now_ts)
                    _credit_elapsed_timer_minutes(timer)
                    timer["status"] = "paused"
                    timer["end_ts"] = None
                elif timer["status"] == "paused":
                    timer["end_ts"] = now_ts + timer["remaining_seconds"]
                    timer["status"] = "running"
                else:
                    timer["total_seconds"] = (
                        daily_minutes * 60 if timer["mode"] == "daily_budget" else POMODORO_MINUTES * 60
                    )
                    timer["remaining_seconds"] = timer["total_seconds"]
                    timer["credited_seconds"] = 0
                    timer["end_ts"] = now_ts + timer["total_seconds"]
                    timer["status"] = "running"
                persist_current_user_state()
                st.rerun()
        with action_cols[1]:
            if st.button(
                " ",
                help="Đặt lại đồng hồ",
                icon=":material/refresh:",
                use_container_width=True,
                disabled=(
                    plan_state["status"] == "NOT_STARTED"
                    and timer["status"] not in {"running", "paused", "finished"}
                ),
                key="hourglass_reset",
            ):
                timer.update({
                    "status": "idle",
                    "total_seconds": (
                        daily_minutes * 60 if timer["mode"] == "daily_budget" else POMODORO_MINUTES * 60
                    ),
                    "end_ts": None,
                    "remaining_seconds": (
                        daily_minutes * 60 if timer["mode"] == "daily_budget" else POMODORO_MINUTES * 60
                    ),
                    "credited_seconds": 0,
                })
                persist_current_user_state()
                st.rerun()
        st.markdown(
            f'<div class="asf-caption mono">Học tự do hôm nay: '
            f'{fmt_mono(st.session_state.timer_state.get("free_study_minutes", 0))} phút</div>',
            unsafe_allow_html=True,
        )
        if st.session_state.pop("timer_notice", None):
            st.caption("Đã nghiệm thu, đồng hồ đã đặt lại.")


def render_hourglass_timer():
    """Render the timer, ticking only while a session is actively running."""
    if st.session_state.timer_state.get("status") == "running":
        return st.fragment(run_every=1)(_render_hourglass_timer_body)()
    return _render_hourglass_timer_body()


is_admin = st.session_state.current_user.get("role") == "admin"
app_now = current_study_datetime(day_offset=st.session_state.today_offset_days)
plan_state = plan_calendar_state(st.session_state.start_date, app_now)
if st.session_state.step not in {step for step, _ in nav_options} | {"admin_portal"}:
    st.session_state.step = "1_input"
if st.session_state.step == "admin_portal" and not is_admin:
    st.session_state.step = "1_input"
if st.session_state.step in {"3_workspace", "4_discipline"} and not st.session_state.plan_confirmed:
    st.session_state.step = "2_feasibility"

render_app_header()

step_heroes = {
    "1_input": "Quét tài liệu, dựng roadmap & xác nhận khấu trừ kiến thức",
    "2_feasibility": "Cổng kiểm tra tải nhận thức & mục tiêu kỳ vọng",
    "3_workspace": "Không gian làm việc tập trung & trợ lý ảo hỗ trợ bài tập",
    "4_discipline": "Cửa sổ nghiệm thu cuối ngày & xử lý trễ hạn",
    "admin_portal": "Quản trị hệ thống",
}
sections = st.session_state.sections
diagnostic_locked = is_diagnostic_locked(sections)
total_minutes = sum(int(section.get("duration", 0)) for section in sections)
remaining_minutes = sum(
    int(section.get("duration", 0)) for section in sections
    if not section.get("deducted", False)
)
deducted_count = sum(1 for section in sections if section.get("deducted", False))
daily_minutes = int(round(float(st.session_state.daily_time_budget) * 60))
current_deadline = datetime.datetime.combine(
    st.session_state.deadline_date, st.session_state.deadline_time
)
feasibility = calculate_feasibility(
    sections,
    current_deadline,
    daily_minutes,
    now=current_study_datetime(day_offset=st.session_state.today_offset_days),
    start_date=st.session_state.start_date,
)
previous_target_tier = st.session_state.target_tier
if not st.session_state.plan_confirmed:
    st.session_state.target_tier = normalize_selected_tier(
        previous_target_tier, feasibility
    )
feasibility["selected_tier"] = st.session_state.target_tier
st.session_state.feasibility_gate = {
    key: feasibility[key]
    for key in (
        "remaining_required_minutes",
        "user_available_minutes",
        "matrix_category",
        "is_tier_1_locked",
        "tier_locked",
        "tier_lock_reasons",
        "selected_tier",
    )
}
if previous_target_tier != st.session_state.target_tier:
    persist_current_user_state()

target_names = {
    "tier_1": "Mức 1 (A/A+)",
    "tier_2": "Mức 2 (Pareto B)",
    "tier_3": "Mức 3 (Cứu nét MVP)",
}
target_names.update({
    feasibility["tier_ids"]["tier_1"]: target_names["tier_1"],
    feasibility["tier_ids"]["tier_2"]: target_names["tier_2"],
    feasibility["tier_ids"]["tier_3"]: target_names["tier_3"],
})
if st.session_state.step in {"3_workspace", "4_discipline"}:
    _refresh_study_schedule()
    updated_schedule = apply_overdue(
        st.session_state.schedule,
        now=current_study_datetime(day_offset=st.session_state.today_offset_days),
        simulated_overdue=st.session_state.simulated_overdue,
        start_date=st.session_state.start_date,
    )
    if updated_schedule != st.session_state.schedule:
        st.session_state.schedule = updated_schedule
        if any(task.get("status") == "dead" for task in updated_schedule):
            timer = st.session_state.timer_state
            timer.update({
                "status": "idle",
                "end_ts": None,
                "remaining_seconds": timer["total_seconds"],
                "credited_seconds": 0,
            })
        persist_current_user_state()

if plan_state["status"] == "NOT_STARTED":
    plan_status_text = (
        f'Chưa bắt đầu · bắt đầu {fmt_mono(plan_state["start_date"].strftime("%d/%m"))}'
    )
else:
    plan_status_text = "Lập lịch học tập thích ứng"
st.markdown(
    f'<div class="asf-status">{plan_status_text} · Cần học: '
    f'{fmt_mono(f"{remaining_minutes}p")} / Quỹ rảnh: {fmt_mono(f"{daily_minutes}p")} · '
    + (
        f'Mục tiêu: <strong>{html.escape(target_names.get(st.session_state.target_tier, "Chưa chọn"))}</strong></div>'
        if sections else "Chưa quét xong tài liệu · Hãy quay lại Bước 1.</div>"
    ),
    unsafe_allow_html=True,
)

schedule_counts = schedule_day_counts(st.session_state.schedule)
if st.session_state.plan_confirmed:
    st.markdown(
        f'<div class="asf-status">Học {fmt_mono(schedule_counts["study_days"])} ngày · '
        f'ôn {fmt_mono(schedule_counts["review_days"])} ngày</div>',
        unsafe_allow_html=True,
    )

def render_step_hero(
    title,
    step,
    sections,
    remaining_minutes,
    total_minutes,
    feasibility,
    schedule,
    is_admin,
):
    with st.container(key="asf_step_hero"):
        st.markdown(
            f'<div class="asf-hero-title asf-hero-title-{step}">{html.escape(title)}</div>',
            unsafe_allow_html=True,
        )
        if step == "3_workspace":
            if plan_state["status"] == "NOT_STARTED":
                st.markdown(
                    f'<div class="asf-hero-label">Chưa bắt đầu · bắt đầu '
                    f'{fmt_mono(plan_state["start_date"].strftime("%d/%m"))}</div>',
                    unsafe_allow_html=True,
                )
            render_hourglass_timer()
            st.markdown(
                f'<div class="asf-hero-label">Học {fmt_mono(schedule_counts["study_days"])} ngày · '
                f'ôn {fmt_mono(schedule_counts["review_days"])} ngày</div>',
                unsafe_allow_html=True,
            )
            return

        with st.container(border=True):
            if step == "1_input":
                deducted = sum(1 for section in sections if section.get("deducted"))
                st.markdown(
                    '<div class="asf-hero-stat-row">'
                    f'<div class="asf-hero-label">Đã xác nhận: '
                    f'{fmt_mono(f"{deducted}/{len(sections)}")} chặng</div>'
                    '<div class="asf-hero-label">Khấu trừ</div></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="asf-hero-stat-row" style="align-items:baseline">'
                    f'<div class="asf-hero-primary-stat">{fmt_mono(f"-{total_minutes - remaining_minutes}")} phút</div>'
                    f'<div class="asf-hero-subtle">/ {fmt_mono(total_minutes)} phút gốc</div></div>'
                    '<hr class="asf-hero-divider">'
                    '<div class="asf-hero-stat-row"><div class="asf-hero-label">'
                    'Thời lượng cần học còn lại:</div>'
                    f'<div class="asf-hero-stat-end">{fmt_mono(remaining_minutes)} phút</div></div>',
                    unsafe_allow_html=True,
                )
            elif step == "2_feasibility":
                if not sections:
                    st.markdown(
                        '<div class="asf-hero-label">Chưa có dữ liệu; quay lại Bước 1 để quét tài liệu.</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        '<div class="asf-hero-label">Nhãn phân loại hiện tại</div>'
                        f'<div class="asf-category">{html.escape(feasibility["matrix_label"])}</div>',
                        unsafe_allow_html=True,
                    )
                    locked_tiers = [
                        key for key, locked in feasibility["tier_locked"].items() if locked
                    ]
                    if locked_tiers:
                        names = " · ".join(target_names[key] for key in locked_tiers)
                        st.markdown(
                            '<hr class="asf-hero-divider">'
                            f'<div class="asf-hero-lock">{html.escape(names)} đã khóa</div>',
                            unsafe_allow_html=True,
                        )
                    if st.session_state.plan_confirmed:
                        st.markdown(
                            f'<div class="asf-hero-label">Học '
                            f'{fmt_mono(schedule_counts["study_days"])} ngày · ôn '
                            f'{fmt_mono(schedule_counts["review_days"])} ngày</div>',
                            unsafe_allow_html=True,
                        )
            elif step == "4_discipline":
                if plan_state["status"] == "NOT_STARTED":
                    st.markdown(
                        f'<div class="asf-hero-label">Chưa bắt đầu · bắt đầu '
                        f'{fmt_mono(plan_state["start_date"].strftime("%d/%m"))}</div>',
                        unsafe_allow_html=True,
                    )
                checked_out = sum(1 for task in schedule if task.get("checkout_verified"))
                st.markdown(
                    '<div class="asf-hero-label">Đã nghiệm thu</div>'
                    f'<div class="asf-hero-primary-stat">{fmt_mono(f"{checked_out}/{len(schedule)}")} '
                    'đầu việc</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div class="asf-hero-label">Chuỗi học tập</div>'
                    f'<div class="asf-hero-streak">{get_streak_badge_html()}</div>',
                    unsafe_allow_html=True,
                )
                if is_admin:
                    with st.expander("Công cụ quản trị", expanded=False):
                        if st.button(
                            "Dịch ngày hiện tại +1",
                            key="advance_study_date",
                            use_container_width=True,
                        ):
                            st.session_state.today_offset_days += 1
                            st.rerun()
                        st.markdown(
                            f'<strong>Mô phỏng trễ hạn quá '
                            f'{fmt_mono(OVERDUE_GRACE_HOURS)}h (chuyển xám)</strong>',
                            unsafe_allow_html=True,
                        )
                        if st.button(
                            f"Giả lập quá hạn {OVERDUE_GRACE_HOURS}h → chuyển xám",
                            key="checkout_overdue_simulation",
                            use_container_width=True,
                            disabled=st.session_state.simulated_overdue,
                        ):
                            st.session_state.simulated_overdue = True
                            st.session_state.streak_days = 0
                            st.session_state.streak_lit = False
                            st.session_state.schedule = apply_overdue(
                                st.session_state.schedule,
                                now=current_study_datetime(
                                    day_offset=st.session_state.today_offset_days
                                ),
                                simulated_overdue=True,
                                start_date=st.session_state.start_date,
                            )
                            timer = st.session_state.timer_state
                            timer.update({
                                "status": "idle",
                                "end_ts": None,
                                "remaining_seconds": timer["total_seconds"],
                                "credited_seconds": 0,
                            })
                            persist_current_user_state()
                            st.rerun()
            else:
                st.markdown(
                    '<div class="asf-hero-label">Tổng tài khoản</div>'
                    f'<div class="asf-hero-stat">{fmt_mono(len(get_all_users_for_admin()))}</div>',
                    unsafe_allow_html=True,
                )


def render_plan_schedule_table(schedule, deadline_at, now=None):
    now = now or current_study_datetime(
        day_offset=st.session_state.today_offset_days
    )
    today = current_study_date(now)
    tasks_by_day = {}
    for task in schedule or []:
        if isinstance(task, dict):
            tasks_by_day.setdefault(int(task.get("day", 0) or 0), []).append(task)
    day_one_date = st.session_state.start_date
    first_task = next(
        (task for task in schedule or [] if int(task.get("day", 0) or 0) == 1),
        None,
    )
    if first_task:
        try:
            day_one_date = datetime.date.fromisoformat(first_task["scheduled_date"])
        except (KeyError, TypeError, ValueError):
            pass
    day_count = max(
        0,
        (deadline_at.date() - day_one_date).days + 1
        if deadline_at.date() >= day_one_date else 0,
    )
    rows = []
    for day in range(1, day_count + 1):
        tasks = tasks_by_day.get(day, [])
        review = next((task for task in tasks if task.get("task_type") == "review"), None)
        free = next((task for task in tasks if task.get("task_type") == "free"), None)
        study_tasks = [
            task for task in tasks
            if task.get("task_type", "study") == "study"
        ]
        if review:
            content = "Ôn tập toàn bộ tài liệu (trắc nghiệm + điền từ)"
            content += '<span class="asf-plan-review-tag">Ôn tập</span>'
        elif study_tasks:
            titles = list(dict.fromkeys(str(task.get("title") or "Đầu việc") for task in study_tasks))
            content = " · ".join(html.escape(title) for title in titles[:2])
            if len(titles) > 2:
                content += f" +{fmt_mono(len(titles) - 2)} mục nữa"
        elif free:
            content = html.escape(str(free.get("title") or "Ngày trống"))
        else:
            free_days = sum(
                1 for later_day in range(day, day_count + 1)
                if not tasks_by_day.get(later_day)
            )
            content = (
                f"Còn {fmt_mono(free_days)} ngày trống, tự do ôn tập"
                if free_days else "Ngày trống, tự do ôn tập"
            )

        day_tasks = [*study_tasks, *([review] if review else [])]
        minutes = sum(int(task.get("plan_minutes", 0) or 0) for task in day_tasks)
        planned_date = day_one_date + datetime.timedelta(days=day - 1)
        completed = bool(day_tasks) and all(
            task.get("checkout_verified") for task in day_tasks
        )
        status = "Đã hoàn thành" if completed else (
            "Hôm nay" if planned_date == today else "Sắp tới"
        )
        row_class = "asf-plan-complete" if completed else (
            "asf-plan-today" if planned_date == today else ""
        )
        rows.append(
            f'<tr class="{row_class}"><td>Ngày {fmt_mono(day)} · '
            f'{fmt_mono(planned_date.strftime("%d/%m"))}: {content}</td>'
            f'<td>{fmt_mono(planned_date.strftime("%d/%m"))}</td>'
            f'<td>{fmt_mono(f"{minutes} phút")}</td><td>{status}</td></tr>'
        )
    st.markdown(
        '<div class="asf-plan-table-wrap"><table class="asf-plan-table">'
        '<thead><tr><th>Nội dung học tập chính</th><th>Ngày/tháng</th>'
        '<th>Thời lượng</th><th>Trạng thái</th></tr></thead><tbody>'
        + "".join(rows)
        + "</tbody></table></div>",
        unsafe_allow_html=True,
    )


def _move_reader_section(direction, labels):
    if not labels:
        return
    current = st.session_state.get("reader_section_selector", labels[0])
    try:
        current_index = labels.index(current)
    except ValueError:
        current_index = 0
    next_index = clamp_reader_index(current_index + direction, len(labels))
    st.session_state.reader_section_selector = labels[next_index]


def render_document_reader(sections, task):
    """Render one scrollable section of the loaded document."""
    if not sections:
        ui_alert("info", "Chưa có tài liệu để đọc.")
        return
    labels = [
        reader_label(section, index)
        for index, section in enumerate(sections)
    ]
    task_id = str(task.get("id") or "") if isinstance(task, dict) else ""
    if st.session_state.get("reader_last_task_id") != task_id:
        default_index = default_reader_index(sections, task)
        st.session_state.reader_section_selector = labels[
            clamp_reader_index(default_index, len(labels))
        ]
        st.session_state.reader_last_task_id = task_id
    elif st.session_state.get("reader_section_selector") not in labels:
        st.session_state.reader_section_selector = labels[0]

    st.markdown("#### Đọc tài liệu")
    navigation = st.columns([1, 2.4, 1])
    with navigation[0]:
        st.button(
            "Chặng trước",
            key="reader_previous",
            disabled=labels.index(st.session_state.reader_section_selector) == 0,
            on_click=_move_reader_section,
            args=(-1, labels),
            use_container_width=True,
        )
    with navigation[1]:
        selected_label = st.selectbox(
            "Chọn chặng",
            options=labels,
            key="reader_section_selector",
            label_visibility="collapsed",
        )
    with navigation[2]:
        st.button(
            "Chặng sau",
            key="reader_next",
            disabled=labels.index(selected_label) == len(labels) - 1,
            on_click=_move_reader_section,
            args=(1, labels),
            use_container_width=True,
        )

    section_index = labels.index(selected_label)
    section = sections[section_index]
    if can_translate(section, st.session_state.get("document_title", "")):
        if not section.get("content_vi"):
            if st.button(
                "Dịch chặng này sang tiếng Việt",
                key=f"reader_translate_{section.get('id', section_index)}",
            ):
                with st.spinner("Đang dịch chặng..."):
                    translation_result = gateway.translate_section(
                        str(section.get("content") or "")
                    )
                if translation_result.get("error"):
                    ui_alert(
                        "warning",
                        "Chưa thể dịch lúc này, vui lòng thử lại.",
                    )
                else:
                    section["content_vi"] = translation_result.get("translation", "")
                    persist_current_user_state()
                    st.rerun()
        else:
            if st.session_state.get("reader_lang") not in {"Bản gốc", "Tiếng Việt"}:
                st.session_state.reader_lang = "Tiếng Việt"
            st.segmented_control(
                "Ngôn ngữ hiển thị",
                options=["Bản gốc", "Tiếng Việt"],
                key="reader_lang",
            )
    with st.container(height=420, border=True):
        st.markdown(
            f"**Chặng {section_index + 1} · trang "
            f"{html.escape(str(section.get('pages') or 'Chưa xác định'))}**"
        )
        content = str(
            section.get("content_vi")
            if section.get("content_vi")
            and st.session_state.get("reader_lang", "Tiếng Việt") == "Tiếng Việt"
            else section.get("content") or ""
        )
        if content:
            st.markdown(
                f'<div class="asf-reader-text">{html.escape(content)}</div>',
                unsafe_allow_html=True,
            )
        else:
            ui_alert("info", "Chặng này chưa có nội dung văn bản.")


render_step_hero(
    step_heroes[st.session_state.step],
    st.session_state.step,
    sections,
    remaining_minutes,
    total_minutes,
    feasibility,
    st.session_state.schedule,
    is_admin,
)

if (
    st.session_state.step in {"3_workspace", "4_discipline"}
    and plan_state["status"] == "NOT_STARTED"
):
    ui_alert("info",
        f'Kế hoạch bắt đầu từ ngày {plan_state["start_date"].strftime("%d/%m")} '
        f'(còn {plan_state["days_until_start"]} ngày).'
    )
    st.stop()

# ==============================================================================
# TRANG QUẢN TRỊ HỆ THỐNG (CHỈ DÀNH CHO ADMIN)
# ==============================================================================
if st.session_state.step == "admin_portal" and is_admin:
    all_users = get_all_users_for_admin()
    deleted_users = get_deleted_users_for_admin()
    total_u = len(all_users)
    active_streak_count = sum(1 for u in all_users if (u.get("streak_days") or 0) > 0 and not u.get("simulated_overdue"))
    dead_streak_count = sum(1 for u in all_users if u.get("simulated_overdue"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tài khoản hoạt động", f"{total_u}")
    m2.metric("Đang duy trì chuỗi", f"{active_streak_count}")
    m3.metric(f"Bị gián đoạn {OVERDUE_GRACE_HOURS}h", f"{dead_streak_count}")
    m4.metric("Tỷ lệ tuân thủ", f"{(active_streak_count/total_u*100 if total_u>0 else 0):.0f}%")

    notice = st.session_state.pop("admin_notice", None)
    if notice:
        ui_alert(notice[0], notice[1])

    last_deleted_user_id = st.session_state.get("admin_last_deleted_user_id")
    if last_deleted_user_id:
        undo_col, dismiss_col = st.columns([1, 4])
        with undo_col:
            if st.button(
                "Hoàn tác xóa",
                key="admin_undo_last_delete",
                icon=":material/undo:",
                use_container_width=True,
            ):
                ok, msg = restore_user_by_admin(last_deleted_user_id)
                st.session_state.pop("admin_last_deleted_user_id", None)
                st.session_state.admin_notice = ("success" if ok else "danger", msg)
                st.rerun()
        with dismiss_col:
            st.caption("Tài khoản vừa xóa vẫn an toàn trong thùng rác và có thể khôi phục sau.")

    st.write("---")
    st.markdown("#### Tài khoản đang hoạt động")
    st.caption("Quản lý quyền truy cập, tiến độ và kế hoạch của học viên.")

    for u in all_users:
        u_streak = u.get("streak_days") or 0
        u_tier_value = u.get("target_tier") or "Chưa cấu hình"
        u_tier = target_names.get(u_tier_value, u_tier_value)
        is_dead = u.get("simulated_overdue", 0)

        status_text = (
            f"Gián đoạn {OVERDUE_GRACE_HOURS}h"
            if is_dead else (f"Chuỗi: {u_streak} ngày" if u_streak > 0 else "0 ngày")
        )

        with st.container(border=True):
            cu1, cu2, cu3, cu4 = st.columns([2, 1.5, 1.5, 1])
            with cu1:
                st.markdown(f"**{u['full_name']}** (`@{u['username']}`)")
                st.caption(f"ID #{u['id']} • Ngày tạo: {u['created_at']} • Quyền: {u['role']}")
            with cu2:
                st.write(f"Trạng thái: **{status_text}**")
            with cu3:
                st.write(f"Mục tiêu: `{u_tier}`")
                plan_budget_minutes = float(u.get("plan_daily_budget_hours") or 0) * 60
                st.caption(
                    f"Kế hoạch: {u.get('plan_count') or 0} · "
                    f"Quỹ: {plan_budget_minutes:.0f} phút/ngày"
                )
            with cu4:
                if u["username"] != "admin":
                    pending_id = st.session_state.get("admin_delete_pending_id")
                    if pending_id == u["id"]:
                        if st.button(
                            "Xác nhận xóa",
                            key=f"confirm_del_u_{u['id']}",
                            type="primary",
                            use_container_width=True,
                        ):
                            ok, msg = delete_user_by_admin(u["id"])
                            st.session_state.pop("admin_delete_pending_id", None)
                            if ok:
                                st.session_state.admin_last_deleted_user_id = u["id"]
                            st.session_state.admin_notice = ("success" if ok else "danger", msg)
                            st.rerun()
                        if st.button("Hủy", key=f"cancel_del_u_{u['id']}", use_container_width=True):
                            st.session_state.pop("admin_delete_pending_id", None)
                            st.rerun()
                    elif st.button(
                        "Xóa tài khoản",
                        key=f"del_u_{u['id']}",
                        icon=":material/delete:",
                        use_container_width=True,
                    ):
                        st.session_state.admin_delete_pending_id = u["id"]
                        st.rerun()
                else:
                    st.caption("Quản trị gốc")

    with st.expander(f"Thùng rác ({len(deleted_users)})", icon=":material/delete_sweep:"):
        if not deleted_users:
            st.caption("Chưa có tài khoản nào trong thùng rác.")
        for deleted_user in deleted_users:
            trash_info, trash_action = st.columns([4, 1])
            with trash_info:
                st.markdown(
                    f"**{html.escape(deleted_user['full_name'])}** "
                    f"(`@{html.escape(deleted_user['username'])}`)"
                )
                st.caption(
                    f"Đã xóa: {deleted_user['deleted_at']} · "
                    f"{deleted_user.get('plan_count') or 0} kế hoạch được giữ lại"
                )
            with trash_action:
                if st.button(
                    "Khôi phục",
                    key=f"restore_u_{deleted_user['id']}",
                    icon=":material/restore:",
                    use_container_width=True,
                ):
                    ok, msg = restore_user_by_admin(deleted_user["id"])
                    if ok and st.session_state.get("admin_last_deleted_user_id") == deleted_user["id"]:
                        st.session_state.pop("admin_last_deleted_user_id", None)
                    st.session_state.admin_notice = ("success" if ok else "danger", msg)
                    st.rerun()

    st.write("---")
    st.markdown("#### Vận hành hệ thống")

    c_ad1, c_ad2 = st.columns(2)
    with c_ad1:
        st.markdown(f"**Mô phỏng gián đoạn {OVERDUE_GRACE_HOURS}h**")
        if st.button(
            f"Kích hoạt trạng thái quá hạn {OVERDUE_GRACE_HOURS}h cho tài khoản hiện tại",
            use_container_width=True,
        ):
            st.session_state.simulated_overdue = True
            st.session_state.streak_lit = False
            st.session_state.streak_days = 0
            st.session_state.schedule = apply_overdue(
                st.session_state.schedule,
                now=current_study_datetime(
                    day_offset=st.session_state.today_offset_days
                ),
                simulated_overdue=True,
                start_date=st.session_state.start_date,
            )
            persist_current_user_state()
            ui_alert("success", "Đã kích hoạt trạng thái quá hạn. Chuyển sang Bước 4 để xem cơ chế thích ứng.")

    with c_ad2:
        st.markdown("**Dọn dữ liệu thử nghiệm**")
        if st.button("Xóa sạch toàn bộ tài khoản học viên (Giữ lại Admin)", type="primary", use_container_width=True):
            ok, msg = reset_all_test_data_by_admin()
            if ok:
                ui_alert("success", msg)
                time.sleep(0.8)
                st.rerun()


# ==============================================================================
# BƯỚC 1: ĐÁNH GIÁ ĐẦU VÀO & BÓC TÁCH TRI THỨC
# ==============================================================================
elif st.session_state.step == "1_input":
    if "scan_notice" in st.session_state:
        notice_type, notice_text = st.session_state.pop("scan_notice")
        getattr(st, notice_type)(notice_text)

    diagnostic_items_for_plan = diagnostic_items(st.session_state.sections)
    diagnostic_locked = is_diagnostic_locked(st.session_state.sections)
    if diagnostic_locked:
        st.caption(
            "Mục 1 đã khoá sau khi nộp bài, hãy tạo kế hoạch mới nếu muốn làm lại."
        )
    left_col, right_col = st.columns([0.95, 1.3], gap="large")
    with left_col:
        with st.container(border=True):
            st.markdown('<div class="asf-card-title">1. Nạp tài liệu, hạn cuối & quỹ thời gian</div>', unsafe_allow_html=True)
            st.caption("Đa định dạng")
            uploaded_files = st.file_uploader(
                "Tải tài liệu của bạn (.pdf, .docx, .txt, .md, .csv, .py, .json)",
                type=["pdf", "docx", "txt", "md", "csv", "py", "json"],
                key="study_uploaded_file",
                accept_multiple_files=True,
                disabled=diagnostic_locked,
            )
            uploaded = uploaded_files[0] if uploaded_files else None
            if uploaded_files and not diagnostic_locked:
                combined_name = " + ".join(f.name for f in uploaded_files)
                previous_name = st.session_state.get("last_uploaded_name", "")
                if not st.session_state.get("document_title_input") or st.session_state.get("document_title_input") == previous_name:
                    st.session_state.document_title_input = combined_name
                st.session_state.last_uploaded_name = combined_name
            st.text_input(
                "Tên tài liệu / đề bài",
                key="document_title_input",
                placeholder="Tên tài liệu hoặc đề bài",
                disabled=diagnostic_locked,
            )
            st.text_area(
                "Nội dung tài liệu nhập trực tiếp",
                key="document_text_input",
                height=150,
                placeholder="Dán nội dung ở đây nếu không tải file...",
                disabled=diagnostic_locked,
            )
            branch_labels = ["Nhánh A: học lý thuyết", "Nhánh B: chạy deadline"]
            selected_branch = st.segmented_control(
                "Lộ trình học",
                options=branch_labels,
                key="study_branch_selector",
                disabled=diagnostic_locked,
            )
            next_branch = "deadline" if selected_branch == branch_labels[1] else "theory"
            if not diagnostic_locked and next_branch != st.session_state.study_branch:
                st.session_state.study_branch = next_branch
                persist_current_user_state()
            if next_branch == "deadline":
                st.text_area(
                    "Đề bài",
                    key="assignment_text_input",
                    height=100,
                    placeholder="Dán đề bài hoặc mô tả các yêu cầu cần hoàn thành...",
                    disabled=diagnostic_locked,
                )
                st.text_area(
                    "Bản nháp hiện có",
                    key="draft_text_input",
                    height=100,
                    placeholder="Dán phần bài làm đã hoàn thành (nếu có)...",
                    disabled=diagnostic_locked,
                )
            st.divider()
            start_date_locked = (
                st.session_state.plan_confirmed
                and plan_state["status"] == "RUNNING"
            )
            start_date_col, deadline_date_col, deadline_time_col = st.columns(3)
            with start_date_col:
                start_date_minimum = (
                    st.session_state.start_date
                    if start_date_locked
                    else plan_state["today"]
                )
                if not diagnostic_locked:
                    _safe_date_input_value(
                        "start_date_ui",
                        start_date_minimum,
                        start_date_minimum,
                    )
                selected_start_date = st.date_input(
                    "Ngày bắt đầu",
                    min_value=start_date_minimum,
                    key="start_date_ui",
                    disabled=diagnostic_locked or start_date_locked,
                )
            if start_date_locked:
                st.caption("Ngày bắt đầu đã khóa vì kế hoạch đang chạy.")
            with deadline_date_col:
                if not diagnostic_locked:
                    _safe_date_input_value(
                        "deadline_date_ui",
                        plan_state["today"],
                        plan_state["today"],
                    )
                selected_deadline_date = st.date_input(
                    "Ngày hạn cuối",
                    min_value=plan_state["today"],
                    key="deadline_date_ui",
                    disabled=diagnostic_locked,
                )
            with deadline_time_col:
                selected_deadline_time = st.time_input(
                    "Giờ hạn cuối",
                    key="deadline_time_ui",
                    disabled=diagnostic_locked,
                )
            deadline_at = datetime.datetime.combine(
                selected_deadline_date, selected_deadline_time
            )
            date_validation_error = None
            try:
                validation_result = gateway.validate_plan_dates(
                    (
                        plan_state["today"]
                        if start_date_locked else selected_start_date
                    ),
                    deadline_at,
                    now=app_now,
                )
                if validation_result.get("error"):
                    date_validation_error = validation_result["error"]
                    ui_alert("danger", date_validation_error)
            except ValueError as error:
                date_validation_error = str(error)
                ui_alert("danger", date_validation_error)
            hours_left = max(0, (deadline_at - app_now).total_seconds() / 3600)
            if hours_left < OVERDUE_GRACE_HOURS:
                st.markdown(
                    f'<div class="asf-warning">Sát hạn trong ngày · Thời gian còn lại: '
                    f'{fmt_mono(f"{hours_left:.1f} giờ")}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="asf-caption">Thời gian còn lại: '
                    f'{fmt_mono(f"{hours_left:.1f} giờ")}</div>',
                    unsafe_allow_html=True,
                )
            status_labels = ["Mới học (0%)", "Học tiếp", "Ôn lại lỗ hổng"]
            selected_status = st.segmented_control(
                "Trạng thái học tập",
                options=status_labels,
                key="study_status_selector",
                disabled=diagnostic_locked,
            )
            status_values = {
                "Mới học (0%)": "new",
                "Học tiếp": "continue",
                "Ôn lại lỗ hổng": "review",
            }
            next_status = status_values.get(selected_status, "new")
            if not diagnostic_locked and next_status != st.session_state.study_status:
                st.session_state.study_status = next_status
                if next_status == "new":
                    for section in st.session_state.sections:
                        section["deducted"] = False
                st.session_state.plan_confirmed = False
                st.session_state.schedule = []
                persist_current_user_state()
                st.rerun()

            if selected_status == "new":
                ui_alert(
                    "info",
                    "Ở trạng thái mới học (0%), roadmap sẽ không khấu trừ kiến thức đã biết.",
                )

            scan_disabled = bool(
                diagnostic_locked or date_validation_error
            )
            if scan_disabled and not diagnostic_locked:
                st.caption(date_validation_error or "Không thể quét tài liệu khi mục 1 đang khóa.")
            if st.button(
                "Quét tài liệu & dựng roadmap",
                type="primary",
                use_container_width=True,
                disabled=scan_disabled,
            ):
                result = None
                detected_name = st.session_state.document_title_input.strip()
                if next_branch == "deadline" and st.session_state.get("assignment_text_input", "").strip():
                    result = gateway.scan_draft(
                        st.session_state.assignment_text_input,
                        st.session_state.get("draft_text_input", ""),
                    )
                    detected_name = detected_name or "Đề bài"
                elif uploaded_files:
                    detected_name = detected_name or " + ".join(f.name for f in uploaded_files)
                    try:
                        with tempfile.TemporaryDirectory() as temp_dir:
                            paths = []
                            for index, item in enumerate(uploaded_files):
                                file_dir = os.path.join(temp_dir, str(index))
                                os.makedirs(file_dir, exist_ok=True)
                                path = os.path.join(file_dir, os.path.basename(item.name))
                                with open(path, "wb") as file:
                                    file.write(item.getvalue())
                                paths.append(path)
                            result = gateway.parse_documents(paths)
                    except (OSError, ValueError):
                        result = {"error": "Không thể đọc tài liệu. Vui lòng kiểm tra file rồi thử lại."}
                else:
                    text = st.session_state.document_text_input.strip()
                    detected_name = detected_name or "Tài liệu nhập trực tiếp"
                    result = gateway.parse_text(detected_name, text)

                if result and result.get("error"):
                    ui_alert("danger", result["error"])
                elif result:
                    prepared_sections = []
                    for item in result.get("sections", []):
                        section = dict(item)
                        section["title"] = normalize_title_case(section.get("title", ""))
                        section["duration"] = max(1, int(section.get("minutes", section.get("duration", 1)) or 1))
                        section["difficulty"] = _difficulty_label(section.get("difficulty"))
                        section["deducted"] = False
                        quizzes = section.get("quiz", [])
                        if isinstance(quizzes, dict):
                            quizzes = [quizzes]
                        section["quizzes"] = quizzes if isinstance(quizzes, list) else []
                        section["quiz"] = section["quizzes"][0] if section["quizzes"] else {}
                        prepared_sections.append(section)
                    if st.session_state.study_status == "new":
                        for section in prepared_sections:
                            section["deducted"] = False
                    st.session_state.sections = prepared_sections
                    st.session_state.plan_confirmed = False
                    st.session_state.schedule = []
                    st.session_state.document_title = (
                        str(result.get("document_title") or detected_name).strip()
                    )
                    st.session_state.document_text = (
                        "\n\n".join(section.get("content", "") for section in prepared_sections)
                        or st.session_state.get("document_text_input", "")
                    )
                    st.session_state.assignment_text = st.session_state.get("assignment_text_input", "")
                    persist_current_user_state()
                    if result.get("source") == "fallback":
                        st.session_state.scan_notice = (
                            "warning",
                            "AI chưa phản hồi nên đang dùng cách chia tạm.",
                        )
                    else:
                        st.session_state.scan_notice = (
                            "success",
                            f"Đã dựng roadmap gồm {len(prepared_sections)} chặng.",
                        )
                    st.rerun()

    with right_col:
        with st.container(border=True):
            st.markdown(
                f'<div class="asf-card-title">2. Roadmap kiến thức ({len(st.session_state.sections)} chặng)</div>',
                unsafe_allow_html=True,
            )
            st.divider()
            st.markdown("**Sơ đồ chặng kiến thức**")
            for index, section in enumerate(st.session_state.sections):
                is_done = bool(section.get("deducted"))
                chip_class = "asf-chip asf-chip-active" if is_done else "asf-chip"
                chip_status = "Đã nắm vững" if is_done else "Cần học"
                st.markdown(
                    f'<div class="{chip_class} asf-roadmap-row">'
                    f'<strong>{fmt_mono(index + 1)}</strong>'
                    f'<span class="asf-roadmap-title">{html.escape(str(section.get("title", "")))}</span>'
                    f'<span class="asf-caption asf-roadmap-meta">'
                    f'{fmt_mono(f"{int(section.get("duration", 0))} phút")} · {chip_status}'
                    f'</span></div>',
                    unsafe_allow_html=True,
                )
            if not st.session_state.sections:
                ui_alert("info", "Tải tài liệu hoặc nhập nội dung để dựng roadmap kiến thức.")

            if diagnostic_items_for_plan and (
                st.session_state.study_status in {"continue", "review"}
            ):
                if diagnostic_locked:
                    score = sum(
                        bool((section.get("diagnostic_result") or {}).get("correct"))
                        for section in st.session_state.sections
                    )
                    st.markdown("### Bài kiểm tra đầu vào")
                    st.markdown(f"**Điểm: {score}/{len(diagnostic_items_for_plan)}**")
                    for number, item in enumerate(diagnostic_items_for_plan, start=1):
                        section_index = item.get("section_index", 0)
                        if not 0 <= section_index < len(st.session_state.sections):
                            continue
                        section = st.session_state.sections[section_index]
                        detail = section.get("diagnostic_result")
                        if not detail:
                            continue
                        status = "Đúng" if detail.get("correct") else "Sai"
                        title = str(section.get("title") or "Chặng chưa đặt tên")
                        page_label = str(section.get("pages") or "Chưa xác định")
                        st.markdown(
                            f"**Câu {number}: {status}** · "
                            f"Chặng {section_index + 1}: {html.escape(title)} · "
                            f"{html.escape(page_label)} · "
                            f"{html.escape(str(item.get('question', '')))}"
                        )
                        correct_letter = str(item.get("correct_answer") or "")
                        correct_text = (item.get("options") or {}).get(correct_letter, "")
                        st.caption(
                            f"Đáp án đúng: {correct_letter}. {correct_text} · "
                            f"{item.get('explanation') or 'Không có giải thích.'}"
                        )
                else:
                    with st.form("diagnostic_test_form"):
                        diagnostic_answers = []
                        for item in diagnostic_items_for_plan:
                            choices = [
                                f"{letter}. {answer}"
                                for letter, answer in sorted(item["options"].items())
                            ]
                            diagnostic_answers.append(
                                st.radio(
                                    item["question"],
                                    options=choices,
                                    index=None,
                                    key=f"roadmap_quiz_answer_{item['section_index']}",
                                )
                            )
                        diagnostic_submitted = st.form_submit_button(
                            "Nộp bài", type="primary", use_container_width=True
                        )
                    if diagnostic_submitted:
                        if any(not str(answer or "").strip() for answer in diagnostic_answers):
                            ui_alert(
                                "warning",
                                f"Hãy trả lời đủ {len(diagnostic_items_for_plan)} câu",
                            )
                        else:
                            diagnostic_result = grade_diagnostic(
                                diagnostic_items_for_plan, diagnostic_answers
                            )
                            apply_diagnostic_result(
                                st.session_state.sections, diagnostic_result
                            )
                            st.session_state.plan_confirmed = False
                            st.session_state.schedule = []
                            persist_current_user_state()
                            st.rerun()

            st.divider()
            footer_cols = st.columns([2, 1])
            with footer_cols[0]:
                st.markdown(
                    f'**Cần học:** {fmt_mono(f"{remaining_minutes} phút")}',
                    unsafe_allow_html=True,
                )
            with footer_cols[1]:
                diagnostic_pending = (
                    st.session_state.study_status in {"continue", "review"}
                    and bool(diagnostic_items_for_plan)
                    and not diagnostic_locked
                )
                if st.button(
                    "Xác nhận roadmap & sang Bước 2: chọn mục tiêu",
                    type="primary",
                    use_container_width=True,
                    disabled=bool(
                        date_validation_error
                        or diagnostic_pending
                    ),
                ):
                    st.session_state.step = "2_feasibility"
                    persist_current_user_state()
                    st.rerun()
                if diagnostic_pending:
                    st.caption(
                        "Hãy nộp bài kiểm tra đầu vào trước khi sang Bước 2."
                    )

    if not diagnostic_locked and (
        st.session_state.deadline_date != selected_deadline_date
        or st.session_state.deadline_time != selected_deadline_time
    ) and not date_validation_error:
        st.session_state.deadline_date = selected_deadline_date
        st.session_state.deadline_time = selected_deadline_time
        st.session_state.plan_confirmed = False
        st.session_state.schedule = []
        persist_current_user_state()
        st.rerun()
    if (
        not diagnostic_locked
        and st.session_state.start_date != selected_start_date
        and not date_validation_error
    ):
        st.session_state.start_date = selected_start_date
        if st.session_state.plan_confirmed:
            _refresh_study_schedule()
        else:
            st.session_state.schedule = []
        persist_current_user_state()
        st.rerun()


# ==============================================================================
# BƯỚC 2: PHÂN TÍCH TẢI NHẬN THỨC & LỰA CHỌN MỤC TIÊU
# ==============================================================================
elif st.session_state.step == "2_feasibility":
    if not sections:
        ui_alert("info", "Chưa có roadmap. Quay lại Bước 1 để nạp tài liệu và quét xong trước khi chọn mục tiêu.")
    else:
        plan_records = list_plans(
            st.session_state.current_user,
            db_path=auth_db_module.DB_PATH,
        )
        active_plan_id = st.session_state.get("active_plan_id")
        quota_max = max_quota_for(
            plan_records,
            st.session_state.start_date,
            st.session_state.deadline_date,
            exclude_plan_id=active_plan_id,
        )
        today_used = daily_load(
            plan_records,
            plan_state["today"],
            exclude_plan_id=active_plan_id,
        )
        st.markdown("### Quỹ thời gian học tập")
        st.markdown(
            f'<div class="asf-caption mono">Hôm nay đã dùng '
            f'{fmt_mono(f"{today_used}/{MAX_DAILY_MINUTES_ALL_PLANS}")} phút '
            f'cho mọi kế hoạch</div>',
            unsafe_allow_html=True,
        )
        quota_validation_error = None
        if quota_max < 15:
            selected_budget_minutes = 0
            quota_validation_error = (
                "Khoảng ngày đã chọn không còn đủ quỹ tối thiểu 15 phút."
            )
            ui_alert(
                "danger",
                "Không còn đủ quỹ tối thiểu 15 phút trong khoảng ngày đã chọn. "
                "Hãy đổi ngày, giảm quỹ của kế hoạch khác hoặc xóa kế hoạch.",
            )
        else:
            budget_default = min(90, quota_max)
            current_budget = int(
                st.session_state.get("budget_minutes_ui", budget_default)
            )
            if current_budget < 15 or current_budget > quota_max:
                st.session_state.budget_minutes_ui = max(
                    15, min(quota_max // 15 * 15, budget_default)
                )
            selected_budget_minutes = st.slider(
                "Quỹ thời gian rảnh mỗi ngày (15 – 180 phút)",
                min_value=15,
                max_value=quota_max,
                step=15,
                format="%d phút",
                key="budget_minutes_ui",
                disabled=bool(st.session_state.plan_confirmed),
            )
            st.markdown(
                fmt_mono(f"{selected_budget_minutes} phút/ngày"),
                unsafe_allow_html=True,
            )
            if (
                not st.session_state.plan_confirmed
                and st.session_state.daily_time_budget != selected_budget_minutes / 60
            ):
                st.session_state.daily_time_budget = selected_budget_minutes / 60
                st.session_state.daily_time_budget_minutes = selected_budget_minutes
                st.session_state.plan_confirmed = False
                st.session_state.schedule = []
                persist_current_user_state()
                st.rerun()

        st.markdown(
            f'<div class="asf-feasibility-summary">Bắt đầu: '
            f'{fmt_mono(st.session_state.start_date.strftime("%d/%m/%Y"))} · Hạn cuối: '
            f'{fmt_mono(current_deadline.strftime("%d/%m/%Y %H:%M"))} · Quỹ: '
            f'{fmt_mono(f"{daily_minutes} phút/ngày")} · Còn lại: '
            f'{fmt_mono(f"{feasibility["deadline_hours_remaining"]:.1f} giờ")}</div>',
            unsafe_allow_html=True,
        )
        selected_key = tier_key_for_selection(st.session_state.target_tier, feasibility)
        if any(feasibility["tier_locked"].values()):
            for tier_key, locked in feasibility["tier_locked"].items():
                if locked:
                    ui_alert("warning",
                        f'{target_names[tier_key]} bị khóa: '
                        f'{feasibility["tier_lock_reasons"][tier_key]}.'
                    )
        else:
            ui_alert("success", "Sức chứa đủ cho cả ba mức mục tiêu.")

        st.markdown("### Chọn mức mục tiêu khả thi")
        target_cards = [
            {
                "key": "tier_1",
                "title": "Mức 1: tốt nhất (A/A+)",
                "summary": "100% khối lượng còn lại · toàn diện và sâu sắc",
                "description": "Học toàn bộ nội dung và làm đủ các yêu cầu chi tiết.",
            },
            {
                "key": "tier_2",
                "title": "Mức 2: khá (chiến thuật Pareto)",
                "summary": "65% khối lượng trọng tâm",
                "description": "Ưu tiên các mục trọng tâm, bỏ phần mở rộng ít điểm.",
            },
            {
                "key": "tier_3",
                "title": "Mức 3: qua môn (MVP)",
                "summary": "35% khung sườn tối thiểu",
                "description": "Ưu tiên công thức và nội dung cốt lõi để đạt yêu cầu tối thiểu.",
            },
        ]
        card_columns = st.columns(3, gap="medium")
        for column, card in zip(card_columns, target_cards):
            tier_key = card["key"]
            is_locked = feasibility["tier_locked"][tier_key]
            is_selected = tier_key == selected_key
            if st.session_state.plan_confirmed and not is_selected:
                continue
            card_class = "asf-tier-card"
            if is_locked or st.session_state.plan_confirmed:
                card_class += " asf-tier-card-locked"
            elif is_selected:
                card_class += " asf-tier-card-selected"
            if st.session_state.plan_confirmed:
                state_label = '<span class="asf-tier-state">Đã chốt</span>'
            elif is_locked:
                state_label = (
                    '<span class="asf-tier-locked-label">Bị khóa</span>'
                )
            elif is_selected:
                state_label = '<span class="asf-tier-state">Đang chọn</span>'
            else:
                state_label = ""
            tier_minutes = feasibility["tier_minutes"][tier_key]
            st.markdown(
                f'<div class="{card_class}"><div class="asf-tier-card-head">'
                f'<span class="asf-tier-minutes">Thời lượng: '
                f'{fmt_mono(f"{tier_minutes} phút")}</span>{state_label}</div>'
                f'<h3>{html.escape(card["title"])}</h3>'
                f'<div class="asf-tier-summary">{html.escape(card["summary"])}</div>'
                f'<div class="asf-tier-description">{html.escape(card["description"])}</div>'
                f'<div class="asf-tier-description">{html.escape(feasibility["tier_lock_reasons"][tier_key])}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if not st.session_state.plan_confirmed and st.button(
                "Đang chọn" if is_selected else "Chọn mức này",
                key=f"tier_select_{tier_key}",
                type="primary" if is_selected else "secondary",
                disabled=is_locked or is_selected,
                use_container_width=True,
            ):
                st.session_state.target_tier = feasibility["tier_ids"][tier_key]
                st.session_state.feasibility_gate["selected_tier"] = st.session_state.target_tier
                persist_current_user_state()
                st.rerun()

        if not st.session_state.plan_confirmed:
            selected_locked = feasibility["tier_locked"][selected_key]
            if st.button(
                "Xác nhận mục tiêu",
                type="primary",
                use_container_width=True,
                disabled=selected_locked or bool(quota_validation_error),
                key="confirm_study_goal",
            ):
                handler_started = perf_counter()
                now = app_now
                study_preview = build_schedule(
                    sections,
                    st.session_state.target_tier,
                    daily_minutes,
                    start_date=st.session_state.start_date,
                )
                review_capacity = review_day_capacity(
                    study_preview,
                    current_deadline,
                    now=now,
                    start_date=st.session_state.start_date,
                )
                question_count = (
                    review_capacity["review_days"]
                    * review_question_count(daily_minutes)
                )
                with st.spinner(
                    "Đang tạo câu hỏi ôn tập từ tài liệu, có thể mất vài chục giây..."
                ):
                    question_result, planned_schedule = (
                        _generate_and_build_review_schedule(
                            sections,
                            question_count,
                            st.session_state.target_tier,
                            daily_minutes,
                            current_deadline,
                            st.session_state.start_date,
                            now,
                        )
                    )
                review_questions = question_result.get("questions") or []
                generation_warning = getattr(review_questions, "warning", None)
                if isinstance(planned_schedule, dict) and planned_schedule.get("error"):
                    ui_alert("danger", planned_schedule["error"])
                    st.stop()
                st.session_state.schedule = planned_schedule
                st.session_state.plan_confirmed = True
                st.session_state.early_review_task_id = None
                if question_result.get("automatic_fallback"):
                    st.session_state.review_question_notice = (
                        "warning", "Đang dùng bộ câu hỏi tạo tự động."
                    )
                if question_result.get("warning"):
                    st.session_state.review_question_notice = (
                        "warning",
                        f'Đang dùng bộ câu hỏi tạo tự động. {question_result["warning"]}',
                    )
                if generation_warning:
                    st.session_state.review_question_notice = (
                        "warning",
                        generation_warning,
                    )
                if question_count and not review_questions:
                    st.session_state.review_question_notice = (
                        "error",
                        "Không tạo được câu hỏi ôn tập từ nội dung tài liệu.",
                    )
                try:
                    persist_current_user_state()
                except ValueError as error:
                    st.session_state.plan_confirmed = False
                    st.session_state.schedule = []
                    ui_alert("danger", str(error))
                    st.stop()
                log.info(
                    "confirm_study_goal_handler_seconds=%.3f",
                    perf_counter() - handler_started,
                )
                st.rerun()
        else:
            review_count = sum(
                1 for task in st.session_state.schedule
                if task.get("task_type") == "review"
            )
            if review_count:
                ui_alert("info",
                    f"Kiến thức còn ít so với thời gian: {fmt_mono(review_count)} "
                    f"ngày cuối dành cho ôn tập."
                )
            notice = st.session_state.pop("review_question_notice", None)
            if notice:
                getattr(st, notice[0])(notice[1])
            if is_admin:
                with st.expander("Mở khóa mục tiêu (quản trị viên)", expanded=False):
                    if st.button("Mở khóa để chọn lại mục tiêu", key="unlock_study_goal"):
                        st.session_state.plan_confirmed = False
                        st.session_state.schedule = []
                        persist_current_user_state()
                        st.rerun()
            st.markdown("#### Lịch học theo ngày")
            render_plan_schedule_table(
                st.session_state.schedule, current_deadline
            )
            if st.button(
                "Sang Bước 3: không gian làm việc",
                type="primary",
                use_container_width=True,
                key="confirmed_plan_to_workspace",
            ):
                st.session_state.step = "3_workspace"
                persist_current_user_state()
                st.rerun()

    st.write("")
    if st.button("Quay lại Bước 1 (roadmap)", key="feasibility_back"):
        st.session_state.step = "1_input"
        persist_current_user_state()
        st.rerun()


# ==============================================================================
# BƯỚC 3: KHÔNG GIAN HỌC TẬP TẬP TRUNG
# ==============================================================================
elif st.session_state.step == "3_workspace":
    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = [{
            "role": "assistant",
            "text": (
                "Chào bạn! Mình là Trợ lý Ảo Hỗ trợ Bài tập. Mình giúp bạn tra cứu nhanh "
                "khái niệm/công thức trong tài liệu và gợi ý từng bước tư duy Socratic "
                "(TUYỆT ĐỐI không giải hộ hay viết hộ bài tập)."
            ),
            "refused": False,
            "sources": [],
        }]
    def submit_assistant_question(question):
        question = str(question or "").strip()
        if not question:
            return
        st.session_state.assistant_messages.append({
            "role": "user",
            "text": question,
            "refused": False,
            "sources": [],
        })
        reply = _answer_assistant_question(question)
        st.session_state.assistant_messages.append({
            "role": "assistant",
            **reply,
        })

    today = current_study_date()
    schedule_window = study_schedule_window(
        st.session_state.schedule,
        today,
        start_date=st.session_state.start_date,
    )
    tasks_by_date = schedule_window["tasks_by_date"]
    past_dates = schedule_window["past_dates"]
    current_tasks = schedule_window["current_tasks"]
    study_tasks = [
        task for task in st.session_state.schedule
        if task.get("task_type", "study") == "study"
    ]
    review_tasks = [
        task for task in st.session_state.schedule
        if task.get("task_type") == "review"
    ]
    learning_complete = all(task.get("checkout_verified") for task in study_tasks)
    review_unlocked = learning_complete
    active = next(
        (
            task for task in current_tasks
            if task.get("status") in {"active", "done", "completed"}
            and not task.get("checkout_verified")
            and (
                task.get("task_type", "study") == "study"
                or (task.get("task_type") == "review" and review_unlocked)
            )
        ),
        None,
    )
    early_review_id = st.session_state.get("early_review_task_id")
    if active is None and early_review_id:
        active = next(
            (
                task for task in review_tasks
                if str(task.get("id")) == str(early_review_id)
                and not task.get("checkout_verified")
            ),
            None,
        )
    frozen = st.session_state.simulated_overdue or any(
        task.get("status") == "dead" for task in st.session_state.schedule
    )
    workspace_grid = st.container(key="workspace_grid")
    col_tasks, col_assistant = workspace_grid.columns([1.1, 0.9], gap="large")

    with col_tasks:
        title_cols = st.columns([3, 1])
        with title_cols[0]:
            st.markdown("#### Danh sách đầu việc theo ngày")
        with title_cols[1]:
            st.markdown(
                f'<div class="asf-task-meta" style="text-align:right">Tổng '
                f'{schedule_window["total_tasks"]} đầu việc cần hoàn thành</div>',
                unsafe_allow_html=True,
            )

        completed_past_days = sum(
            1 for day in past_dates
            if study_day_is_checked_out(tasks_by_date[day])
        )
        past_dead_count = sum(
            1 for day in past_dates for task in tasks_by_date[day]
            if task.get("status") == "dead" and not task.get("checkout_verified")
        )
        if past_dates:
            with st.expander(
                f"Đã hoàn thành {completed_past_days} ngày trước"
                + (f" · {past_dead_count} đầu việc trễ hạn" if past_dead_count else ""),
                expanded=False,
            ):
                if past_dead_count:
                    ui_alert("warning",
                        f"Có {past_dead_count} đầu việc đã đóng băng; xem Bước 04 để tái lập lịch."
                    )
                for past_date in past_dates:
                    day_tasks = tasks_by_date[past_date]
                    day_done = study_day_is_checked_out(day_tasks)
                    label = "Hoàn thành" if day_done else (
                        "Đóng băng" if any(task.get("status") == "dead" for task in day_tasks)
                        else "Chưa nghiệm thu"
                    )
                    st.markdown(
                        f'<div class="asf-caption">{fmt_mono(past_date.strftime("%d/%m"))} · '
                        f'Ngày {fmt_mono(day_tasks[0].get("day", "?"))} · {label}</div>',
                        unsafe_allow_html=True,
                    )

        def render_workspace_task(task, preview=False):
            status = task.get("status", "active")
            task_active = task is active
            is_review = task.get("task_type") == "review"
            is_free = task.get("task_type") == "free"
            status_labels = {
                "active": ("Đang thực hiện", "var(--info)"),
                "done": ("Hoàn thành", "var(--success)"),
                "completed": ("Hoàn thành", "var(--success)"),
                "dead": ("Đóng băng", "var(--text-subtle)"),
            }
            status_label, status_color = status_labels.get(status, ("Đang thực hiện", "var(--info)"))
            if is_review:
                status_label, status_color = "Ôn tập", "var(--info)"
            if preview and not (is_review and review_unlocked and task_active):
                status_label, status_color = "Sắp tới · khóa", "var(--text-subtle)"
            if is_review and not review_unlocked:
                status_label, status_color = "Khóa đến khi học xong", "var(--text-subtle)"
            status_class = (
                "asf-task-dead-label" if status == "dead"
                else "asf-task-done-label" if status in {"done", "completed"}
                else "asf-task-active-label"
            )
            card_state = (
                "preview" if preview
                else "active" if task_active
                else "dead" if status == "dead"
                else "done" if status in {"done", "completed"}
                else "default"
            )
            studied = int(task.get("studied_minutes", 0))
            plan = int(task.get("plan_minutes", 0))
            progress = min(100, int(studied * 100 / max(1, plan)))
            task_day = int(task["day"])
            task_pages = task["pages"]
            st.markdown(
                f'<div class="asf-work-task asf-work-task-{card_state}">'
                f'<div class="asf-task-row"><span class="asf-task-meta">Ngày {fmt_mono(task_day)} · '
                f'{fmt_mono(_display_task_date(task))} · '
                f'{fmt_mono(task_pages)} · Kế hoạch: {fmt_mono(f"{plan} phút")}</span>'
                f'<span class="asf-task-status {status_class}">'
                f'{status_label}</span></div>'
                f'<div class="asf-work-title">{html.escape(str(task["title"]))}</div>'
                f'<div class="asf-task-meta"><strong>Mục tiêu phiên:</strong> '
                f'{html.escape(str(task["session_goal"]))}</div>'
                f'<div class="asf-task-row asf-task-progress" style="margin-top:12px"><span class="asf-task-meta">'
                f'Tiến độ thời gian đầu tư: {fmt_mono(f"{studied} / {plan} phút")}</span>'
                f'<span class="asf-task-progress-percent">{fmt_mono(f"{progress}%")}</span></div>'
                f'<div class="asf-work-progress"><div style="width:{progress}%"></div></div></div>',
                unsafe_allow_html=True,
            )
            if is_free:
                return
            action_cols = st.columns([1, 1.8])
            with action_cols[0]:
                if not is_review and st.button(
                    "+ 10p đã học",
                    key=f"credit_10_{task['id']}",
                    disabled=(
                        preview or frozen or status != "active" or studied >= plan
                    ),
                ):
                    credit_minutes([task], 10)
                    persist_current_user_state()
                    st.rerun()
            with action_cols[1]:
                can_checkout = (
                    status in {"active", "done", "completed"}
                    and not task.get("checkout_verified")
                )
                if st.button(
                    "Làm bài ôn tập" if is_review else "Chấm công mục này",
                    key=f"checkout_task_{task['id']}",
                    type="primary",
                    use_container_width=True,
                    disabled=(
                        (preview and not (is_review and review_unlocked and task_active))
                        or frozen or not can_checkout
                        or (is_review and not review_unlocked)
                    ),
                ):
                    st.session_state.checkout_task_id = task["id"]
                    st.session_state.step = "4_discipline"
                    persist_current_user_state()
                    st.rerun()

        if current_tasks:
            st.markdown("**Hôm nay**")
            for task in current_tasks:
                if task.get("task_type") == "free":
                    continue
                render_workspace_task(task)
        else:
            ui_alert("info", "Hôm nay không có đầu việc được lên lịch.")

        if review_unlocked:
            next_review = next(
                (
                    task for task in review_tasks
                    if not task.get("checkout_verified")
                    and scheduled_date_for_task(task, today) > today
                ),
                None,
            )
            if next_review and not any(
                task.get("task_type") == "review" for task in current_tasks
            ):
                if st.button("Ôn tập sớm", key="start_review_early"):
                    st.session_state.early_review_task_id = next_review["id"]
                    next_review["review_started_early"] = True
                    persist_current_user_state()
                    st.rerun()
                if str(early_review_id) == str(next_review.get("id")):
                    render_workspace_task(next_review, preview=True)

        render_document_reader(sections, active)

        st.write("")
        footer_cols = st.columns([1, 1.6])
        with footer_cols[0]:
            if st.button("Quay lại Bước 2", use_container_width=True, key="workspace_back"):
                st.session_state.step = "2_feasibility"
                persist_current_user_state()
                st.rerun()
        with footer_cols[1]:
            if st.button(
                "Làm bài ôn tập" if active and active.get("task_type") == "review"
                else "Sang Bước 4: nghiệm thu",
                type="primary",
                use_container_width=True,
                key="workspace_to_checkout",
                disabled=frozen or not active,
            ):
                st.session_state.checkout_task_id = active["id"]
                st.session_state.step = "4_discipline"
                persist_current_user_state()
                st.rerun()

    with col_assistant:
        st.markdown("#### Trợ lý ảo hỗ trợ bài tập")
        st.markdown("**Gợi ý câu hỏi hỗ trợ bài tập:**")
        if st.button(
            "Gợi ý hướng tư duy mục này",
            key="suggest_active_task",
            disabled=active is None or frozen,
        ):
            submit_assistant_question(
                f"Gợi ý hướng tư duy cho mục {active['title']}" if active else ""
            )
            st.rerun()

        with st.container(height=420, border=True):
            for message in st.session_state.assistant_messages:
                role = message.get("role", "assistant")
                with st.chat_message(role):
                    if role == "assistant":
                        if message.get("refused"):
                            ui_alert("warning", message.get("text", ""))
                        else:
                            st.markdown(message.get("text", ""))
                        mode_label = (
                            "Gợi ý hướng làm"
                            if message.get("mode") == "guide"
                            else "Tra cứu"
                        )
                        source_pages = message.get("source_pages")
                        if source_pages:
                            st.markdown(
                                f'<div class="asf-caption">Nguồn: trang {fmt_mono(source_pages)}</div>',
                                unsafe_allow_html=True,
                            )
                        if not message.get("found", True) and not message.get("refused"):
                            st.caption(
                                "Hãy hỏi một khái niệm hoặc công thức cụ thể có trong tài liệu."
                            )
                        words = len(str(message.get("text", "")).split())
                        left, right = st.columns([2, 1])
                        with left:
                            label = (
                                "Đã từ chối yêu cầu làm hộ"
                                if message.get("refused")
                                else f"{mode_label} · Không làm hộ"
                            )
                            st.markdown(f'<span class="asf-chat-meta">{label}</span>', unsafe_allow_html=True)
                        with right:
                            st.markdown(
                                f'<div class="asf-chat-meta" style="text-align:right">'
                                f'{fmt_mono(f"{words} / {ASSISTANT_MAX_WORDS} từ")}</div>',
                                unsafe_allow_html=True,
                            )
                    else:
                        st.text(message.get("text", ""))

        with st.form("assistant_question_form", clear_on_submit=True):
            question = st.text_input(
                "Hỏi gợi ý bài tập hoặc khái niệm (không làm hộ)...",
                placeholder="Nhập câu hỏi của bạn",
            )
            ask = st.form_submit_button("Hỏi gợi ý", type="primary", use_container_width=True)
        if ask:
            if frozen:
                ui_alert("warning", "Lộ trình đang đóng băng; trợ lý tạm thời không khả dụng.")
            elif question.strip():
                submit_assistant_question(question)
                st.rerun()


# ==============================================================================
# BƯỚC 4: NGHIỆM THU KỶ LUẬT & TÁI LẬP LỊCH THÍCH ỨNG
# ==============================================================================
elif st.session_state.step == "4_discipline":
    st.markdown(
        '<div class="asf-discipline-header">'
        '<div><div class="asf-discipline-title">Nghiệm thu & chuyển xám</div>'
        '<div class="asf-discipline-subtitle">Xác nhận tiến độ hôm nay và duy trì chuỗi học tập</div></div>'
        f'<div>{get_streak_badge_html()}</div>'
        '</div>',
        unsafe_allow_html=True,
    )
    has_dead_tasks = any(
        task.get("status") == "dead" and not task.get("checkout_verified")
        for task in st.session_state.schedule
    )
    if st.session_state.simulated_overdue or has_dead_tasks:
        st.markdown(
            f'<div class="asf-overdue-banner"><strong>Phát hiện gián đoạn học tập quá {OVERDUE_GRACE_HOURS} giờ</strong>'
            '<div>Nhiệm vụ chưa nghiệm thu đã được đóng băng. Hãy hạ mục tiêu, tinh gọn khối lượng '
            'và bắt đầu lại chuỗi học tập.</div></div>',
            unsafe_allow_html=True,
        )

    col_checkout, col_state = st.columns([1.1, 0.9], gap="large")
    with col_checkout:
        with st.container(border=True):
            st.markdown("#### 1. Cửa sổ nghiệm thu cuối ngày")
            today = current_study_date(
                day_offset=st.session_state.today_offset_days
            )
            if has_dead_tasks or st.session_state.simulated_overdue:
                st.markdown("**Các đầu việc đang đóng băng**")
                for task in st.session_state.schedule:
                    if task.get("status") == "dead" and not task.get("checkout_verified"):
                        st.markdown(
                            f'<div class="asf-work-task asf-work-task-dead">'
                            f'<div class="asf-task-meta">Ngày {int(task.get("day", 1))} · '
                            f'{html.escape(str(task.get("pages", "Chưa xác định")))}</div>'
                            f'<div class="asf-work-title">{html.escape(str(task.get("title", "")))}</div>'
                            f'<span class="asf-checkout-dead">Đóng băng</span></div>',
                            unsafe_allow_html=True,
                        )
                st.caption("Nhiệm vụ đã đóng băng, hãy tái lập lịch thích ứng.")
            elif not st.session_state.schedule:
                ui_alert("info", "Chưa có đầu việc cần nghiệm thu. Hãy hoàn tất Bước 1 và Bước 2 trước.")
            elif not any(
                scheduled_date_for_task(task, today) <= today
                or (
                    task.get("task_type") == "review"
                    and task.get("review_started_early")
                )
                for task in st.session_state.schedule
            ):
                ui_alert("info", "Chưa có đầu việc đến ngày học hoặc nghiệm thu.")
            else:
                tasks = checkout_eligible_tasks(
                    st.session_state.schedule,
                    today,
                    start_date=st.session_state.start_date,
                    day_offset=st.session_state.today_offset_days,
                )
                task_by_label = {}
                for index, task in enumerate(tasks, start=1):
                    short_title = str(task.get("title") or "Đầu việc").strip()
                    if len(short_title) > 28:
                        short_title = short_title[:25].rstrip() + "..."
                    label = (
                        f"Ngày {int(task.get('day', 1))} · "
                        f"{_display_task_date(task)}: {short_title}"
                    )
                    if label in task_by_label:
                        label = f"{label} · Phần {index}"
                    task_by_label[label] = task

                preferred_id = st.session_state.get("checkout_task_id")
                default_task = next(
                    (task for task in tasks if str(task.get("id")) == str(preferred_id)),
                    None,
                )
                if default_task is None or default_task.get("checkout_verified"):
                    default_task = active_task(tasks)
                if default_task is None:
                    default_task = next(
                        (task for task in tasks if not task.get("checkout_verified")),
                        tasks[0],
                    )
                default_label = next(
                    label for label, task in task_by_label.items() if task is default_task
                )
                if st.session_state.get("checkout_task_selector") not in task_by_label:
                    st.session_state.checkout_task_selector = default_label
                selected_label = st.segmented_control(
                    "Chọn đầu việc cần nghiệm thu",
                    options=list(task_by_label),
                    selection_mode="single",
                    key="checkout_task_selector",
                )
                task_today = task_by_label.get(selected_label, default_task)
                st.session_state.checkout_task_id = task_today.get("id")

                section = next(
                    (
                        item for item in st.session_state.sections
                        if str(item.get("id")) == str(task_today.get("section_id"))
                    ),
                    {},
                )
                already_checked_out = bool(task_today.get("checkout_verified"))
                is_dead = task_today.get("status") == "dead" and not already_checked_out
                is_review_task = task_today.get("task_type") == "review"
                if already_checked_out:
                    state_label, state_class = "Đã nghiệm thu", "asf-checkout-completed"
                elif is_dead:
                    state_label, state_class = "Đóng băng", "asf-checkout-dead"
                else:
                    state_label, state_class = (
                        ("Ôn tập", "asf-checkout-active")
                        if is_review_task else
                        ("Đang thực hiện (chờ nghiệm thu)", "asf-checkout-active")
                    )
                checkout_day = int(task_today.get("day", 1))
                checkout_pages = task_today.get("pages", "Chưa xác định")
                checkout_minutes = int(
                    task_today.get("plan_minutes", task_today.get("duration", 0)) or 0
                )
                st.markdown(
                    f'<div class="asf-checkout-card">'
                    f'<div class="asf-task-row"><span class="asf-task-meta">Ngày '
                    f'{fmt_mono(checkout_day)} · '
                    f'{fmt_mono(_display_task_date(task_today))} · '
                    f'{fmt_mono(checkout_pages)} · '
                    f'{fmt_mono(f"{checkout_minutes} phút")}</span>'
                    f'<span class="{state_class}">{state_label}</span></div>'
                    f'<div class="asf-work-title">{html.escape(str(task_today.get("title", "Đầu việc")))}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                branch = st.session_state.study_branch
                if already_checked_out:
                    ui_alert("success", "Đã hoàn thành và nghiệm thu.")
                    if is_review_task:
                        _render_review_task(task_today, True, is_dead)
                    if task_today.get("checkout_success_message"):
                        st.markdown(
                            f'<div class="asf-checkout-success">{html.escape(task_today["checkout_success_message"])}</div>',
                            unsafe_allow_html=True,
                        )
                elif is_dead:
                    st.caption("Nhiệm vụ đã đóng băng, hãy tái lập lịch thích ứng.")
                elif is_review_task:
                    _render_review_task(task_today, False, is_dead)
                elif branch == "theory":
                    quizzes = section.get("quizzes") or []
                    if not quizzes and isinstance(section.get("quiz"), dict):
                        quiz_item = section["quiz"]
                        if quiz_item.get("question"):
                            quizzes = [quiz_item]
                    quizzes = [item for item in quizzes if isinstance(item, dict)]
                    if quizzes:
                        used_quiz_ids = set(section.get("checkout_used_questions") or [])
                        candidate_quiz = next(
                            (
                                item for item in quizzes
                                if str(item.get("id", "")) not in used_quiz_ids
                            ),
                            quizzes[0],
                        )
                        candidate_quiz = normalize_quiz(candidate_quiz) or {}
                        quiz_id = str(candidate_quiz.get("id") or "quiz_01")
                        options = candidate_quiz.get("options")
                        options = options if isinstance(options, dict) else {}
                        correct_letter = str(candidate_quiz.get("correct_answer") or "").upper()
                        correct_text = str(options.get(correct_letter) or "").strip()
                        answers = [str(value).strip() for value in options.values() if str(value).strip()]
                        valid_quiz = (
                            candidate_quiz.get("question")
                            and len(answers) in {3, 4}
                            and correct_text
                            and correct_text in answers
                        )
                    else:
                        valid_quiz = False

                    if valid_quiz:
                        mcq = task_today.get("checkout_mcq")
                        if not isinstance(mcq, dict) or mcq.get("quiz_id") != quiz_id:
                            random.Random(f"{task_today.get('id')}:{quiz_id}").shuffle(answers)
                            choices = {
                                f"{chr(65 + index)}. {answer}": answer
                                for index, answer in enumerate(answers)
                            }
                            correct_choice = next(
                                (choice for choice, answer in choices.items() if answer == correct_text),
                                None,
                            )
                            mcq = {
                                "quiz_id": quiz_id,
                                "question": str(candidate_quiz["question"]),
                                "choices": choices,
                                "correct_choice": correct_choice,
                            }
                            task_today["checkout_mcq"] = mcq
                        task_today["verification_question"] = mcq["question"]
                        st.divider()
                        st.markdown(
                            f"**Câu hỏi Xác thực Chấm công:** {html.escape(mcq['question'])}"
                        )
                        answer_choice = st.radio(
                            "Chọn một đáp án",
                            options=list(mcq["choices"]),
                            index=None,
                            key=f"checkout_answer_{task_today.get('id')}",
                        )
                        if st.button(
                            "Xác nhận Trả lời & Chấm công Màu Xanh",
                            key=f"checkout_confirm_{task_today.get('id')}",
                            type="primary",
                            use_container_width=True,
                            disabled=not answer_choice,
                        ):
                            if answer_choice == mcq.get("correct_choice"):
                                _mark_task_checked_out(task_today, section, quiz_id)
                                st.rerun()
                            else:
                                ui_alert("danger",
                                    f"Câu trả lời chưa chính xác, hãy xem lại "
                                    f"{task_today.get('pages', 'phần này')} rồi thử lại."
                                )
                    else:
                        free_check = task_today.setdefault("checkout_free_response", {})
                        if not free_check.get("question"):
                            if st.button(
                                "Tạo câu hỏi tự luận ngắn",
                                key=f"checkout_free_generate_{task_today.get('id')}",
                                use_container_width=True,
                            ):
                                generated = gateway.checkout_generate(
                                    "A",
                                    sections=[section],
                                    n=1,
                                )
                                questions = generated.get("questions") or []
                                if questions and questions[0].get("question"):
                                    question = questions[0]
                                    free_check.update({
                                        "question": str(question["question"]),
                                        "reference_answer": str(question.get("reference_answer") or ""),
                                        "result": None,
                                    })
                                else:
                                    ui_alert("warning", "Chưa thể tạo câu hỏi nghiệm thu. Vui lòng thử lại sau.")
                                persist_current_user_state()
                                st.rerun()
                        else:
                            st.markdown(
                                f"**Câu hỏi Xác thực Chấm công:** "
                                f"{html.escape(free_check['question'])}"
                            )
                            student_answer = st.text_area(
                                "Câu trả lời ngắn",
                                key=f"checkout_free_answer_{task_today.get('id')}",
                                disabled=already_checked_out or is_dead,
                            )
                            if st.button(
                                "Gửi câu trả lời để nghiệm thu",
                                key=f"checkout_free_grade_{task_today.get('id')}",
                                type="primary",
                                disabled=not student_answer.strip(),
                                use_container_width=True,
                            ):
                                result = gateway.checkout_grade(
                                    "A",
                                    question=free_check["question"],
                                    reference_answer=free_check["reference_answer"],
                                    student_answer=student_answer,
                                )
                                if result.get("error"):
                                    ui_alert("warning", "Chưa thể chấm câu trả lời lúc này. Vui lòng thử lại.")
                                elif result.get("passed"):
                                    _mark_task_checked_out(task_today, section)
                                    st.rerun()
                                else:
                                    free_check["result"] = result
                                    st.markdown(
                                        f'<div class="asf-warning">Điểm: '
                                        f'{fmt_mono(f"{result.get("score", 0)}/10")} · Chưa đạt. '
                                        f'{html.escape(str(result.get("feedback", "")))}</div>',
                                        unsafe_allow_html=True,
                                    )
                                    persist_current_user_state()
                            if free_check.get("result"):
                                result = free_check["result"]
                                st.markdown(
                                    f'<div class="asf-caption">Điểm lần trước: '
                                    f'{fmt_mono(f"{result.get("score", 0)}/10")} · '
                                    f'{html.escape(str(result.get("feedback", "")))}</div>',
                                    unsafe_allow_html=True,
                                )
                else:
                    ui_alert("info", "Nhánh B bắt buộc hoàn thành Verbal Check để nghiệm thu đầu việc.")

                if not is_review_task:
                    st.divider()
                    st.markdown("**Cơ chế Verbal Check (Hỏi xoáy 1 câu vào đoạn văn/code vừa nộp)**")
                    if branch == "theory":
                        st.caption("Tùy chọn ở Nhánh A; kết quả không ảnh hưởng nghiệm thu.")
                    verbal_state = task_today.setdefault("verbal_check", {})
                    submission_text = st.text_area(
                        "Dán bài nộp",
                        value=verbal_state.get("submission_text", ""),
                        placeholder="Dán đoạn văn hoặc code của bạn để hệ thống tạo một câu hỏi giải thích.",
                        key=f"verbal_submission_{task_today.get('id')}",
                        disabled=already_checked_out or is_dead,
                    )
                    if st.button(
                        "Sinh câu hỏi xoáy từ đoạn bài vừa nộp",
                        key=f"verbal_generate_{task_today.get('id')}",
                        disabled=already_checked_out or is_dead or not submission_text.strip(),
                        use_container_width=True,
                    ):
                        try:
                            generated = gateway.verbal_generate(
                                submission_text=submission_text,
                                assignment_text=st.session_state.get("assignment_text", ""),
                            )
                            if generated.get("error") or not generated.get("question"):
                                st.session_state.verbal_check_notice = (
                                    "warning",
                                    "Chưa thể tạo câu hỏi. Hãy dán đoạn bài dài hơn rồi thử lại.",
                                )
                            else:
                                verbal_state.update({
                                    "submission_text": submission_text,
                                    "question": generated["question"],
                                    "target_excerpt": generated.get("target_excerpt", ""),
                                    "expected_points": generated.get("expected_points", []),
                                    "result": None,
                                })
                                task_today["verification_question"] = generated["question"]
                                st.session_state.verbal_check_notice = None
                                persist_current_user_state()
                        except Exception:
                            st.session_state.verbal_check_notice = (
                                "warning",
                                "Chưa thể tạo câu hỏi lúc này. Vui lòng thử lại sau.",
                            )
                        st.rerun()

                    notice = st.session_state.pop("verbal_check_notice", None)
                    if notice:
                        ui_alert("warning", notice[1])
                    if verbal_state.get("question"):
                        st.markdown(
                            f'<div class="asf-verbal-question"><strong>{html.escape(str(verbal_state["question"]))}</strong>'
                            f'<blockquote>{html.escape(str(verbal_state.get("target_excerpt", "")))}</blockquote></div>',
                            unsafe_allow_html=True,
                        )
                        verbal_answer = st.text_area(
                            "Câu trả lời của bạn",
                            key=f"verbal_answer_{task_today.get('id')}",
                            disabled=already_checked_out or is_dead,
                        )
                        if st.button(
                            "Gửi câu trả lời",
                            key=f"verbal_grade_{task_today.get('id')}",
                            disabled=already_checked_out or is_dead or not verbal_answer.strip(),
                            type="primary",
                            use_container_width=True,
                        ):
                            try:
                                result = gateway.verbal_grade(
                                    question=verbal_state["question"],
                                    target_excerpt=verbal_state.get("target_excerpt", ""),
                                    student_answer=verbal_answer,
                                    submission_text=verbal_state.get("submission_text", ""),
                                    expected_points=verbal_state.get("expected_points", []),
                                )
                                if result.get("error"):
                                    st.session_state.verbal_check_notice = (
                                        "warning",
                                        "Chưa thể chấm câu trả lời. Vui lòng thử lại.",
                                    )
                                else:
                                    feedback = str(result.get("feedback", "")).strip()
                                    if "LLM không khả dụng" in feedback:
                                        feedback = "Mình đã đánh giá câu trả lời dựa trên nội dung và các ý chính bạn nêu."
                                    verbal_state["result"] = {
                                        "score": result.get("score", 0),
                                        "passed": bool(result.get("passed")),
                                        "feedback": feedback,
                                    }
                                    if verbal_state["result"]["passed"] and branch == "deadline":
                                        _mark_task_checked_out(task_today, section)
                                    persist_current_user_state()
                                    st.session_state.verbal_check_notice = None
                            except Exception:
                                st.session_state.verbal_check_notice = (
                                    "warning",
                                    "Chưa thể chấm câu trả lời lúc này. Vui lòng thử lại sau.",
                                )
                            st.rerun()
                        result = verbal_state.get("result")
                        if result:
                            if result.get("passed"):
                                st.markdown(
                                    f'<div class="asf-checkout-success">Điểm: '
                                    f'{fmt_mono(f"{result.get("score", 0)}/10")} · Đạt</div>',
                                    unsafe_allow_html=True,
                                )
                            else:
                                st.markdown(
                                    f'<div class="asf-warning">Điểm: '
                                    f'{fmt_mono(f"{result.get("score", 0)}/10")} · Chưa đạt</div>',
                                    unsafe_allow_html=True,
                                )
                            st.write(result.get("feedback", ""))

            if st.button(
                "Quay lại Bước 3 (không gian làm việc)",
                key="checkout_back_workspace",
            ):
                st.session_state.step = "3_workspace"
                persist_current_user_state()
                st.rerun()

    with col_state:
        with st.container(border=True):
            st.markdown("#### 2. Lịch nghiệm thu & chuỗi kỷ luật")
            if has_dead_tasks or st.session_state.simulated_overdue:
                ui_alert("danger", "Kế hoạch học tập bị dừng.")
            if st.session_state.schedule:
                day_statuses = {
                    item["day"]: item
                    for item in study_days_status(
                        st.session_state.schedule,
                        start_date=st.session_state.start_date,
                        now=current_study_datetime(
                            day_offset=st.session_state.today_offset_days
                        ),
                    )
                }
                tasks_by_day = {}
                for task in st.session_state.schedule:
                    if not isinstance(task, dict) or task.get("task_type") == "free":
                        continue
                    try:
                        day = max(1, int(task.get("day", 1)))
                    except (TypeError, ValueError):
                        day = 1
                    tasks_by_day.setdefault(day, []).append(task)
                for day in sorted(tasks_by_day):
                    day_tasks = tasks_by_day[day]
                    day_state = day_statuses.get(day, {})
                    checked = bool(day_state.get("checked_out"))
                    task_date = scheduled_date_for_task(
                        day_tasks[0],
                        st.session_state.start_date,
                    )
                    status_label = "Đã nghiệm thu" if checked else "Chưa nghiệm thu"
                    status_class = (
                        "asf-checkout-completed" if checked else "asf-checkout-active"
                    )
                    st.markdown(
                        f'<div class="asf-day-checkout-row">'
                        f'<div><strong>Ngày {fmt_mono(day)}</strong> · '
                        f'{fmt_mono(task_date.strftime("%d/%m"))}'
                        f'<div class="asf-caption">{len(day_tasks)} đầu việc</div></div>'
                        f'<span class="{status_class}">{status_label}</span></div>',
                        unsafe_allow_html=True,
                    )
            elif not has_dead_tasks and not st.session_state.simulated_overdue:
                ui_alert("info", "Chưa có kế hoạch học tập.")

        if is_admin:
            with st.expander("Trạng thái dữ liệu hệ thống (JSON)", expanded=False):
                system_state = build_system_state(st.session_state)
                st.code(
                    json.dumps(system_state, ensure_ascii=False, indent=2),
                    language="json",
                )
        if has_dead_tasks or st.session_state.simulated_overdue:
            with st.container(border=True):
                st.markdown("#### Giải pháp thích ứng")
                st.write(
                    "Hệ thống sẽ hạ mục tiêu xuống mức an toàn kế tiếp, tinh gọn khối lượng "
                    "chưa nghiệm thu và đưa chuỗi học tập về 0."
                )
                if st.button(
                    "Kích hoạt tái lập lịch thích ứng",
                    type="primary",
                    use_container_width=True,
                    key="reschedule_after_overdue",
                ):
                    reschedule_after_overdue(
                        st.session_state,
                        now=current_study_datetime(
                            day_offset=st.session_state.today_offset_days
                        ),
                    )
                    st.session_state.step = "3_workspace"
                    persist_current_user_state()
                    st.rerun()
