"""Parse terminal commands and display Alfred's answer."""

import argparse
import os
import sys

from .agent import answer_question
from .config import load_openrouter_key
from .openrouter import DEFAULT_MODEL


def main() -> int:
    """Run alfred1 and return its exit status."""
    parser = argparse.ArgumentParser(
        prog="alfred1",
        description="Ask Alfred a question or look up current weather.",
    )
    parser.add_argument("question", help='a question such as "What is the weather in Pune?"')
    question = parser.parse_args().question.strip()
    if not question:
        parser.error("enter a question")

    try:
        api_key = load_openrouter_key()
        if not api_key:
            raise ValueError("set OPENROUTER_API_KEY or configure openrouter/env")
        model = os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL
        print(answer_question(question, api_key, model))
    except (OSError, ValueError) as error:
        print(f"alfred1: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
