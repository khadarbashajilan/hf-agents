"""Display streamed assistant and tool messages in the terminal."""

import json

from langchain_core.messages import AIMessage, AnyMessage, ToolMessage


def print_message(message: AnyMessage) -> None:
    """Print a tool request, tool result, or final answer as it arrives."""
    if isinstance(message, ToolMessage):
        print(f"Tool result: {message.content}", flush=True)
    elif isinstance(message, AIMessage):
        for call in message.tool_calls:
            arguments = json.dumps(call["args"], ensure_ascii=False)
            print(f"Tool call: {call['name']}({arguments})", flush=True)
        if not message.tool_calls and message.text:
            print(f"Answer: {message.text}", flush=True)
