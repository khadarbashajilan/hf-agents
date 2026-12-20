"""Route a classified log to the corresponding severity node."""

from langgraph.graph import END, START, StateGraph

from classifier import classify
from schemas import LogState, Severity

ACTIONS: dict[Severity, str] = {
    "DEBUG": "No action required.",
    "INFO": "Record event.",
    "WARNING": "Monitor condition.",
    "ERROR": "Investigate failure.",
    "CRITICAL": "Escalate immediately.",
}


def route(state: LogState) -> Severity:
    """Select the node named after the predicted severity."""
    return state["severity"]


def handle_severity(state: LogState) -> dict[str, str]:
    """Return the fixed action for the selected branch."""
    return {"action": ACTIONS[state["severity"]]}


def build_graph():
    """Compile one classification step followed by one severity branch."""
    graph = StateGraph(LogState)
    graph.add_node("classifier", classify)
    graph.add_edge(START, "classifier")
    graph.add_conditional_edges("classifier", route)

    graph.add_node("DEBUG", handle_severity)
    graph.add_edge("DEBUG", END)

    graph.add_node("INFO", handle_severity)
    graph.add_edge("INFO", END)

    graph.add_node("WARNING", handle_severity)
    graph.add_edge("WARNING", END)

    graph.add_node("ERROR", handle_severity)
    graph.add_edge("ERROR", END)

    graph.add_node("CRITICAL", handle_severity)
    graph.add_edge("CRITICAL", END)

    return graph.compile()
