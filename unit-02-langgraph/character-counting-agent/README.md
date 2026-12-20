# Unit 2 · Character-counting ReAct agent

This standalone CLI uses a LangGraph assistant and one Python tool, `count_character`. OpenRouter interprets the question and supplies the tool arguments. Python counts exact, case-sensitive matches, and the model uses the result to answer.

## How to use

Use Python 3.13 or newer and `uv`. [Set up your OpenRouter key](#configure-openrouter), then run from the repository root:

```bash
cd unit-02-langgraph/character-counting-agent
uv run agent1 'How many "e" are in "seventeen"?'
```

```text
Tool call: count_character({"text": "seventeen", "character": "e"})
Tool result: 4
Answer: 4
```

The first `uv run` installs the project's dependencies. The model may phrase the final answer differently.

### Try more commands

Run these from the character-counting project directory. Put the whole question in quotes and specify one character and the text to search.

```bash
uv run agent1 'How many "a" are in "banana"?'
uv run agent1 'How many uppercase "A" characters are in "AaAa"?'
uv run agent1 --help
```

The expected counts are **3** and **2**. Uppercase and lowercase count separately.

## Configure OpenRouter

The CLI checks the `OPENROUTER_API_KEY` environment variable first. It then reads `$XDG_CONFIG_HOME/openrouter/env` if `XDG_CONFIG_HOME` is set, or `~/.config/openrouter/env` otherwise. You can reuse an existing key in that file. The file entry looks like this:

```bash
OPENROUTER_API_KEY='your-openrouter-key'
```

To enter the key for the current Bash session, run:

```bash
read -rsp 'OpenRouter API key: ' OPENROUTER_API_KEY && printf '\n'
export OPENROUTER_API_KEY
```

The default model is `openrouter/free`. Pass `--model provider/model:free` or set `OPENROUTER_MODEL` to choose a free variant that supports tool calling.

## The ReAct loop

The CLI follows the Colab notebook's LangGraph flow:

```text
       User asks a question
                 |
                 v
  +--> Assistant calls the model
  |              |
  |              v
  |      Tool requested? -- No --> CLI prints the answer
  |              |
  |             Yes
  |              |
  |              v
  |      ToolNode runs count_character
  |              |
  |              v
  +------ Add the count to the message history
```

1. The **assistant** receives the question and can request `count_character` with the text and single character it wants to count.
2. **`ToolNode`** runs the Python function and adds its result to the conversation.
3. The graph **returns to the assistant**, which can call a tool again or give a final answer. `tools_condition` routes each assistant reply, and a reply without a tool call ends the run.

The notebook stores messages and an optional image path. The CLI only needs the message history, so it uses `MessagesState` and streams graph updates to the terminal. LangChain derives a Pydantic argument schema for `count_character` from its type hints.

The CLI run allows up to 12 graph steps. Each round uses one assistant step and one tool step. The assistant can answer after five tool rounds, on step 11. If it requests a sixth round, the tool node runs on step 12 and the CLI exits with a recursion-limit error before the next assistant reply.

## Source files

1. [`cli.py`](src/agent1/cli.py) reads the question, sets up the model, and handles errors and exit codes. It uses the shared OpenRouter package for credentials and model setup. [Shared OpenRouter package](../../shared/openrouter-client/)
2. [`agent.py`](src/agent1/agent.py) defines the prompt and graph. `stream_messages()` runs the graph with the step limit and yields messages in order.
3. [`tools.py`](src/agent1/tools.py) validates that the search character has length one and counts case-sensitive matches.
4. [`output.py`](src/agent1/output.py) prints tool calls, tool results, and the final answer as they arrive.
