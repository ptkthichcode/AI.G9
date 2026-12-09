import json
import logging
import sys
import types

import pytest

from ai import llm_client


def test_model_defaults():
    assert llm_client.GEMINI_MODEL == "gemini-3.8-flash"
    assert llm_client.GEMINI_MODELS == (
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
    )
    assert llm_client.OPENAI_MODEL == "gpt-6-luna"


def test_default_provider_is_gemini(monkeypatch):
    llm_client.set_runtime_provider(None)
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert llm_client._provider() == "gemini"


def test_runtime_provider_overrides_global_and_module_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_PROVIDER_AI1", "gemini")
    llm_client.set_runtime_provider("openai")
    try:
        assert llm_client._provider() == "openai"
        assert llm_client.provider_for("ai1") == "openai"
    finally:
        llm_client.set_runtime_provider(None)


def test_status_code_uses_http_status_when_provider_code_is_text():
    error = RuntimeError("request failed")
    error.code = "invalid_api_key"
    error.status_code = 401
    assert llm_client._status_code(error) == 401


def _openai_response(text="ok"):
    return types.SimpleNamespace(output_text=text)


def test_provider_for_returns_only_configured_module_overrides(monkeypatch):
    llm_client.set_runtime_provider(None)
    monkeypatch.delenv("LLM_PROVIDER_AI1", raising=False)
    monkeypatch.setenv("LLM_PROVIDER_AI2", " OPENAI ")

    assert llm_client.provider_for("ai1") is None
    assert llm_client.provider_for("ai2") == "openai"
    with pytest.raises(ValueError):
        llm_client.provider_for("other")


def test_call_llm_json_preserves_defaults_and_passes_optional_parameters(monkeypatch):
    calls = []

    def fake_ask_json(prompt, **kwargs):
        calls.append((prompt, kwargs))
        return {"ok": True}

    monkeypatch.setattr(llm_client, "ask_json", fake_ask_json)
    assert json.loads(llm_client.call_llm_json("prompt")) == {"ok": True}
    assert calls[-1][1] == {"system": None, "provider": None}

    llm_client.call_llm_json("prompt", max_tokens=4000, temperature=0.1)
    assert calls[-1][1] == {
        "system": None,
        "provider": None,
        "max_tokens": 4000,
        "temperature": 0.1,
    }


def test_ask_json_logs_only_response_length_on_parse_failures(monkeypatch, caplog):
    monkeypatch.setattr(llm_client, "ask_llm", lambda *args, **kwargs: "not json")
    with caplog.at_level(logging.WARNING, logger="llm_client"):
        assert llm_client.ask_json("prompt") is None
    assert "độ dài nội dung: 8 ký tự" in caplog.text
    assert "not json" not in caplog.text


def test_provider_errors_do_not_log_error_contents(monkeypatch, caplog):
    secret = "sensitive-sentinel"
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "false")
    monkeypatch.setitem(
        llm_client._PROVIDERS,
        "gemini",
        lambda *args: (_ for _ in ()).throw(RuntimeError(secret)),
    )
    with caplog.at_level(logging.WARNING, logger="llm_client"):
        assert llm_client.ask_llm("prompt", provider="gemini") == ""
    assert secret not in caplog.text


def test_openai_uses_responses_api_for_gpt_6(monkeypatch):
    calls = []

    class OpenAI:
        def __init__(self, **kwargs):
            self.responses = types.SimpleNamespace(create=self.create)

        def create(self, **kwargs):
            calls.append(kwargs)
            return _openai_response()

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("OPENAI_API_KEY", "configured")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6.2-sol")

    assert llm_client._call_openai("prompt", "system", 0.2, 4000) == "ok"
    assert calls[0]["model"] == "gpt-6.2-sol"
    assert calls[0]["max_output_tokens"] == 4000
    assert calls[0]["reasoning"] == {"effort": "medium"}
    assert calls[0]["input"][0] == {"role": "developer", "content": "system"}
    assert calls[0]["store"] is False
    assert "temperature" not in calls[0]


def test_openai_retries_without_unsupported_temperature(monkeypatch):
    calls = []

    class OpenAI:
        def __init__(self, **kwargs):
            self.responses = types.SimpleNamespace(create=self.create)

        def create(self, **kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                raise RuntimeError("Unsupported parameter: 'temperature'.")
            return _openai_response()

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=OpenAI))
    monkeypatch.setenv("OPENAI_API_KEY", "configured")
    monkeypatch.setenv("OPENAI_MODEL", "configured-model-id")

    assert llm_client._call_openai("prompt", None, 0.2, 800) == "ok"
    assert calls[0]["model"] == "configured-model-id"
    assert "temperature" in calls[0]
    assert "temperature" not in calls[1]


def test_gemini_retries_without_unsupported_thinking_config(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                raise RuntimeError("Unsupported parameter: 'thinking_config'.")
            return types.SimpleNamespace(text="ok")

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-2.5-flash")

    assert llm_client._call_gemini("prompt", None, 0.2, 4000) == "ok"
    assert calls[0]["model"] == "gemini-2.5-flash"
    assert "thinking_config" in calls[0]["config"]
    assert "thinking_config" not in calls[1]["config"]


def test_gemini_retries_with_a_larger_output_limit_when_empty(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            text = "" if len(calls) == 1 else "ok"
            return types.SimpleNamespace(text=text, candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "configured-model-id")

    assert llm_client._call_gemini("prompt", None, 0.2, 4000) == "ok"
    assert calls[0]["model"] == "configured-model-id"
    assert calls[0]["config"]["max_output_tokens"] == 4000
    assert calls[1]["config"]["max_output_tokens"] == 8000


def test_gemini_non_25_model_omits_thinking_config(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            return types.SimpleNamespace(text="ok", candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    assert llm_client._call_gemini("prompt", None, 0.2, 4000) == "ok"
    assert calls[0]["model"] == "gemini-3.1-flash-lite"
    assert "thinking_config" not in calls[0]["config"]


def test_gemini_38_flash_omits_sampling_parameters(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            return types.SimpleNamespace(text="ok", candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.8-flash")

    assert llm_client._call_gemini("prompt", None, 0.2, 4000) == "ok"
    assert "thinking_config" not in calls[0]["config"]
    assert "temperature" not in calls[0]["config"]


def test_gemini_hydrogen_uses_medium_thinking_and_omits_temperature(monkeypatch):
    calls = []

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            return types.SimpleNamespace(text="ok", candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-4-hydrogen")
    monkeypatch.delenv("GEMINI_THINKING_LEVEL", raising=False)

    assert llm_client._call_gemini("prompt", None, 0.2, 4000) == "ok"
    assert calls[0]["config"]["thinking_config"] == {"thinking_level": "MEDIUM"}
    assert "temperature" not in calls[0]["config"]


def test_gemini_retries_invalid_argument_with_minimal_config(monkeypatch, caplog):
    calls = []
    secret = "key-secret-sentinel"

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            calls.append(kwargs)
            if len(calls) == 1:
                raise RuntimeError(f"400 INVALID_ARGUMENT {secret}")
            return types.SimpleNamespace(text="ok", candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    with caplog.at_level(logging.INFO, logger="llm_client"):
        assert llm_client._call_gemini("prompt", "system", 0.2, 4000) == "ok"
    assert set(calls[1]["config"]) == {"system_instruction", "max_output_tokens"}
    assert "temperature" in caplog.text
    assert secret not in caplog.text


@pytest.mark.parametrize(
    ("module_name", "call", "expected"),
    [
        (
            "ai.tv1_parsing_quiz.knowledge_map",
            lambda module: module.generate_knowledge_map("text", 1),
            {"document_title": "test", "sections": []},
        ),
        (
            "ai.tv1_parsing_quiz.quiz_generator",
            lambda module: module.generate_diagnostic_quiz("text", {"sections": []}),
            {"quiz": []},
        ),
        (
            "ai.tv1_parsing_quiz.draft_scanner",
            lambda module: module.scan_draft_progress("assignment", "draft"),
            {"draft_analysis": []},
        ),
    ],
)
def test_tv1_json_calls_request_4000_tokens(monkeypatch, module_name, call, expected):
    module = __import__(module_name, fromlist=[""])
    captured = {}

    def fake_call_llm_json(**kwargs):
        captured.update(kwargs)
        return json.dumps(expected)

    monkeypatch.setattr(module, "call_llm_json", fake_call_llm_json)
    assert call(module) == expected
    assert captured["max_tokens"] == 4000


def test_ask_llm_falls_back_across_gemini_models_on_503(monkeypatch):
    tried_models = []

    class FakeServerError(RuntimeError):
        def __init__(self):
            super().__init__("Service Unavailable")
            self.code = 503

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=self.generate_content)

        def generate_content(self, **kwargs):
            tried_models.append(kwargs["model"])
            if kwargs["model"] == "gemini-3.8-flash":
                raise FakeServerError()
            return types.SimpleNamespace(text="ok-from-3.5", candidates=[])

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "true")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    monkeypatch.setitem(llm_client._PROVIDERS, "openai", lambda *args: "openai-should-not-run")
    llm_client.set_runtime_provider(None)
    llm_client.set_runtime_gemini_model(None)

    assert llm_client.ask_llm("prompt", provider="gemini") == "ok-from-3.5"
    assert tried_models == [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
    ]


def test_runtime_gemini_model_prioritizes_selected_model_and_auto_resets(monkeypatch):
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "true")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    llm_client.set_runtime_gemini_model("gemini-3.1-flash-lite")
    try:
        assert llm_client._gemini_model_chain() == [
            "gemini-3.1-flash-lite",
            "gemini-3.8-flash",
            "gemini-3.5-flash",
        ]
        llm_client.set_runtime_gemini_model("auto")
        assert llm_client._gemini_model_chain() == [
            "gemini-3.8-flash",
            "gemini-3.5-flash",
            "gemini-3.1-flash-lite",
        ]
        monkeypatch.setenv("LLM_AUTO_FALLBACK", "false")
        assert llm_client._gemini_model_chain() == ["gemini-3.8-flash"]
    finally:
        llm_client.set_runtime_gemini_model(None)


def test_ask_json_does_not_repeat_when_ask_llm_returns_empty(monkeypatch, caplog):
    calls = []

    def fake_ask_llm(*args, **kwargs):
        calls.append(args)
        return ""

    monkeypatch.setattr(llm_client, "ask_llm", fake_ask_llm)
    with caplog.at_level(logging.WARNING, logger="llm_client"):
        assert llm_client.ask_json("prompt") is None
    assert len(calls) == 1
    assert "độ dài nội dung: 0 ký tự" in caplog.text


def _install_fake_genai(monkeypatch, handler):
    class FakeClient:
        def __init__(self, **kwargs):
            self.models = types.SimpleNamespace(generate_content=handler)

    genai = types.SimpleNamespace(Client=FakeClient)
    fake_types = types.SimpleNamespace(
        ThinkingConfig=lambda **kwargs: kwargs,
        GenerateContentConfig=lambda **kwargs: kwargs,
        HttpOptions=lambda **kwargs: kwargs,
    )
    genai.types = fake_types
    google = types.ModuleType("google")
    google.genai = genai
    monkeypatch.setitem(sys.modules, "google", google)
    monkeypatch.setitem(sys.modules, "google.genai", genai)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)


def test_fail_fast_timeouts():
    assert llm_client.GEMINI_TIMEOUT_SECONDS == 20_000
    assert llm_client.OPENAI_TIMEOUT_SECONDS == 20.0


def test_ask_llm_rotates_two_rounds_across_gemini_and_openai_then_returns_empty(monkeypatch):
    attempts = []

    class FakeServerError(RuntimeError):
        def __init__(self, code=503):
            super().__init__("Service Unavailable")
            self.code = code

    def fake_generate_content(**kwargs):
        attempts.append(kwargs["model"])
        raise FakeServerError(503)

    def fake_openai(*args):
        attempts.append("openai")
        raise FakeServerError(504)

    _install_fake_genai(monkeypatch, fake_generate_content)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "true")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    monkeypatch.delenv("MOCK_RESPONSE", raising=False)
    monkeypatch.setitem(llm_client._PROVIDERS, "openai", fake_openai)
    llm_client.set_runtime_provider(None)
    llm_client.set_runtime_gemini_model(None)

    assert llm_client.ask_llm("prompt", provider="gemini") == ""
    assert attempts == [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
        "openai",
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
        "openai",
    ]


def test_ask_llm_skips_non_retryable_target_on_second_round(monkeypatch):
    attempts = []

    class FakeServerError(RuntimeError):
        def __init__(self):
            super().__init__("Service Unavailable")
            self.code = 503

    def fake_generate_content(**kwargs):
        attempts.append(kwargs["model"])
        if len(attempts) >= 5 and kwargs["model"] == "gemini-3.5-flash":
            return types.SimpleNamespace(text="recovered-round-2", candidates=[])
        raise FakeServerError()

    def fake_openai(*args):
        attempts.append("openai")
        raise RuntimeError("OPENAI_API_KEY chưa được cấu hình.")

    _install_fake_genai(monkeypatch, fake_generate_content)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "true")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    monkeypatch.setitem(llm_client._PROVIDERS, "openai", fake_openai)
    llm_client.set_runtime_provider(None)
    llm_client.set_runtime_gemini_model(None)

    assert llm_client.ask_llm("prompt", provider="gemini") == "recovered-round-2"
    assert attempts == [
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-3.1-flash-lite",
        "openai",
        "gemini-3.8-flash",
        "gemini-3.5-flash",
    ]


def test_ask_llm_round_robins_starting_gemini_model_across_requests(monkeypatch):
    first_models = []

    def fake_generate_content(**kwargs):
        first_models.append(kwargs["model"])
        return types.SimpleNamespace(text=f"ok:{kwargs['model']}", candidates=[])

    _install_fake_genai(monkeypatch, fake_generate_content)
    monkeypatch.setenv("GEMINI_API_KEY", "configured")
    monkeypatch.setenv("LLM_AUTO_FALLBACK", "true")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("GEMINI_MODELS", raising=False)
    llm_client.set_runtime_provider(None)
    llm_client.set_runtime_gemini_model(None)

    try:
        assert llm_client.ask_llm("p1", provider="gemini") == "ok:gemini-3.8-flash"
        # Simulating Streamlit rerun calling set_runtime_gemini_model("auto") must keep rotation.
        llm_client.set_runtime_gemini_model("auto")
        assert llm_client.ask_llm("p2", provider="gemini") == "ok:gemini-3.5-flash"
        assert llm_client.ask_llm("p3", provider="gemini") == "ok:gemini-3.1-flash-lite"
        assert llm_client.ask_llm("p4", provider="gemini") == "ok:gemini-3.8-flash"
        assert first_models == [
            "gemini-3.8-flash",
            "gemini-3.5-flash",
            "gemini-3.1-flash-lite",
            "gemini-3.8-flash",
        ]
    finally:
        llm_client.set_runtime_gemini_model(None)
