# LangGraph

This repository is my personal practice workspace for learning LangGraph and
building AI workflows with Python.

I practiced each concept step by step, starting with a basic graph and moving
toward chat messages, state reducers, SQLite memory, and tool calling. The
examples use Pydantic models for graph state and Ollama through
`langchain-ollama`.

## What I Learned

- How to create, compile, and invoke a LangGraph workflow
- How to use Pydantic models for typed graph state
- How to pass state between multiple nodes
- How to manage chat messages with `add_messages`
- How to use custom reducers to control state updates
- How to connect a local Ollama model to LangGraph
- How to bind tools and route tool results back to the model
- How to persist conversation history with SQLite and thread IDs
- How to pause a graph at a human approval step and resume it with `Command`

## Repository Contents

| File | Topic | What it demonstrates |
| --- | --- | --- |
| `01_basic.py` | Basic graph | I practiced creating Pydantic state, adding a node, and connecting `START -> node -> END`. |
| `02_multinode.py` | Multiple nodes | I practiced passing a random number through multiple nodes and updating the state. |
| `03_reducers.py` | State reducers | I practiced `add_messages`, custom reducers, and Ollama chat invocation. |
| `04_routing.py` | Conditional routing | I practiced classifying support queries with an Ollama model and routing each category to a dedicated node. |
| `05_checkpointer.py` | SQLite persistence | I practiced saving chat messages in `db.sqlitedb3` and restoring them with a thread ID. |
| `06_tools.py` | Tool calling | I practiced binding a calculator and weather tool, then routing tool results back to the model. |
| `07_Human_in_the_loop.py` | Human approval | I practiced pausing an order workflow for approval and resuming it with a `Y` or `N` response. |

## Prerequisites

- Windows 10 or 11
- Python 3.10 or newer
- [Ollama](https://ollama.com/) installed and running locally
- A WeatherAPI key only for `06_tools.py`

## Installation

Clone the repository, open a terminal in the repository directory, and create a
virtual environment:

```powershell
git clone https://github.com/Yashpal911/LangGraph.git
cd LangGraph

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Ollama Setup

Start Ollama and pull a model:

```powershell
ollama pull llama3.2
ollama list
```

You can use another installed Ollama model by changing the `model` value in
`.env`.

## Environment Variables

Create a file named `.env` in the repository root:

```dotenv
model=llama3.2
weather=YOUR_WEATHERAPI_KEY
```

| Variable | Required by | Description |
| --- | --- | --- |
| `model` | `01_basic.py`, `03_reducers.py`, `04_routing.py`, `05_checkpointer.py`, `06_tools.py`, `07_Human_in_the_loop.py` | Name of the Ollama model to use. |
| `weather` | `06_tools.py` | API key used by the WeatherAPI `/current.json` endpoint. |

`.env` is excluded from Git. Never commit API keys or credentials.

## Running the Examples

Activate the virtual environment and run a script:

```powershell
.\.venv\Scripts\Activate.ps1

python 01_basic.py
python 02_multinode.py
python 03_reducers.py
python 04_routing.py
python 05_checkpointer.py
python 06_tools.py
python 07_Human_in_the_loop.py
```

Each script is an independent, terminal-based example and prints its final state
or response.

### Example Results

- `01_basic.py` creates a basic state graph and sets `isPassed` to `True`.
- `02_multinode.py` assigns a random integer from 1 through 10, then labels it
  `"Good"` or `"Needs Improvement"`.
- `03_reducers.py` sends a message to the model and adds a positive/negative
  classification for a random number.
- `04_routing.py` classifies a support query and routes it to a payment,
  refund, status, or fallback response node.
- `05_checkpointer.py` stores conversation history under thread ID `abc123`.
- `06_tools.py` can use the calculator or fetch weather for a requested city.
- `07_Human_in_the_loop.py` collects an item name and price, pauses for approval,
  and routes the order to a success or cancellation state.

## SQLite Conversation Memory

`05_checkpointer.py` uses LangGraph's `SqliteSaver` with
`db.sqlitedb3`.

The checkpointer is created with:

```python
final_graph.invoke(
    {"messages": [{"role": "user", "content": "hello"}]},
    {"configurable": {"thread_id": "abc123"}},
)
```

Using the same `thread_id` on later invocations allows LangGraph to retrieve
the saved state for that conversation. Delete `db.sqlitedb3` only when you
want to remove all local conversation state.

## Human-in-the-Loop Approval

`07_Human_in_the_loop.py` uses an in-memory checkpointer and LangGraph's
`interrupt`/`Command` API to pause after collecting the order details.

The graph invokes the `detail` node with an order dictionary, pauses, and then
waits for an approval response:

```python
result = final_graph.invoke(
    {"item": item, "price": price},
    config,
)

approval = input("Approve this order? (Y/N): ")

result = final_graph.invoke(
    Command(resume=approval),
    config,
)
```

The resumed response is converted to a boolean. A `Y` response routes the order
to `proceed`; all other responses route it to `cancel`. The in-memory
checkpointer keeps the interrupted workflow state while the process is running.

## Key Dependencies

- `langgraph` - graph construction, routing, nodes, edges, and checkpointers
- `langchain` - LangChain abstractions and message handling
- `langchain-ollama` - local chat model integration with Ollama
- `langgraph-checkpoint-sqlite` - SQLite-backed LangGraph state persistence
- `python-dotenv` / `dotenv` - loading environment variables from `.env`
- `pydantic` - typed graph state models
- `requests` - HTTP requests to the weather API

## Notes

- Ollama must be running before executing scripts that use `ChatOllama`.
- `06_tools.py` includes an expression-based calculator. It currently uses
  Python `eval()` for demonstration purposes and should not receive untrusted
  input in a production application.
- `.venv`, `.env`, SQLite databases, cache directories, and IDE settings are
  excluded by `.gitignore`.

## Troubleshooting

### Ollama model not found

Confirm that the model name matches an installed Ollama model:

```powershell
ollama list
ollama pull llama3.2
```

### Missing environment variables

Make sure `.env` is in the repository root and contains the required values.
Check for accidental quotes or leading/trailing whitespace.

### Weather API failure

Verify `weather` in `.env`, confirm the key is active, and ensure the city name
is accepted by WeatherAPI.

### SQLite database errors

Close other processes using `db.sqlitedb3`, then rerun
`05_checkpointer.py`. Remove the database only if you intentionally want to
clear stored conversations.

## Next Practice

- Add an interactive chat loop
- Create safe and custom tools
- Practice streaming responses
- Add persistent human approvals with a database-backed checkpointer
- Practice retries and error handling
