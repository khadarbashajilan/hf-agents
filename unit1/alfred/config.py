"""Read Alfred's user-level configuration."""

import os
import shlex
from pathlib import Path


def config_home() -> Path:
    """Return the user's XDG configuration directory."""
    return Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config")


def load_openrouter_key() -> str | None:
    """Read the OpenRouter key from the environment or shared config file."""
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if key:
        return key

    key_file = config_home() / "openrouter" / "env"
    try:
        contents = key_file.read_text(encoding="utf-8")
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
