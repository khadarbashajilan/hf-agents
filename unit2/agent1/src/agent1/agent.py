"""Build the LangGraph assistant and its tool-calling loop."""

from langchain_core.messages import SystemMessage
from langchain_openrouter import ChatOpenRouter
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from .tools import count_character


def build_graph(model: ChatOpenRouter) -> CompiledStateGraph:
    """Build the assistant and tool loop using the conversation as graph state."""
    tools = [count_character]
    model_with_tools = model.bind_tools(tools)
    instructions = SystemMessage(
        content=(
            "You count characters in text. Always call count_character when the user "
            "provides text and one character to count. Copy both exactly. "
            "Use the tool result for the final answer. If either input is missing "
            "or ambiguous, ask a brief clarifying question."
        )
    )

    def assistant(state: MessagesState) -> MessagesState:
        """Ask the model for its next message using the accumulated conversation."""
        reply = model_with_tools.invoke([instructions, *state["messages"]])
        return {"messages": [reply]}

    graph = StateGraph(MessagesState)
    graph.add_node("assistant", assistant)
    graph.add_node("tools", ToolNode(tools, handle_tool_errors=True))
    graph.add_edge(START, "assistant")
    graph.add_conditional_edges("assistant", tools_condition)
    graph.add_edge("tools", "assistant")
    return graph.compile()
