"""Manually check configured Gemini and OpenAI credentials against real APIs."""
import logging
import os
import re
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

os.environ["LLM_AUTO_FALLBACK"] = "false"
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ai.llm_client import (  # noqa: E402
    GEMINI_MODEL,
    OPENAI_MODEL,
    ask_json,
    ask_llm,
)


def _configured_key(variable):
    value = os.getenv(variable, "").strip()
    return bool(value and value.lower() not in {"your_key_here", "api_key"})


def _measure(call):
    log_records = []

    class CaptureHandler(logging.Handler):
        def emit(self, record):
            log_records.append(record.getMessage())

    logger = logging.getLogger("llm_client")
    handler = CaptureHandler()
    previous_level = logger.level
    previous_propagate = logger.propagate
    logger.setLevel(logging.WARNING)
    logger.propagate = False
    logger.addHandler(handler)
    start = time.perf_counter()
    try:
        value = call()
    except Exception as error:
        log_records.append(type(error).__name__)
        value = None
    finally:
        elapsed = round((time.perf_counter() - start) * 1000)
        logger.removeHandler(handler)
        logger.setLevel(previous_level)
        logger.propagate = previous_propagate
    return value, elapsed, _short_cause(log_records)


def _short_cause(messages):
    text = " ".join(messages)
    match = re.search(r"\b(?:HTTP\s*)?(404|401|403|429|400)\b", text, re.IGNORECASE)
    if match:
        return {
            "404": "404: sai tên model",
            "401": "401: API key không hợp lệ",
            "403": "403: project bị hạn chế, cần xác minh hoặc billing",
            "429": "429: hết hạn mức hoặc credit",
            "400": "400: tham số bị từ chối",
        }[match.group(1)]
    if any("Không parse được JSON" in message for message in messages):
        return "JSON trả về sai định dạng"
    return "Lỗi nhà cung cấp (không rõ mã)" if messages else "—"


def _run_provider(provider):
    key_variable = "GEMINI_API_KEY" if provider == "gemini" else "OPENAI_API_KEY"
    model_variable = "GEMINI_MODEL" if provider == "gemini" else "OPENAI_MODEL"
    default_model = GEMINI_MODEL if provider == "gemini" else OPENAI_MODEL
    model = os.getenv(model_variable, "").strip() or default_model
    if not _configured_key(key_variable):
        return [provider, model, "bỏ qua", "bỏ qua", "bỏ qua", "—", "thiếu API key"]

    text, elapsed, text_cause = _measure(
        lambda: ask_llm("Trả lời đúng 1 từ: OK", provider=provider)
    )
    text_status = "OK" if isinstance(text, str) and text.strip().strip("`").upper() == "OK" else "lỗi"

    short_json, short_elapsed, json_cause = _measure(
        lambda: ask_json('Trả JSON {"ok": true}', provider=provider)
    )
    json_status = "OK" if isinstance(short_json, dict) and short_json.get("ok") is True else "lỗi"

    long_prompt = (
        'Trả về JSON hợp lệ đúng schema {"items":[{"id":1,"value":"x"}]}. '
        "Tạo đúng 40 mục, id lần lượt từ 1 đến 40, value là chuỗi ngắn."
    )
    long_json, long_elapsed, long_cause = _measure(
        lambda: ask_json(long_prompt, max_tokens=4000, provider=provider)
    )
    items = long_json.get("items") if isinstance(long_json, dict) else None
    long_status = "OK" if isinstance(items, list) and len(items) == 40 else "lỗi"
    return [
        provider,
        model,
        text_status,
        json_status,
        long_status,
        str(elapsed + short_elapsed + long_elapsed),
        next(
            (cause for status, cause in (
                (text_status, text_cause),
                (json_status, json_cause),
                (long_status, long_cause),
            ) if status == "lỗi" and cause != "—"),
            "—",
        )[:120],
    ]


def main():
    headers = [
        "provider", "model", "text", "JSON", "JSON dài", "thời gian (ms)", "nguyên nhân"
    ]
    rows = [_run_provider(provider) for provider in ("gemini", "openai")]
    widths = [
        max(len(headers[i]), *(len(str(row[i])) for row in rows))
        for i in range(len(headers))
    ]
    print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(str(value).ljust(widths[i]) for i, value in enumerate(row)))


if __name__ == "__main__":
    main()
