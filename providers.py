"""LLM provider abstraction.

Three providers are supported behind one interface. All of them return a validated
ResumeContent object:

- Anthropic  -> official `anthropic` SDK, using messages.parse() for guaranteed
               schema-valid structured output.
- Groq       -> OpenAI-compatible API (`openai` SDK + base_url), JSON mode.
- DeepSeek   -> OpenAI-compatible API (`openai` SDK + base_url), JSON mode.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass

from schema import ResumeContent


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    kind: str  # "anthropic" | "openai"
    api_key_env: str
    default_model: str
    base_url: str | None = None


PROVIDERS: dict[str, ProviderConfig] = {
    "Groq": ProviderConfig(
        name="Groq",
        kind="openai",
        api_key_env="GROQ_API_KEY",
        default_model="llama-3.3-70b-versatile",
        base_url="https://api.groq.com/openai/v1",
    ),
    "DeepSeek": ProviderConfig(
        name="DeepSeek",
        kind="openai",
        api_key_env="DEEPSEEK_API_KEY",
        default_model="deepseek-chat",
        base_url="https://api.deepseek.com",
    ),
    "Anthropic": ProviderConfig(
        name="Anthropic",
        kind="anthropic",
        api_key_env="ANTHROPIC_API_KEY",
        # The user can switch to a cheaper model (e.g. claude-haiku-4-5) in the UI.
        default_model="claude-opus-4-8",
    ),
}

# Provider order shown in the UI (Groq is the default first choice).
PROVIDER_ORDER = ["Groq", "DeepSeek", "Anthropic"]


def has_key(provider: str) -> bool:
    cfg = PROVIDERS[provider]
    return bool(os.environ.get(cfg.api_key_env, "").strip())


def _extract_json(text: str) -> dict:
    """Best-effort: parse JSON from a model response, tolerating code fences."""
    text = text.strip()
    if text.startswith("```"):
        # Strip a leading ```json / ``` fence and the closing fence.
        text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
        text = re.sub(r"\n?```$", "", text.strip())
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Fall back to the outermost {...} block.
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _generate_anthropic(cfg: ProviderConfig, model: str, system: str, user: str) -> ResumeContent:
    import anthropic

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env
    resp = client.messages.parse(
        model=model,
        max_tokens=8000,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=ResumeContent,
    )
    if resp.parsed_output is None:
        raise RuntimeError(
            f"Anthropic returned no parsable output (stop_reason={resp.stop_reason})."
        )
    return resp.parsed_output


def _generate_openai_compatible(
    cfg: ProviderConfig, model: str, system: str, user: str
) -> ResumeContent:
    from openai import OpenAI

    client = OpenAI(
        base_url=cfg.base_url,
        api_key=os.environ[cfg.api_key_env],
    )
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    content = resp.choices[0].message.content or ""
    data = _extract_json(content)
    return ResumeContent.model_validate(data)


def generate(provider: str, model: str, system: str, user: str) -> ResumeContent:
    cfg = PROVIDERS[provider]
    if not has_key(provider):
        raise RuntimeError(
            f"Missing API key for {provider}. Set {cfg.api_key_env} in your .env file."
        )
    if cfg.kind == "anthropic":
        return _generate_anthropic(cfg, model, system, user)
    return _generate_openai_compatible(cfg, model, system, user)
