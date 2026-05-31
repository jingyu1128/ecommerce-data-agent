from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY not set. Copy .env.example to .env and fill in your key."
        )
    base_url = os.getenv("OPENAI_BASE_URL") or os.getenv(
        "OPENAI_API_BASE", "https://api.openai.com/v1"
    )
    return OpenAI(api_key=api_key, base_url=base_url)


def get_model() -> str:
    return os.getenv("MODEL_NAME", "gpt-4o-mini")


def chat_completion(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]] | None = None,
) -> Any:
    client = get_client()
    kwargs: dict[str, Any] = {
        "model": get_model(),
        "messages": messages,
        "temperature": 0.2,
    }
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"
    return client.chat.completions.create(**kwargs)
