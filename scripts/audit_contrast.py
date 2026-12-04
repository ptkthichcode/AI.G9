#!/usr/bin/env python3
"""Measure visible text contrast in a running Streamlit app with Playwright."""

import argparse
import datetime
import os
import pathlib
import secrets
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Playwright is missing; install with `pip install playwright && playwright install chromium`.")
    raise SystemExit(0)


STEPS = [
    ("1_input", "1. Roadmap"),
    ("2_feasibility", "2. Mục tiêu"),
    ("3_workspace", "3. Làm việc"),
    ("4_discipline", "4. Chuyển Xám"),
]

COLLECT_TEXT = r"""
() => {
  const selectors = 'p,span,div,label,button,a,input,textarea,h1,h2,h3,h4,h5,h6,li,[data-testid="stCaptionContainer"]';
  const nodes = [...document.querySelectorAll(selectors)];
  const visible = el => {
    const style = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    if (el.matches('input[type="radio"], input[type="checkbox"]')) return false;
    if (el.querySelector('[data-testid="stIconMaterial"]')) return false;
    for (let parent = el; parent && parent !== document.body; parent = parent.parentElement) {
      const parentStyle = getComputedStyle(parent);
      if (parentStyle.clipPath === 'inset(50%)' ||
          (parentStyle.position === 'absolute' && parent.offsetWidth <= 1 && parent.offsetHeight <= 1)) return false;
    }
    return style.display !== 'none' && style.visibility !== 'hidden' &&
      Number(style.opacity) !== 0 && rect.width > 0 && rect.height > 0 &&
      rect.bottom > 0 && rect.right > 0 && rect.top < innerHeight && rect.left < innerWidth &&
      el.getAttribute('aria-hidden') !== 'true';
  };
  const directText = el => [...el.childNodes]
    .filter(node => node.nodeType === Node.TEXT_NODE)
    .map(node => node.textContent).join(' ').replace(/\s+/g, ' ').trim();
  return nodes.filter(el => {
    if (!visible(el) || el.closest('[data-testid="stIconMaterial"],span[class*="material" i],.material-icons,.material-symbols-rounded,.material-symbols-outlined')) return false;
    const text = directText(el);
    const value = ['INPUT', 'TEXTAREA'].includes(el.tagName) ? (el.value || el.placeholder || '') : '';
    return Boolean(text || value);
  }).map(el => {
    const style = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    const text = directText(el) || (['INPUT', 'TEXTAREA'].includes(el.tagName) ? (el.value || el.placeholder || '') : '');
    const chain = [];
    for (let node = el; node && node.nodeType === Node.ELEMENT_NODE; node = node.parentElement) {
      const bg = getComputedStyle(node).backgroundColor;
      if (bg && bg !== 'transparent' && bg !== 'rgba(0, 0, 0, 0)') {
        chain.push({bg, selector: node.tagName.toLowerCase() + (node.id ? '#' + node.id : '') + (node.getAttribute('data-testid') ? '[data-testid="' + node.getAttribute('data-testid') + '"]' : '')});
      }
    }
    return {
      selector: el.tagName.toLowerCase() +
        (el.id ? '#' + el.id : '') +
        (el.getAttribute('data-testid') ? '[data-testid="' + el.getAttribute('data-testid') + '"]' : '') +
        (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : ''),
      text: text.slice(0, 180),
      color: style.color,
      background: chain[0]?.bg || getComputedStyle(document.body).backgroundColor,
      backgroundChain: chain,
      fontSize: style.fontSize,
      fontWeight: style.fontWeight,
      tag: el.tagName.toLowerCase(),
      inputType: el.type || '',
      rect: {x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height)}
    };
  });
}
"""


def _rgba(value):
    value = value.strip().lower()
    if value.startswith("#"):
        raw = value[1:]
        if len(raw) in (3, 4):
            raw = "".join(character * 2 for character in raw)
        channels = [int(raw[index:index + 2], 16) for index in (0, 2, 4)]
        alpha = int(raw[6:8], 16) / 255 if len(raw) == 8 else 1.0
        return (*channels, alpha)
    if value.startswith("rgb"):
        parts = value[value.index("(") + 1:value.rindex(")")].split(",")
        channels = [float(part.strip().replace("%", "")) for part in parts[:3]]
        if "%" in value:
            channels = [round(channel * 2.55) for channel in channels]
        alpha = float(parts[3].strip()) if len(parts) > 3 else 1.0
        return (*channels, alpha)
    return (0, 0, 0, 1)


def _composite(foreground, background):
    fr, fg, fb, fa = foreground
    br, bg, bb, ba = background
    alpha = fa + ba * (1 - fa)
    if not alpha:
        return (0, 0, 0, 0)
    return (
        (fr * fa + br * ba * (1 - fa)) / alpha,
        (fg * fa + bg * ba * (1 - fa)) / alpha,
        (fb * fa + bb * ba * (1 - fa)) / alpha,
        alpha,
    )


def _luminance(color):
    channels = []
    for value in color[:3]:
        value /= 255
        channels.append(value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast(foreground, background):
    fg = _rgba(foreground)
    bg = _rgba(background)
    if fg[3] < 1:
        fg = _composite(fg, bg)
    light, dark = sorted((_luminance(fg), _luminance(bg)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _threshold(item):
    try:
        size = float(item["fontSize"].removesuffix("px"))
        weight = int(item["fontWeight"])
    except (ValueError, TypeError):
        size, weight = 16, 400
    return 3.0 if size >= 24 or (size >= 19 and weight >= 700) else 4.5


def _ensure_app(url):
    try:
        with urllib.request.urlopen(url, timeout=2):
            return True
    except (urllib.error.URLError, TimeoutError):
        print(f"Streamlit app is not reachable at {url}; start it with `streamlit run frontend/app.py`.")
        return False


def _prepare_audit_user(password):
    import sqlite3
    from core.schedule_logic import current_study_date
    from frontend import auth_db

    auth_db.init_db()
    username = f"contrast_audit_{os.getpid()}"
    ok, result = auth_db.register_user(username, password, "Contrast Audit")
    if not ok:
        raise RuntimeError(f"Could not create temporary audit user: {result}")
    ok, user = auth_db.login_user(username, password)
    today = current_study_date()
    sections = [{
        "id": "SEC_AUDIT",
        "title": "Bài học đo tương phản",
        "pages": "Trang 1-3",
        "difficulty": "MEDIUM",
        "duration": 120,
        "deducted": False,
        "key_points": ["Khái niệm", "Ví dụ"],
        "content": "Nội dung mẫu cho phép kiểm tra hiển thị và trợ lý.",
        "quiz": {"question": "Khái niệm chính là gì?", "options": {"A": "A", "B": "B", "C": "C"}, "correct_answer": "A"},
        "quizzes": [],
    }]
    schedule = []
    for day in range(1, 5):
        schedule.append({
            "id": f"AUDIT_TASK_{day}",
            "section_id": "SEC_AUDIT",
            "day": day,
            "scheduled_date": (today + datetime.timedelta(days=day - 1)).isoformat(),
            "title": f"Đầu việc kiểm tra ngày {day}",
            "pages": f"Trang {day}-{day + 1}",
            "plan_minutes": 30,
            "studied_minutes": 0,
            "status": "active",
            "checkout_verified": False,
            "session_goal": "Đọc nội dung và giải thích khái niệm.",
            "verification_question": "Khái niệm chính là gì?",
            "checkout_mcq": {"question": "Câu hỏi mẫu?", "options": {"A": "Một", "B": "Hai", "C": "Ba"}, "correct_answer": "A"},
        })
    auth_db.save_user_data(
        user_id=user["id"],
        streak_days=0,
        streak_lit=False,
        target_tier="tier_1",
        deadline_date=today + datetime.timedelta(days=7),
        daily_time_budget=1.5,
        sections=sections,
        schedule=schedule,
        simulated_overdue=False,
        step="1_input",
        deadline_time=datetime.time(23, 59),
        study_branch="theory",
        study_status="continue",
        document_title="Tài liệu đo tương phản",
        timer_state={
            "mode": "pomodoro", "status": "idle", "total_seconds": 1500,
            "end_ts": None, "remaining_seconds": 1500, "credited_seconds": 0,
        },
    )
    return username, auth_db.DB_PATH


def _cleanup_audit_user(username, database_path):
    import sqlite3

    with sqlite3.connect(database_path) as connection:
        connection.execute(
            "DELETE FROM user_learning_data WHERE user_id = (SELECT id FROM users WHERE username = ?)",
            (username,),
        )
        connection.execute("DELETE FROM users WHERE username = ?", (username,))


def run_audit(url, username, password):
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)

        if page.get_by_label("Tên đăng nhập:").count():
            page.get_by_label("Tên đăng nhập:").first.fill(username)
            page.get_by_label("Mật khẩu:").first.fill(password)
            page.get_by_test_id("stBaseButton-primaryFormSubmit").first.click()
            page.wait_for_timeout(2500)

        if page.get_by_role("button", name="Tài khoản", exact=True).count():
            page.get_by_role("button", name="Tài khoản", exact=True).click()
            page.wait_for_timeout(250)
            page.keyboard.press("Escape")

        for dark in (False, True):
            if dark:
                toggle = page.get_by_role("button", name="Chế độ Tối (Giảm mỏi mắt)")
                if toggle.count():
                    toggle.click()
                    page.wait_for_timeout(700)
            for step_key, label in STEPS:
                nav = page.get_by_role("button", name=label)
                if nav.count():
                    nav.first.click()
                    page.wait_for_timeout(900)
                else:
                    page.evaluate(
                        """step => {
                            const buttons = [...document.querySelectorAll('button')];
                            const target = buttons.find(button => button.textContent.trim().includes(step.label));
                            if (target) target.click();
                        }""",
                        {"key": step_key, "label": label},
                    )
                    page.wait_for_timeout(900)
                rows = page.evaluate(COLLECT_TEXT)
                mode_name = "dark" if dark else "light"
                for row in rows:
                    row["mode"] = mode_name
                    row["step"] = step_key
                    row["ratio"] = round(_contrast(row["color"], row["background"]), 2)
                    row["threshold"] = _threshold(row)
                    if row["ratio"] < row["threshold"]:
                        results.append(row)
            if dark:
                toggle = page.get_by_role("button", name="Chế độ Sáng")
                if toggle.count():
                    toggle.click()
                    page.wait_for_timeout(500)
        browser.close()
    return results


def write_report(results, destination, baseline=False):
    counts = {
        (mode, step): sum(1 for item in results if item["mode"] == mode and item["step"] == step)
        for mode in ("light", "dark") for step, _ in STEPS
    }
    total_by_mode = {
        mode: sum(value for (row_mode, _), value in counts.items() if row_mode == mode)
        for mode in ("light", "dark")
    }
    lines = [
        "# Contrast audit report",
        "",
        f"- Measured: {datetime.datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- Source: {'baseline before CSS fixes' if baseline else 'current app'}",
        "- Criteria: WCAG contrast ratio 4.5:1 for normal text and 3:1 for large text (>=24px or >=19px bold).",
        "- Scope: visible text on all four steps in light and dark mode; Material icon glyphs excluded.",
        "",
        "## Summary",
        "",
        "| Mode | Step 1 | Step 2 | Step 3 | Step 4 | Total failures |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for mode in ("light", "dark"):
        values = [counts[(mode, key)] for key, _ in STEPS]
        lines.append(f"| {mode.title()} | " + " | ".join(map(str, values)) + f" | {total_by_mode[mode]} |")
    lines.extend(["", "## Elements below threshold", ""])
    if not results:
        lines.append("No measured text elements fell below their applicable threshold.")
    else:
        lines.extend([
            "| Mode | Step | Selector | Text | Foreground | Effective background | Ratio | Required |",
            "|---|---|---|---|---|---|---:|---:|",
        ])
        for item in results:
            text = item["text"].replace("|", "\\|").replace("\n", " ")
            selector = item["selector"].replace("|", "\\|")
            lines.append(
                f"| {item['mode']} | {item['step']} | `{selector}` | {text} | "
                f"{item['color']} | {item['background']} | {item['ratio']:.2f}:1 | "
                f"{item['threshold']:.1f}:1 |"
            )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Measured failures: light={total_by_mode['light']}, dark={total_by_mode['dark']}; report: {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=os.environ.get("STREAMLIT_URL", "http://127.0.0.1:8501"))
    parser.add_argument("--username", default="")
    parser.add_argument("--password", default="")
    parser.add_argument("--output", default=str(ROOT / "docs/contrast_report.md"))
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    if not _ensure_app(args.url):
        return 0

    username, database_path = "", ""
    try:
        username = args.username
        password = args.password
        if not username:
            password = secrets.token_urlsafe(24)
            username, database_path = _prepare_audit_user(password)
        failures = run_audit(args.url, username, password)
        write_report(failures, pathlib.Path(args.output), args.baseline)
    except (PlaywrightTimeoutError, OSError, RuntimeError) as error:
        print(f"Contrast audit could not complete: {error}")
        return 1
    finally:
        if username and database_path:
            _cleanup_audit_user(username, database_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
