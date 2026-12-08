"""Server-side LLM client supporting OpenAI and Google Gemini structured JSON calls."""

import json
import re
from typing import Any, Dict, Optional

from app.core.config import get_settings

JSON_BLOCK_RE = re.compile(r"\{.*\}", re.DOTALL)


def _extract_json_object(raw_text: str) -> Optional[Dict[str, Any]]:
    text = (raw_text or "").strip()
    if not text:
        return None
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        match = JSON_BLOCK_RE.search(text)
        if not match:
            return None
        try:
            parsed = json.loads(match.group(0))
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None


def has_configured_ai_provider() -> bool:
    """Return True if an AI provider API key is present in backend settings."""
    settings = get_settings()
    provider = settings.AI_PROVIDER.lower().strip()
    if provider == "gemini":
        return bool(settings.GEMINI_API_KEY.strip())
    if provider == "openai":
        return bool(settings.OPENAI_API_KEY.strip())
    return bool(settings.OPENAI_API_KEY.strip() or settings.GEMINI_API_KEY.strip())


def generate_structured_json(
    system_prompt: str,
    user_prompt: str,
    timeout_seconds: float = 20.0,
) -> Optional[Dict[str, Any]]:
    """Invoke the configured backend LLM and parse a structured JSON object."""
    settings = get_settings()
    provider = settings.AI_PROVIDER.lower().strip()

    # Try primary configured provider, then alternate if available
    providers_to_try = []
    if provider == "gemini":
        if settings.GEMINI_API_KEY.strip():
            providers_to_try.append("gemini")
        if settings.OPENAI_API_KEY.strip():
            providers_to_try.append("openai")
    else:
        if settings.OPENAI_API_KEY.strip():
            providers_to_try.append("openai")
        if settings.GEMINI_API_KEY.strip():
            providers_to_try.append("gemini")

    for active_provider in providers_to_try:
        try:
            if active_provider == "openai":
                from openai import OpenAI

                client = OpenAI(
                    api_key=settings.OPENAI_API_KEY.strip(),
                    timeout=timeout_seconds,
                )
                response = client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    temperature=0.2,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                content = response.choices[0].message.content or ""
                parsed = _extract_json_object(content)
                if parsed is not None:
                    return parsed

            elif active_provider == "gemini":
                import google.generativeai as genai

                genai.configure(api_key=settings.GEMINI_API_KEY.strip())
                model = genai.GenerativeModel(
                    model_name=settings.GEMINI_MODEL,
                    system_instruction=system_prompt,
                    generation_config={
                        "temperature": 0.2,
                        "response_mime_type": "application/json",
                    },
                )
                response = model.generate_content(user_prompt)
                content = getattr(response, "text", "") or ""
                parsed = _extract_json_object(content)
                if parsed is not None:
                    return parsed
        except Exception:
            continue

    return None
