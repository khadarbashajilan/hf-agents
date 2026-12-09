"""Send chat-completion requests to OpenRouter."""

import json
from urllib.request import Request, urlopen

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openrouter/free"


def complete(payload: dict, api_key: str) -> dict:
    """Send a request and return the assistant message."""
    request = Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
    except (OSError, ValueError) as error:
        raise ValueError(f"OpenRouter request failed ({error})") from error

    try:
        message = result["choices"][0]["message"]
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError("Unexpected response from OpenRouter") from error
    if not isinstance(message, dict):
        raise ValueError("Unexpected message from OpenRouter")
    return message
