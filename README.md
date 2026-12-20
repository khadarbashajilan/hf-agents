# HF Agents exercises

Three standalone Python exercises from the Hugging Face Agents Course. Each project has its own setup and examples.

| Project | What to study | Entry point |
| --- | --- | --- |
| [Unit 1 · Alfred weather assistant](unit-01-alfred-weather/README.md) | How a model requests a tool and uses its result to answer. | `uv run alfred1` |
| [Unit 2 · Character-counting agent](unit-02-langgraph/character-counting-agent/README.md) | How a LangGraph ReAct loop alternates between model and tool steps. | `uv run agent1` |
| [Unit 2 · Backend log classifier](unit-02-langgraph/backend-log-classifier/README.md) | How structured model output selects a fixed branch in a graph. | `python cli.py` |

Run each command from its project directory after following that project's setup instructions. The projects use the [shared OpenRouter client](shared/openrouter-client/) for model setup.

## Repository conventions

- Use a numbered unit name for course order and a descriptive, kebab-case name for project folders and supporting files.
- Keep each project's setup, run examples, and code reading order in its `README.md`. Keep longer walkthroughs and sample data beside the project they describe.
- Keep dependency manifests and lockfiles with their projects. Local environments, build output, and real `.env` files are ignored at the repository root.

See [AGENTS.md](AGENTS.md) for implementation and review guidance.
