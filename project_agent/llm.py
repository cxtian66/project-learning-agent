from __future__ import annotations

import json
import os
from urllib import error, request


DEFAULT_MODEL = os.environ.get("PROJECT_AGENT_MODEL", "gpt-4.1-mini")
DEFAULT_BASE_URL = os.environ.get("PROJECT_AGENT_BASE_URL", "https://api.openai.com/v1")


def call_model(prompt: str) -> str:
    api_key = os.environ.get("PROJECT_AGENT_API_KEY")
    if not api_key:
        raise RuntimeError("PROJECT_AGENT_API_KEY is required unless you run with --print-prompt.")

    payload = json.dumps(
        {
            "model": DEFAULT_MODEL,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a precise project learning assistant. Follow the provided rules and use only the supplied evidence.",
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        }
    ).encode("utf-8")

    http_request = request.Request(
        f"{DEFAULT_BASE_URL}/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with request.urlopen(http_request) as response:
            body = response.read().decode("utf-8")
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Model request failed ({exc.code}): {body}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Model request failed: {exc.reason}") from exc

    data = json.loads(body)
    content = data.get("choices", [{}])[0].get("message", {}).get("content")
    if not content:
        raise RuntimeError("Model response did not include message content.")

    return content
