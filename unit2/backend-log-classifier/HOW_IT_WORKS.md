# How the backend log classifier works

Suppose your app logs `Database connection refused after three retries.`

The language model might classify this as **ERROR** because a request failed. Python then looks up the recommended action, **Investigate failure.** The CLI prints that advice. It doesn't contact anyone or change the database.

```text
Read one log
    |
    v
Ask the model for severity and reason
    |
    v
Route by severity
    +-- DEBUG -----> No action required     --> END
    +-- INFO ------> Record event           --> END
    +-- WARNING ---> Monitor condition      --> END
    +-- ERROR -----> Investigate failure    --> END
    +-- CRITICAL --> Escalate immediately   --> END
```

## Follow one log through the code

1. [cli.py](cli.py) hands the log to [tracing.py](tracing.py), which starts the workflow with `{"log": log}`. This dictionary is the **state**, the data shared between steps. When Langfuse is configured, the graph invocation also receives a tracing callback.
2. [classifier.py](classifier.py) uses **LangChain** to ask a model through OpenRouter for two fields, `severity` and `reason`. **Pydantic** checks the reply against [schemas.py](schemas.py). It rejects unknown labels and blank reasons.
3. [graph.py](graph.py) uses **LangGraph** to decide what runs next. A **node** is a step that runs a Python function. An **edge** connects steps. A **conditional edge** picks a path using the current state.

In our example, the classifier adds `severity` and `reason` to the state. Then `route()` reads `ERROR` and selects the matching node. That node adds `action` using the `ACTIONS` dictionary. The original log stays in the state throughout.

**Try it yourself.** Open [graph.py](graph.py) and find `ACTIONS`. What would the CLI recommend if the model returned `WARNING` instead?
