"""Parse terminal commands and display Alfred's answer."""

import argparse
import sys

from hf_openrouter import create_client, free_model_id, load_openrouter_key

from .agent import answer_question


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
        model = free_model_id()
        with create_client(api_key) as client:
            print(answer_question(question, client, model))
    except (OSError, ValueError) as error:
        print(f"alfred1: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
