"""Compatibility adapter routing TV2 requests through the shared LLM client."""

from ai.llm_client import ask_json as _ask_json
from ai.llm_client import ask_llm as _ask_llm
from ai.llm_client import provider_for


def ask_llm(prompt, system=None, temperature=0.2, max_tokens=800, provider=None):
    if provider is None:
        provider = provider_for("ai2")
    return _ask_llm(
        prompt,
        system=system,
        temperature=temperature,
        max_tokens=max_tokens,
        provider=provider,
    )


def ask_json(prompt, system=None, temperature=0.2, max_tokens=1500, provider=None):
    if provider is None:
        provider = provider_for("ai2")
    return _ask_json(
        prompt,
        system=system,
        temperature=temperature,
        max_tokens=max_tokens,
        provider=provider,
    )
