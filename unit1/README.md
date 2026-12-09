# Unit 1 · Agents and tool calling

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

- **OpenAI SDK (`openai`)** sends chat messages to OpenRouter and receives the model's reply.
- **Pydantic** generates the tool schema and validates the model's arguments from the same input definition.
- **Requests** sends the city and coordinate lookups to Open-Meteo and reads the JSON responses.

## One weather lookup

```mermaid
flowchart TD
    User["User asks a question"] --> Agent["Python sends the question and tool schema"]
    Agent --> Model{"OpenRouter model response"}
    Model -->|Direct answer| CLI["CLI prints the answer"]
    Model -->|get_weather with a city| Tool["Python validates and runs get_weather"]
    Tool --> Geocode["Open-Meteo converts the city to coordinates"]
    Geocode --> Weather["Open-Meteo returns current conditions"]
    Weather --> Result["Python sends the result and call ID back to the model"]
    Result --> Answer["Model writes the final answer"]
    Answer --> CLI
```

1. The model receives a question about Pune along with the available tool schema.
2. It requests `get_weather` with Pune as the city. Python runs the lookup.
3. Python sends the weather data back to the model, which uses it to write the answer.

If the model answers directly, the flow ends after the first response.
