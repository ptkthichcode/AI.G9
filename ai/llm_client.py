"""
llm_client.py - Lớp gọi LLM dùng chung cho cả nhóm (TV1, TV2 đều import từ đây).

Hai hàm công khai:
    ask_llm(prompt, system=None, temperature=0.2, max_tokens=800) -> str
    ask_json(prompt, system=None, temperature=0.2, max_tokens=1500) -> dict | list | None

Quy ước:
    ask_llm  -> retry lỗi tạm thời, rồi fallback provider nếu được bật; cuối cùng trả ""
    ask_json -> trả None nếu không nhận được JSON hợp lệ
Đổi provider bằng LLM_PROVIDER trong .env (gemini | openai | mock).
Tắt fallback bằng LLM_AUTO_FALLBACK=false.
"""
import json
import logging
import os
import re
import time
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
log = logging.getLogger("llm_client")

MAX_RETRIES = 2
RETRY_DELAY = 1.0


def _provider() -> str:
    return os.getenv("LLM_PROVIDER", "gemini").strip().lower()


def _fallback_enabled() -> bool:
    return os.getenv("LLM_AUTO_FALLBACK", "true").strip().lower() in {
        "true", "1", "yes", "on"
    }


def _provider_chain(primary: Optional[str] = None) -> list[str]:
    primary = (primary or _provider()).strip().lower()
    if primary not in _PROVIDERS:
        log.error("LLM_PROVIDER không hợp lệ: %s", primary)
        return []
    if primary == "mock" or not _fallback_enabled():
        return [primary]
    alternatives = ["openai", "gemini"]
    alternatives.remove(primary)
    return [primary, *alternatives, "mock"]


def _is_retryable(error: Exception) -> bool:
    status = getattr(error, "code", None)
    if status is None:
        status = getattr(error, "status_code", None)
    if status is not None:
        return status in (408, 429, 500, 502, 503, 504)

    return isinstance(error, (TimeoutError, ConnectionError)) or error.__class__.__name__ in {
        "APIConnectionError",
        "APITimeoutError",
        "ConnectError",
        "ConnectTimeout",
        "ReadTimeout",
        "WriteTimeout",
    }


# ---------------------------------------------------------------- providers
def _call_gemini(prompt: str, system: Optional[str], temperature: float, max_tokens: int) -> str:
    from google import genai
    from google.genai import types

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise RuntimeError("GEMINI_API_KEY chưa được cấu hình.")

    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    kwargs = {
        "system_instruction": system,
        "temperature": temperature,
        "max_output_tokens": max_tokens,
    }
    if model.startswith("gemini-2.5"):
        kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)
    config = types.GenerateContentConfig(**kwargs)

    try:
        resp = client.models.generate_content(model=model, contents=prompt, config=config)
    except Exception as error:
        status = getattr(error, "code", getattr(error, "status_code", None))
        if status != 400 or "thinking" not in str(error).lower():
            raise
        log.info("Model %s không hỗ trợ cấu hình thinking; gọi lại không có cấu hình này.", model)
        kwargs.pop("thinking_config", None)
        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**kwargs),
        )

    result = (resp.text or "").strip()
    if not result:
        raise RuntimeError("Gemini trả về nội dung rỗng.")
    return result


def _call_openai(prompt: str, system: Optional[str], temperature: float, max_tokens: int) -> str:
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise RuntimeError("OPENAI_API_KEY chưa được cấu hình.")

    client = OpenAI(api_key=api_key, timeout=30.0)
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    resp = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=messages, temperature=temperature, max_tokens=max_tokens,
    )
    result = (resp.choices[0].message.content or "").strip()
    if not result:
        raise RuntimeError("OpenAI trả về nội dung rỗng.")
    return result


def _call_mock(prompt: str, system: Optional[str], temperature: float, max_tokens: int) -> str:
    """Giả lập LLM: các test của module gọi sẽ monkeypatch hàm này (hoặc set MOCK_RESPONSE)."""
    return os.getenv("MOCK_RESPONSE", "").strip()


_PROVIDERS = {"gemini": _call_gemini, "openai": _call_openai, "mock": _call_mock}


# ---------------------------------------------------------------- public API
def ask_llm(
    prompt: str,
    system: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 800,
    provider: Optional[str] = None,
) -> str:
    """Gọi provider đã chọn, retry lỗi tạm thời rồi fallback nếu được bật."""
    providers = _provider_chain(provider)
    for provider in providers:
        fn = _PROVIDERS[provider]
        for attempt in range(MAX_RETRIES + 1):
            try:
                result = fn(prompt, system, temperature, max_tokens)
                if result:
                    return result
                log.warning("Provider %s trả về nội dung rỗng.", provider)
                break
            except Exception as error:
                retry = _is_retryable(error) and attempt < MAX_RETRIES
                log.warning(
                    "Provider %s thất bại%s: %s",
                    provider,
                    f" (lần {attempt + 1}/{MAX_RETRIES + 1})" if retry else "",
                    error,
                )
                if not retry:
                    break
                delay = RETRY_DELAY * (2 ** attempt)
                log.info("Thử lại provider %s sau %.1f giây.", provider, delay)
                time.sleep(delay)
        if provider != providers[-1]:
            log.info("Đang chuyển sang provider dự phòng.")
    return ""


def extract_json(text: str) -> Optional[Any]:
    """Bóc JSON từ câu trả lời LLM (có thể kèm ```json fence hoặc lời dẫn thừa)."""
    if not text:
        return None
    text = re.sub(r"```(?:json)?", "", text).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # thử cắt từ ký tự { hoặc [ đầu tiên tới ký tự đóng tương ứng cuối cùng
    for open_c, close_c in (("{", "}"), ("[", "]")):
        i, j = text.find(open_c), text.rfind(close_c)
        if i != -1 and j > i:
            try:
                return json.loads(text[i:j + 1])
            except json.JSONDecodeError:
                continue
    return None


def ask_json(
    prompt: str,
    system: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 1500,
    provider: Optional[str] = None,
) -> Optional[Any]:
    """Gọi LLM và parse JSON. Parse lỗi sẽ thử lại 1 lần với nhắc nhở; vẫn lỗi -> None."""
    sys_json = (system or "") + "\nChỉ trả về JSON hợp lệ, không giải thích, không markdown."
    for _ in range(2):
        data = extract_json(ask_llm(
            prompt,
            system=sys_json.strip(),
            temperature=temperature,
            max_tokens=max_tokens,
            provider=provider,
        ))
        if data is not None:
            return data
        prompt += "\n\n(Lưu ý: lần trước kết quả không phải JSON hợp lệ. Chỉ trả JSON.)"
    return None


def call_llm_json(
    prompt: str,
    system_prompt: Optional[str] = None,
    provider: Optional[str] = None,
) -> str:
    """Compatibility wrapper for callers expecting a JSON string."""
    result = ask_json(prompt, system=system_prompt, provider=provider)
    if result is None:
        raise RuntimeError("LLM không trả về JSON hợp lệ.")
    return json.dumps(result, ensure_ascii=False)