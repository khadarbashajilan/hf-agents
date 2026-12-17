"""Define the validated model response and the state shared by graph nodes."""

from typing import Literal, NotRequired, TypedDict

from pydantic import BaseModel, ConfigDict

Severity = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Classification(BaseModel):
    """The two fields the model must return."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)
    severity: Severity
    reason: str


class LogState(TypedDict):
    """Shared state, with only the original log required at entry."""
    log: str
    severity: NotRequired[Severity]
    reason: NotRequired[str]
    action: NotRequired[str]
