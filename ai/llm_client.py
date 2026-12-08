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
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=PROJECT_ROOT / ".env")
log = logging.getLogger("llm_client")

MAX_RETRIES = 1
RETRY_DELAY = 1.0
GEMINI_TIMEOUT_SECONDS = 60_000  # milliseconds for google.genai.types.HttpOptions
GEMINI_MODEL = "gemini-3.8-flash"
GEMINI_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
)
OPENAI_MODEL = "gpt-6-luna"
_RUNTIME_PROVIDER = ContextVar("llm_runtime_provider", default=None)
_RUNTIME_GEMINI_MODEL = ContextVar("llm_runtime_gemini_model", default=None)


def set_runtime_provider(provider: Optional[str]) -> None:
    """Choose a provider for the current request/thread without mutating process env."""
    normalized = (provider or "").strip().lower() or None
    if normalized not in {None, "gemini", "openai", "mock"}:
        raise ValueError("Provider phải là gemini, openai hoặc mock.")
    _RUNTIME_PROVIDER.set(normalized)


def set_runtime_gemini_model(model: Optional[str]) -> None:
    """Choose a preferred Gemini model for the current request/thread."""
    normalized = (model or "").strip()
    if not normalized or normalized.lower() == "auto":
        _RUNTIME_GEMINI_MODEL.set(None)
        return
    _RUNTIME_GEMINI_MODEL.set(normalized)


def _configured_gemini_models() -> list[str]:
    """Return configured Gemini models in priority order, deduplicated."""
    raw_list = os.getenv("GEMINI_MODELS", "").strip()
    configured = [item.strip() for item in raw_list.split(",") if item.strip()] if raw_list else list(GEMINI_MODELS)
    preferred = _RUNTIME_GEMINI_MODEL.get() or os.getenv("GEMINI_MODEL", "").strip() or GEMINI_MODEL
    ordered = []
    for candidate in (preferred, *configured):
        if candidate and candidate not in ordered:
            ordered.append(candidate)
    return ordered


def _gemini_model_chain() -> list[str]:
    """Return Gemini models to try for the current call."""
    models = _configured_gemini_models()
    if not _fallback_enabled():
        return models[:1]
    return models


def _provider() -> str:
    return _RUNTIME_PROVIDER.get() or os.getenv("LLM_PROVIDER", "gemini").strip().lower()


def provider_for(module: str) -> Optional[str]:
    """Return a module-specific provider override, if configured."""
    if module not in {"ai1", "ai2"}:
        raise ValueError("module phải là 'ai1' hoặc 'ai2'.")
    runtime_provider = _RUNTIME_PROVIDER.get()
    if runtime_provider:
        return runtime_provider
    value = os.getenv(f"LLM_PROVIDER_{module.upper()}", "").strip().lower()
    return value or None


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


def _status_code(error: Exception) -> Optional[int]:
    for attribute in ("status_code", "code"):
        status = getattr(error, attribute, None)
        if status is None:
            continue
        try:
            return int(status)
        except (TypeError, ValueError):
            continue
    return None


def _is_gemini_invalid_argument(error: Exception) -> bool:
    if _status_code(error) == 400:
        return True
    message = str(error).upper()
    return "400" in message and "INVALID_ARGUMENT" in message


def _unsupported_parameter(error: Exception) -> Optional[str]:
    """Extract a rejected API parameter without relying on model identifiers."""
    param = getattr(error, "param", None)
    if isinstance(param, str):
        return param.lower()
    message = str(error).lower()
    match = re.search(
        r"(?:unexpected keyword argument|unknown field)\s*['\"`]([a-z_]+)",
        message,
    )
    if match:
        return match.group(1)
    match = re.search(r"(?:parameter|param)\s*:?\s*['\"`]([a-z_]+)", message)
    if match:
        return match.group(1)
    match = re.search(
        r"(?:unsupported|not supported|does not support)\s+(?:parameter\s*:?\s*)?['\"`]?([a-z_]+)",
        message,
    )
    return match.group(1) if match else None


def _gemini_response_truncated(response: Any) -> bool:
    candidates = getattr(response, "candidates", None) or []
    return any(
        "MAX_TOKENS" in str(getattr(candidate, "finish_reason", "")).upper()
        for candidate in candidates
    )


# ---------------------------------------------------------------- providers
def _call_gemini(
    prompt: str,
    system: Optional[str],
    temperature: float,
    max_tokens: int,
    model: Optional[str] = None,
) -> str:
    from google import genai
    from google.genai import types

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise RuntimeError("GEMINI_API_KEY chưa được cấu hình.")

    client_kwargs = {"api_key": api_key}
    http_options = getattr(types, "HttpOptions", None)
    if http_options is not None:
        client_kwargs["http_options"] = http_options(timeout=GEMINI_TIMEOUT_SECONDS)
    client = genai.Client(**client_kwargs)
    model = (
        model
        or _RUNTIME_GEMINI_MODEL.get()
        or os.getenv("GEMINI_MODEL", "").strip()
        or GEMINI_MODEL
    )

    kwargs = {
        "system_instruction": system,
        "max_output_tokens": max_tokens,
    }
    thinking_config = getattr(types, "ThinkingConfig", None)
    if model == "gemini-4-hydrogen" and thinking_config is not None:
        thinking_level = os.getenv("GEMINI_THINKING_LEVEL", "MEDIUM").strip().upper()
        if thinking_level not in {"LOW", "MEDIUM", "HIGH", "XHIGH"}:
            log.warning("GEMINI_THINKING_LEVEL không hợp lệ; dùng MEDIUM.")
            thinking_level = "MEDIUM"
        kwargs["thinking_config"] = thinking_config(thinking_level=thinking_level)
    elif model.startswith("gemini-2.5") and thinking_config is not None:
        kwargs["thinking_config"] = thinking_config(thinking_budget=0)
        kwargs["temperature"] = temperature
    elif not (
        model.startswith("gemini-3.6")
        or model.startswith("gemini-3.8")
        or model.startswith("gemini-4")
    ):
        kwargs["temperature"] = temperature
    try:
        config = types.GenerateContentConfig(**kwargs)
        resp = client.models.generate_content(model=model, contents=prompt, config=config)
    except Exception as error:
        if _is_gemini_invalid_argument(error):
            removed = [
                name for name in kwargs
                if name not in {"system_instruction", "max_output_tokens"}
            ]
            minimal_kwargs = {
                name: kwargs[name]
                for name in ("system_instruction", "max_output_tokens")
            }
            log.info(
                "Gemini trả INVALID_ARGUMENT; thử cấu hình tối giản, bỏ tham số: %s.",
                ", ".join(removed) or "không có",
            )
            kwargs = minimal_kwargs
            resp = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(**kwargs),
            )
        else:
            rejected = _unsupported_parameter(error)
            if rejected in {"thinking_config", "thinking_budget", "temperature"}:
                kwargs.pop("thinking_config", None)
                kwargs.pop(rejected, None)
            else:
                raise
            log.info(
                "Gemini không hỗ trợ tham số %s; thử lại không có tham số đó.",
                rejected,
            )
            resp = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(**kwargs),
            )

    result = (getattr(resp, "text", None) or "").strip()
    if not result or _gemini_response_truncated(resp):
        retry_kwargs = dict(kwargs)
        retry_kwargs["max_output_tokens"] = max(max_tokens + 1024, max_tokens * 2)
        log.info("Gemini chạm giới hạn đầu ra; thử lại với giới hạn token lớn hơn.")
        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**retry_kwargs),
        )
        result = (getattr(resp, "text", None) or "").strip()
    if not result:
        raise RuntimeError("Gemini trả về nội dung rỗng.")
    return result


def _call_openai(prompt: str, system: Optional[str], temperature: float, max_tokens: int) -> str:
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_key_here":
        raise RuntimeError("OPENAI_API_KEY chưa được cấu hình.")

    client = OpenAI(api_key=api_key, timeout=60.0)
    model = os.getenv("OPENAI_MODEL", "").strip() or OPENAI_MODEL
    input_items = []
    if system:
        input_items.append({"role": "developer", "content": system})
    input_items.append({"role": "user", "content": prompt})
    kwargs = {
        "model": model,
        "input": input_items,
        "max_output_tokens": max_tokens,
        "store": False,
    }
    if model.startswith("gpt-6"):
        kwargs["reasoning"] = {
            "effort": os.getenv("OPENAI_REASONING_EFFORT", "medium").strip() or "medium"
        }
    else:
        kwargs["temperature"] = temperature
    try:
        resp = client.responses.create(**kwargs)
    except Exception as error:
        rejected = _unsupported_parameter(error)
        if rejected == "reasoning":
            kwargs.pop("reasoning", None)
        elif rejected == "temperature":
            kwargs.pop("temperature", None)
        else:
            raise
        log.info("OpenAI không hỗ trợ một tham số cấu hình; thử lại không có tham số đó.")
        resp = client.responses.create(**kwargs)
    result = (getattr(resp, "output_text", None) or "").strip()
    if not result:
        raise RuntimeError("OpenAI trả về nội dung rỗng.")
    return result


def _call_mock(prompt: str, system: Optional[str], temperature: float, max_tokens: int) -> str:
    """Giả lập LLM: các test của module gọi sẽ monkeypatch hàm này (hoặc set MOCK_RESPONSE)."""
    return os.getenv("MOCK_RESPONSE", "").strip()


_PROVIDERS = {"gemini": _call_gemini, "openai": _call_openai, "mock": _call_mock}


def _invoke_provider(
    provider: str,
    fn: Any,
    prompt: str,
    system: Optional[str],
    temperature: float,
    max_tokens: int,
    model: Optional[str] = None,
) -> str:
    if provider == "gemini" and fn is _call_gemini and model is not None:
        return fn(prompt, system, temperature, max_tokens, model=model)
    return fn(prompt, system, temperature, max_tokens)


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
        models = (
            _gemini_model_chain()
            if provider == "gemini" and fn is _call_gemini
            else [None]
        )
        max_attempts = (MAX_RETRIES + 1) if len(models) == 1 else 1
        for model_name in models:
            for attempt in range(max_attempts):
                try:
                    result = _invoke_provider(
                        provider,
                        fn,
                        prompt,
                        system,
                        temperature,
                        max_tokens,
                        model=model_name,
                    )
                    if result:
                        return result
                    log.warning("Provider %s trả về nội dung rỗng.", provider)
                    break
                except Exception as error:
                    retry = _is_retryable(error) and attempt + 1 < max_attempts
                    model_label = f" ({model_name})" if model_name else ""
                    log.warning(
                        "Provider %s%s thất bại%s: %s%s",
                        provider,
                        model_label,
                        f" (lần {attempt + 1}/{max_attempts})" if retry else "",
                        type(error).__name__,
                        f" [HTTP {status}]" if (status := _status_code(error)) is not None else "",
                    )
                    if not retry:
                        break
                    delay = RETRY_DELAY * (2 ** attempt)
                    log.info("Thử lại provider %s sau %.1f giây.", provider, delay)
                    time.sleep(delay)
            if model_name is not None and model_name != models[-1]:
                log.info("Đang chuyển sang model Gemini dự phòng.")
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
        response = ask_llm(
            prompt,
            system=sys_json.strip(),
            temperature=temperature,
            max_tokens=max_tokens,
            provider=provider,
        )
        if not response:
            log.warning("Không parse được JSON từ LLM (độ dài nội dung: 0 ký tự).")
            return None
        data = extract_json(response)
        if data is not None:
            return data
        log.warning("Không parse được JSON từ LLM (độ dài nội dung: %d ký tự).", len(response))
        prompt += "\n\n(Lưu ý: lần trước kết quả không phải JSON hợp lệ. Chỉ trả JSON.)"
    return None


def call_llm_json(
    prompt: str,
    system_prompt: Optional[str] = None,
    provider: Optional[str] = None,
    max_tokens: Optional[int] = None,
    temperature: Optional[float] = None,
) -> str:
    """Compatibility wrapper for callers expecting a JSON string."""
    options = {}
    if max_tokens is not None:
        options["max_tokens"] = max_tokens
    if temperature is not None:
        options["temperature"] = temperature
    result = ask_json(prompt, system=system_prompt, provider=provider, **options)
    if result is None:
        raise RuntimeError("LLM không trả về JSON hợp lệ.")
    return json.dumps(result, ensure_ascii=False)
