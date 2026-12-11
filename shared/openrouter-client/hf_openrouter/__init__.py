"""Create OpenRouter clients and resolve shared credentials and free models."""

from __future__ import annotations

import os
import shlex
from pathlib import Path
from typing import TYPE_CHECKING

from openrouter import OpenRouter

if TYPE_CHECKING:
    from langchain_openrouter import ChatOpenRouter

DEFAULT_MODEL = "openrouter/free"


class PaidModelError(ValueError):
    """The selected OpenRouter model ID is outside the free tier."""


def load_openrouter_key() -> str | None:
    """Use the environment key first, then read the shared OpenRouter config file."""
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if key:
        return key

    config_home = Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")
    try:
        contents = (config_home / "openrouter" / "env").read_text(encoding="utf-8")
    except FileNotFoundError:
        return None

    for line in contents.splitlines():
        name, _, value = line.strip().removeprefix("export ").partition("=")
        if name.strip() == "OPENROUTER_API_KEY":
            parts = shlex.split(value, comments=True)
            if len(parts) > 1:
                raise ValueError("expected a single value in the OpenRouter key file")
            if parts:
                return parts[0].strip() or None
    return None


def free_model_id(model: str | None = None, *, default: str = DEFAULT_MODEL) -> str:
    """Resolve an explicit choice or environment override and require a free model."""
    model_id = (model or os.getenv("OPENROUTER_MODEL", "")).strip() or default
    if model_id != DEFAULT_MODEL and not model_id.endswith(":free"):
        raise PaidModelError("Choose an OpenRouter model ending in :free or use openrouter/free.")
    return model_id


def create_client(api_key: str, *, timeout_ms: int = 30_000) -> OpenRouter:
    """Create an OpenRouter SDK client without automatic retries."""
    return OpenRouter(
        api_key=api_key,
        server_url="https://openrouter.ai/api/v1",
        timeout_ms=timeout_ms,
        retry_config=None,
    )


def create_chat_model(
    model: str, api_key: str, *, timeout_ms: int = 30_000, require_parameters: bool = False,
) -> ChatOpenRouter:
    """Wrap the shared SDK client with LangChain for tools or structured output."""
    from langchain_openrouter import ChatOpenRouter

    return ChatOpenRouter(
        model=free_model_id(model),
        api_key=api_key,
        client=create_client(api_key, timeout_ms=timeout_ms),
        temperature=0,
        max_retries=0,
        openrouter_provider={
            "require_parameters": require_parameters,
            "allow_fallbacks": False,
        },
    )
