# Data Analyzer Agent

This project implements a simple data-analysis agent that uses OpenAI's Responses API
with tools to execute Python code either locally or inside an E2B sandbox.

## Setup

1. (Optional) Create and activate a virtual environment:

```bash
cd data-analyzer-agent
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment variables in a `.env` file in the project root:

```bash
cd data-analyzer-agent
cat > .env << 'EOF'
OPENAI_API_KEY=your-openai-api-key
E2B_API_KEY=your-e2b-api-key   # only needed for sandbox mode
EOF
```

The application uses `python-dotenv` to load variables from `.env`, and Docker
Compose is also configured to read from the same file.

## Running the agent

### Local (host) run

Run the sandbox (E2B) data analyzer from your host Python environment:

```bash
cd data-analyzer-agent
python3 main.py
```

### Docker Compose run (CLI-style)

You can run the agent inside a Docker container using Docker Compose without
building a custom image. The service uses the official `python:3.11-slim`
image and mounts the current project as a volume.

Ensure your `.env` file is present in the project root.

#### Install dependencies (first time or when requirements change)

Install dependencies in the container. The installed packages and pip cache are
stored in Docker volumes for persistence across container runs:

```bash
docker compose run --rm data-analyzer pip install -r requirements.txt
```

**Note:** Two Docker volumes are used for persistence:
- `pip-cache`: Stores pip's download cache for faster installations
- `python-packages`: Stores the installed Python packages so you don't need to reinstall them every time

To clean up these volumes (e.g., to force a fresh install), run:

```bash
docker volume rm data-analyzer-agent_pip-cache data-analyzer-agent_python-packages
```

#### Run the agent

After dependencies are installed, run the main script:

```bash
docker compose run --rm data-analyzer
```

This will execute `python main.py` inside the container.

#### Run a different script

You can override the command to run a different script, for example:

```bash
# Run the local test harness instead of main.py
docker compose run --rm data-analyzer python test_local_agent.py
```


### Local tool-calling loop (no sandbox)

You can also use the generic local tool-calling loop defined in `agent/loop.py`
by importing `coding_agent` into a separate script or a notebook and providing
an OpenAI-compatible client (with a `.create()` method) and the appropriate
`tools` and `tools_schemas`.

Example (pseudo-code):

```python
from agent.loop import coding_agent
from agent.tools import execute_code, execute_code_schema

# `client` must expose a `.create()` method compatible with
# `openai.responses.create(...)` signature.
client = ...

messages = coding_agent(
    client=client,
    query="Generate 10 random numbers and print their average.",
    system="You are a helpful data analysis assistant.",
    tools={"execute_code": execute_code},
    tools_schemas=[execute_code_schema],
)

print(messages)
```

## Notes

- The tool-calling loop is designed to be generic: you can register additional
  tools in `agent/tools.py` and include them in `tools` and `tools_schemas`.
- The sandbox integration (`agent/sandbox_integration.py`) collects generated
  plots as base64 PNG data and exposes them in the returned `metadata`.
