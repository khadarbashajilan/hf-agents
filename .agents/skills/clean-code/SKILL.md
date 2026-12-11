---
name: clean-code
description: Keep implementation and refactors readable in this repository. Use when writing, changing, or reviewing code, especially CLI entry points, agent workflows, tools, and shared LLM clients.
---

# Clean code

- Organize code by responsibility. Keep substantial CLI parsing and output, agent orchestration, tool logic, and configuration in modules with clear names. Use `__init__.py` for package documentation and deliberate public exports. Split a module when its responsibilities can be understood or changed independently. Keep closely related logic together.
- Give every new or changed Python module and function a docstring, including private and nested functions. Explain its purpose and any behavior the signature leaves unclear.
- Keep each project runnable on its own. Reuse patterns and configuration conventions across units while keeping imports and runtime dependencies within each project.
- Prefer direct code, descriptive names, and existing helpers. Add an abstraction or dependency when it solves a concrete problem in the requested work. Use the validation the current framework already provides when it covers the inputs.
- Preserve entry points and user-visible behavior during refactors. Verify the normal path and any affected error path. For an LLM-powered CLI, exercise the tool loop with a controlled model response when that makes the check repeatable.

## LLM-backed applications

- Use the [shared OpenRouter package](../../../shared/openrouter-client/) for any new LLM-backed CLI, tool, or service in `hf-agents`. Declare it as a local project dependency so each app can still run from its own directory.
- Use `create_client()` for direct SDK requests or `create_chat_model()` for LangChain and LangGraph. Reuse the client throughout a run and keep prompts, schemas, and workflow logic in the app.
- Use `free_model_id()` to resolve `OPENROUTER_MODEL` and enforce free-only usage. Choose `openrouter/free` or a `:free` variant that supports the app's required capabilities, such as tool calling or JSON Schema structured output.
- Reuse `OPENROUTER_API_KEY` from the process environment. When the app supports the shared XDG configuration file as a fallback, use `load_openrouter_key()`. Keep credentials out of code, logs, and test fixtures.
- Check the app's normal path and provider error handling with mocked responses.
