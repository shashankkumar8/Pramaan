from __future__ import annotations

import json
import re
from typing import Any, Optional

from config import Settings, resolve_active_provider


def _extract_json_block(text: str) -> Optional[dict[str, Any]]:
    text = text.strip()
    # Strip markdown code fences if present
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            parsed = json.loads(text[start : end + 1])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            return None
    return None


async def call_llm_json(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    use_reasoning_model: bool = False,
    temperature: float = 0.2,
) -> tuple[Optional[dict[str, Any]], int, str]:
    """
    Calls the configured LLM provider (Gemini, Groq, or OpenAI) and returns:
    (parsed_json_or_none, tokens_used, model_used).
    Never raises on API errors so live demos degrade gracefully to the local engine.
    """
    provider, fast_model, reasoning_model = resolve_active_provider(settings)
    model_name = reasoning_model if use_reasoning_model else fast_model

    if provider == "deterministic-local":
        return None, 0, model_name

    try:
        if provider == "gemini":
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=settings.gemini_api_key)
            resp = await client.aio.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=temperature,
                    response_mime_type="application/json",
                ),
            )
            raw_text = resp.text or ""
            usage = getattr(resp, "usage_metadata", None)
            tokens = int(getattr(usage, "total_token_count", 0) or 0)
            if tokens == 0:
                tokens = max(200, (len(system_prompt) + len(user_prompt) + len(raw_text)) // 4)
            return _extract_json_block(raw_text), tokens, model_name

        if provider in ("groq", "openai"):
            from openai import AsyncOpenAI

            if provider == "groq":
                client = AsyncOpenAI(
                    api_key=settings.groq_api_key,
                    base_url="https://api.groq.com/openai/v1",
                )
            else:
                kwargs: dict[str, Any] = {"api_key": settings.openai_api_key}
                if settings.openai_base_url:
                    kwargs["base_url"] = settings.openai_base_url
                client = AsyncOpenAI(**kwargs)

            resp = await client.chat.completions.create(
                model=model_name,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            raw_text = resp.choices[0].message.content or ""
            tokens = int(getattr(resp.usage, "total_tokens", 0) or 0)
            if tokens == 0:
                tokens = max(200, (len(system_prompt) + len(user_prompt) + len(raw_text)) // 4)
            return _extract_json_block(raw_text), tokens, model_name

    except Exception:
        return None, 0, f"{model_name} (fallback)"

    return None, 0, model_name
