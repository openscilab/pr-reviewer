# -*- coding: utf-8 -*-
"""AI provider integration for generating pull request reviews."""

from __future__ import annotations
import json
import os
import urllib.parse
from reviewer.config import AIConfig
from reviewer.utils import ReviewerError, http_request


def call_gemini(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using Gemini.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    base = ai.base_url or "https://generativelanguage.googleapis.com/v1beta"
    model_path = ai.model if ai.model.startswith("models/") else f"models/{ai.model}"
    url = f"{base}/{model_path}:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": ai.temperature,
            "maxOutputTokens": ai.max_tokens,
        },
    }
    _, raw = http_request(
        url,
        method="POST",
        headers={"Content-Type": "application/json"},
        body=json.dumps(payload),
        timeout=ai.timeout,
    )
    data = json.loads(raw)
    candidates = data.get("candidates") or []
    if not candidates:
        raise ReviewerError("Gemini returned no candidates.")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    if not text:
        raise ReviewerError("Gemini returned empty text.")
    return text


def call_anthropic(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using Anthropic.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    url = f"{ai.base_url or 'https://api.anthropic.com'}/v1/messages"
    payload = {
        "model": ai.model,
        "max_tokens": ai.max_tokens,
        "temperature": ai.temperature,
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    headers = {
        "Content-Type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
    }
    _, raw = http_request(
        url,
        method="POST",
        headers=headers,
        body=json.dumps(payload),
        timeout=ai.timeout,
    )
    data = json.loads(raw)
    blocks = data.get("content") or []
    text = "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
    if not text:
        raise ReviewerError("Anthropic returned empty text.")
    return text


def call_openai(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using OpenAI.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    return _call_openai_compatible(
        ai,
        system_prompt,
        user_prompt,
        api_key,
        "https://api.openai.com/v1",
    )


def call_openrouter(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using OpenRouter.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    headers = {
        "HTTP-Referer": os.environ.get(
            "GITHUB_SERVER_URL",
            "https://github.com",
        ),
        "X-Title": os.environ.get("GITHUB_REPOSITORY", "pr-reviewer"),
    }
    return _call_openai_compatible(
        ai,
        system_prompt,
        user_prompt,
        api_key,
        "https://openrouter.ai/api/v1",
        headers,
    )


def call_cerebras(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using Cerebras.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    return _call_openai_compatible(
        ai,
        system_prompt,
        user_prompt,
        api_key,
        "https://api.cerebras.ai/v1",
    )


def call_nvidia(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
) -> str:
    """
    Generate a review using NVIDIA.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    """
    return _call_openai_compatible(
        ai,
        system_prompt,
        user_prompt,
        api_key,
        "https://integrate.api.nvidia.com/v1",
    )


def _call_openai_compatible(
    ai: AIConfig,
    system_prompt: str,
    user_prompt: str,
    api_key: str,
    default_base: str,
    extra_headers: dict[str, str] | None = None,
) -> str:
    """
    Generate a review using an OpenAI-compatible API.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    :param api_key: AI provider API key.
    :param default_base: Default API base URL.
    :param extra_headers: Additional request headers.
    """
    url = f"{ai.base_url or default_base}/chat/completions"
    payload = {
        "model": ai.model,
        "temperature": ai.temperature,
        "max_tokens": ai.max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }
    if extra_headers:
        headers.update(extra_headers)

    _, raw = http_request(
        url,
        method="POST",
        headers=headers,
        body=json.dumps(payload),
        timeout=ai.timeout,
    )
    data = json.loads(raw)
    choices = data.get("choices") or []
    if not choices:
        raise ReviewerError(f"{ai.provider} returned no choices.")
    text = (choices[0].get("message", {}).get("content") or "").strip()
    if not text:
        raise ReviewerError(f"{ai.provider} returned empty text.")
    return text


def call_llm(ai: AIConfig, system_prompt: str, user_prompt: str) -> str:
    """
    Generate a review using the configured AI provider.

    :param ai: AI provider configuration.
    :param system_prompt: System instructions for the AI provider.
    :param user_prompt: User prompt containing pull request information.
    """
    api_key = os.environ.get(ai.api_key_env, "").strip()
    if not api_key:
        raise ReviewerError(f"Environment variable '{ai.api_key_env}' is not set.")

    if ai.provider == "gemini":
        return call_gemini(ai, system_prompt, user_prompt, api_key)

    if ai.provider == "anthropic":
        return call_anthropic(ai, system_prompt, user_prompt, api_key)

    if ai.provider == "openrouter":
        return call_openrouter(ai, system_prompt, user_prompt, api_key)

    if ai.provider == "cerebras":
        return call_cerebras(ai, system_prompt, user_prompt, api_key)

    if ai.provider == "nvidia":
        return call_nvidia(ai, system_prompt, user_prompt, api_key)

    return call_openai(ai, system_prompt, user_prompt, api_key)
