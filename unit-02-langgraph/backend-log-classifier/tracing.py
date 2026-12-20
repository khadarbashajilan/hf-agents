"""Run the classification graph with optional, redacted Langfuse tracing."""

import json
import os

from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from langfuse.types import MaskOtelSpansParams, MaskOtelSpansResult, OtelSpanPatch

from graph import ACTIONS, build_graph
from schemas import LogState

TRACE_NAME = "classify-backend-log"
OBSERVATION_INPUT = "langfuse.observation.input"
OBSERVATION_OUTPUT = "langfuse.observation.output"
SAFE_ATTRIBUTES = frozenset(
    {
        "langfuse.environment",
        "langfuse.internal.as_root",
        "langfuse.internal.is_app_root",
        "langfuse.observation.completion_start_time",
        "langfuse.observation.cost_details",
        "langfuse.observation.level",
        "langfuse.observation.model.name",
        "langfuse.observation.type",
        "langfuse.observation.usage_details",
        "langfuse.release",
        "langfuse.trace.name",
    }
)


def mask_backend_log_spans(*, params: MaskOtelSpansParams) -> MaskOtelSpansResult:
    """Keep operational fields and rebuild the root payload from fixed values."""
    patches = {}
    for identifier, span in params.spans.items():
        safe_payload = {}
        if span.name == TRACE_NAME:
            safe_payload[OBSERVATION_INPUT] = json.dumps({"log": "[redacted]"})
            if output := span.attributes.get(OBSERVATION_OUTPUT):
                severity = json.loads(output).get("severity")
                if severity in ACTIONS:
                    safe_payload[OBSERVATION_OUTPUT] = json.dumps(
                        {"severity": severity, "action": ACTIONS[severity]}
                    )
        patches[identifier] = OtelSpanPatch(
            delete_attributes=tuple(span.attributes.keys() - SAFE_ATTRIBUTES),
            set_attributes=safe_payload,
        )
    return MaskOtelSpansResult(span_patches=patches)


def classify_log(log: str) -> LogState:
    """Invoke the graph and flush any enabled telemetry before the CLI exits."""
    graph = build_graph()
    tracing_enabled = (
        os.getenv("LANGFUSE_TRACING_ENABLED", "true").strip().lower() != "false"
    )
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    if not (tracing_enabled and public_key and secret_key):
        return graph.invoke({"log": log})

    # Langfuse processes embedded media before applying the export mask.
    os.environ["LANGFUSE_MEDIA_UPLOAD_ENABLED"] = "false"
    langfuse = Langfuse(
        public_key=public_key,
        secret_key=secret_key,
        mask_otel_spans=mask_backend_log_spans,
    )
    try:
        return graph.invoke(
            {"log": log},
            config={
                "run_name": TRACE_NAME,
                "callbacks": [CallbackHandler(public_key=public_key)],
            },
        )
    finally:
        langfuse.flush()
