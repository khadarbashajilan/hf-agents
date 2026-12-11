"""Read terminal input and display the character-counting agent trace."""

import argparse
import json
import os
import sys

from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.errors import GraphRecursionError
from openai import OpenAIError

from .agent import build_graph
from .config import load_openrouter_key


def _print_message(message: AnyMessage) -> None:
    """Print a tool request, tool result, or final answer as it arrives."""
    if isinstance(message, ToolMessage):
        print(f"Tool result: {message.content}", flush=True)
    elif isinstance(message, AIMessage):
        for call in message.tool_calls:
            arguments = json.dumps(call["args"], ensure_ascii=False)
            print(f"Tool call: {call['name']}({arguments})", flush=True)
        if not message.tool_calls and message.text:
            print(f"Answer: {message.text}", flush=True)


def main() -> int:
    """Read the CLI question, run the graph, and return an exit status."""
    parser = argparse.ArgumentParser(description="Count characters with a LangGraph agent.")
    parser.add_argument("question", help="a question about a character count")
    parser.add_argument(
        "--model",
        default=os.getenv("OPENROUTER_MODEL") or "openrouter/free",
        help="OpenRouter model ID (defaults to OPENROUTER_MODEL or openrouter/free)",
    )
    args = parser.parse_args()
    question = args.question.strip()
    if not question:
        parser.error("enter a question")

    try:
        api_key = load_openrouter_key()
    except (OSError, ValueError) as error:
        print(f"agent1: could not read the OpenRouter key ({error})", file=sys.stderr)
        return 1
    if not api_key:
        print(
            "agent1: set OPENROUTER_API_KEY or add it to your openrouter/env config file",
            file=sys.stderr,
        )
        return 1

    model = ChatOpenAI(
        model=args.model,
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        temperature=0,
        timeout=30,
        max_retries=0,
    )
    graph = build_graph(model)
    try:
        for update in graph.stream(
            {"messages": [HumanMessage(content=question)]},
            config={"recursion_limit": 12},
            stream_mode="updates",
        ):
            for node in update.values():
                for message in node["messages"]:
                    _print_message(message)
    except (OpenAIError, GraphRecursionError) as error:
        print(f"agent1: {str(error).replace(api_key, '[redacted]')}", file=sys.stderr)
        return 1
    return 0
