"""Parse terminal commands and display Alfred's answer."""

import argparse
import os
import sys

from .agent import WEATHER_TOOL, answer_question
from .config import load_openrouter_key
from .openrouter import DEFAULT_MODEL
from .tool_access import set_tools_enabled, tools_enabled


def main() -> int:
    """Run alfred1 and return its exit status."""
    if sys.argv[1:2] == ["tools"]:
        return _manage_tools(sys.argv[2:])

    parser = argparse.ArgumentParser(
        prog="alfred1",
        description="Ask Alfred a question or look up current weather.",
        epilog="Manage tool access with alfred1 tools {list,on,off,status}.",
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
        print(answer_question(question, api_key, model, use_tools=tools_enabled()))
    except (OSError, ValueError) as error:
        print(f"alfred1: {error}", file=sys.stderr)
        return 1
    return 0


def _manage_tools(arguments: list[str]) -> int:
    """Show or change whether Alfred can look up weather."""
    parser = argparse.ArgumentParser(prog="alfred1 tools")
    parser.add_argument("action", choices=["list", "on", "off", "status"])
    action = parser.parse_args(arguments).action

    try:
        if action in {"on", "off"}:
            set_tools_enabled(action == "on")
        state = "on" if tools_enabled() else "off"
    except OSError as error:
        print(f"alfred1: could not update tool access ({error}).", file=sys.stderr)
        return 1

    if action == "list":
        tool = WEATHER_TOOL["function"]
        print(f'{tool["name"]}  [{state}]  {tool["description"]}')
    else:
        print(f"Tool access is {state}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
