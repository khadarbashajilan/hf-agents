"""Translate OpenRouter chat responses for Alfred's weather tool loop."""

from httpx import RequestError
from openrouter import OpenRouter
from openrouter.errors import OpenRouterError


def complete(payload: dict, client: OpenRouter) -> dict:
    """Send a request on the existing client and return its assistant message."""
    try:
        completion = client.chat.send(**payload)
    except OpenRouterError as error:
        if error.status_code == 429:
            raise ValueError("OpenRouter rate limit reached (HTTP 429)") from error
        raise ValueError(f"OpenRouter request failed (HTTP {error.status_code})") from error
    except RequestError as error:
        raise ValueError("Could not connect to OpenRouter or the request timed out") from error

    if not completion.choices or completion.choices[0].message is None:
        raise ValueError("Unexpected response from OpenRouter")
    return completion.choices[0].message.model_dump(by_alias=True, exclude_unset=True)
