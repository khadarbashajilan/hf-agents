"""Send chat-completion requests to OpenRouter."""

from openai import APIConnectionError, APIStatusError, OpenAI, RateLimitError

OPENROUTER_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"


def complete(payload: dict, api_key: str) -> dict:
    """Send a request and return the assistant message."""
    try:
        with OpenAI(
            api_key=api_key, base_url=OPENROUTER_URL, timeout=30, max_retries=0
        ) as client:
            completion = client.chat.completions.create(**payload)
    except RateLimitError as error:
        raise ValueError("OpenRouter rate limit reached (HTTP 429)") from error
    except APIStatusError as error:
        raise ValueError(f"OpenRouter request failed (HTTP {error.status_code})") from error
    except APIConnectionError as error:
        raise ValueError(f"OpenRouter request failed ({error})") from error

    choices = getattr(completion, "choices", None)
    if not choices or choices[0].message is None:
        raise ValueError("Unexpected response from OpenRouter")
    return choices[0].message.model_dump(exclude_unset=True)
