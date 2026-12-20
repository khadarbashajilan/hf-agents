# Unit 1 · Alfred weather assistant

Alfred answers general questions and can make one Open-Meteo lookup when the model asks for current weather.

## How to use

Use Python 3.10 or newer and `uv`. [Set up your OpenRouter key](#configure-openrouter), then run from the repository root:

```bash
cd unit-01-alfred-weather
uv run alfred1 "What is the weather in Pune?"
```

The first `uv run` installs the project's dependencies. Pass the whole question as a single quoted argument. Alfred can look up current weather using the weather tool.

### Try more commands

Run these from the Alfred project directory.

```bash
uv run alfred1 "What causes rain?"
uv run alfred1 "What is the current weather in London, United Kingdom?"
uv run alfred1 --help
```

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

The default model is `openrouter/free`. Set `OPENROUTER_MODEL` to choose a `:free` variant. Use a model that supports tool calling for weather questions.

## The model and the agent

- **LLM (large language model)** — Produces an answer or requests a tool when it needs information it can look up.
- **Agent** — The code that coordinates the model and its tools. Python sends the question, handles any tool request, and gives the result back to the model.
- **Prompt and messages** — The system message gives the model instructions. The user message contains the question. A tool message carries data returned by a function.

## Tools and APIs

- **Tool** — A function the model can ask the program to run. `get_weather` is a tool that takes a city and returns current conditions.
- **Tool schema** — The description the model sees before choosing a tool. It lists the function name, what it does, and which inputs are required or optional.
- **Tool call** — A structured request from the model containing a function name and arguments. Python validates the request and runs the function. The call ID matches the result to the request.
- **API** — An interface programs use to exchange data. OpenRouter routes model requests. Open-Meteo serves weather data over HTTP. JSON is the text format used for the structured data they exchange.
- **Geocoding** — Turning a place name into latitude and longitude. The weather API uses those coordinates to find the current conditions.

## Python libraries in the flow

- **OpenRouter SDK** sends chat messages through the [shared OpenRouter client](../shared/openrouter-client/).
- **Pydantic** generates the tool schema and validates the model's arguments from the same input definition.
- **Requests** sends the city and coordinate lookups to Open-Meteo and reads the JSON responses.

## One weather lookup

```text
User asks a question
        |
        v
Python sends the question and tool schema
        |
        v
OpenRouter model response
        |
        +-- Direct answer --> CLI prints the answer
        |
        +-- get_weather with a city
                |
                v
            Python validates and runs get_weather
                |
                v
            Open-Meteo converts the city to coordinates
                |
                v
            Open-Meteo returns current conditions
                |
                v
            Python sends the result and call ID back to the model
                |
                v
            Model writes the final answer
                |
                v
            CLI prints the answer
```

1. The model receives a question about Pune along with the available tool schema.
2. It requests `get_weather` with Pune as the city. Python runs the lookup.
3. Python sends the weather data back to the model, which uses it to write the answer.

If the model answers directly, the flow ends after the first response.
