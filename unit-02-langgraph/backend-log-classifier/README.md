# Backend Log Classifier

Classify one backend log by its stated impact and print the action associated with its severity.

## Learning goal

Trace how LangGraph carries input through shared state, merges an LLM classification into that state, and uses the resulting label to choose the next node. This CLI adapts the branching exercise from the *Alfred the Mail Sorting Butler* notebook to backend logs.

| Mail-sorting notebook | Backend log CLI |
| --- | --- |
| The read node receives an email. | The CLI reads a log and passes it to the graph. |
| The classifier records whether the email is spam. | The classifier records one of five severities and a short reason. |
| The router reads the classification and chooses a branch. | The router reads the severity and selects the matching handler. |
| Each branch handles the email before reaching `END`. | Each handler sets a fixed action and goes directly to `END`. |

This project focuses on the classification call and the conditional edge that follows it. Optional Langfuse tracing shows how those steps execute together.

## Setup and run

From the repository root, enter the classifier project directory.

```bash
cd unit-02-langgraph/backend-log-classifier
```

If you need a local `.env`, copy `.env.example` to `.env` and fill in `OPENROUTER_API_KEY`. Load it into your shell before running the CLI. [Environment template](.env.example)

```bash
set -a
source .env
set +a
```

From the `backend-log-classifier` directory, create a virtual environment, then install the pinned dependencies. The CLI was tested with Python 3.14.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python cli.py
python cli.py "Database connection refused after three retries"
python cli.py "All database replicas unavailable; application cannot serve requests"
```

The CLI uses the [shared OpenRouter client](../../shared/openrouter-client/) and reads `OPENROUTER_API_KEY` from the current process. It defaults to `liquid/lfm-3-1.7b:free`, which OpenRouter lists with support for JSON Schema structured output and temperature. To override it, set `OPENROUTER_MODEL` to a compatible `:free` variant or `openrouter/free`. The CLI rejects other model IDs before sending the log and disables provider fallback. Each classification makes one synchronous model call. [Default model](https://openrouter.ai/liquid/lfm-3-1.7b:free) · [Free model router](https://openrouter.ai/openrouter/free) · [OpenRouter structured outputs](https://openrouter.ai/docs/guides/features/structured-outputs)

## Langfuse tracing

To enable tracing, export `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` from your Langfuse project's API key settings. Set `LANGFUSE_BASE_URL` to your project region or self-hosted instance. If you keep these settings in the local `.env`, load them with `set -a; source .env; set +a` before running the CLI. [Langfuse setup](https://langfuse.com/integrations/frameworks/langchain)

Set `LANGFUSE_TRACING_ENABLED=false` to pause tracing while keeping your keys configured. Set it to `true` or unset it to resume tracing. After changing `.env`, reload it in your shell. For a single run, use `LANGFUSE_TRACING_ENABLED=false python cli.py "Database connection refused"`.

Look for `classify-backend-log` in Langfuse. The trace shows the graph path, the model and token counts when provided, and the final severity and action. It masks the input log and excludes the generated reason, message bodies, and provider error details. The CLI disables embedded media uploads and flushes traces before it exits, including on classification errors.

## Graph

```text
START
  |
  v
Classifier (one LLM call)
  |
  v
Conditional routing
  +--> DEBUG handler    --> END
  +--> INFO handler     --> END
  +--> WARNING handler  --> END
  +--> ERROR handler    --> END
  +--> CRITICAL handler --> END
```

1. `cli.py` passes the original log to `tracing.py`, which calls `invoke()` on the compiled graph.
2. The classifier sends the log as data. The system prompt defines the severity levels and asks the model to use only the stated impact. `with_structured_output(..., method="json_schema")` sends a schema derived from the Pydantic model and validates the response locally. The `Literal` limits severity to five values. The node returns `severity` and `reason`, which LangGraph merges into the existing state. Invalid output stops the run. [ChatOpenRouter structured output](https://reference.langchain.com/python/langchain-openrouter/chat_models/ChatOpenRouter/with_structured_output)
3. `add_conditional_edges()` calls `route()` with the updated state. The severity is also the destination node name, so exactly one handler runs. Each handler adds a fixed `action` string and its outgoing edge leads to `END`. [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api)
4. The CLI prints the final severity, reason, and action. The action is a text response.

This is a classification and routing workflow because the model supplies a label for a fixed set of branches. A ReAct agent would repeatedly use a model to choose tools and react to their results.

To inspect the graph that LangGraph actually compiled, print its edges locally. This makes no model call.

```bash
python - <<'PY'
from graph import build_graph

for edge in build_graph().get_graph().edges:
    arrow = "-.->" if edge.conditional else "-->"
    print(f"{edge.source} {arrow} {edge.target}")
PY
```

## Reading the code

1. Start with `cli.py` for input, output, and error handling.
2. Follow `build_graph()` in `graph.py` to see the five branches. All five nodes share `handle_severity()`, which looks up the action in `ACTIONS`.
3. Read `classifier.py` for the prompt and OpenRouter call, then `schemas.py` for the response and graph state.

Follow an example from input to output in the [classifier walkthrough](how-it-works.md).

Use the 25 synthetic, manually labelled logs as examples for evaluation. [Severity examples](severity-examples.json)
