"""Persist whether Alfred may use its weather tool."""

from pathlib import Path

from .config import config_home


def _disabled_marker() -> Path:
    """Locate the user-level setting that disables tools."""
    return config_home() / "alfred1" / "tools-disabled"


def tools_enabled() -> bool:
    """Return whether Alfred can call its tools. Access defaults to enabled."""
    try:
        _disabled_marker().stat()
    except FileNotFoundError:
        return True
    return False


def set_tools_enabled(enabled: bool) -> None:
    """Store the requested setting for future invocations."""
    marker = _disabled_marker()
    if enabled:
        marker.unlink(missing_ok=True)
    else:
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.touch(mode=0o600)
