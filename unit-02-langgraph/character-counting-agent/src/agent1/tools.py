"""Define the Python tools the character-counting agent can call."""

from langchain_core.tools import tool


@tool
def count_character(text: str, character: str) -> int:
    """Count occurrences of one character in text. Matching is case-sensitive."""
    if len(character) != 1:
        raise ValueError("Provide exactly one character to count.")
    return text.count(character)
