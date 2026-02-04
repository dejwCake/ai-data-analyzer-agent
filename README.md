# Data Analyzer Agent

This project implements a data-analysis agent that uses OpenAI's Responses API
to execute Python code in an E2B sandbox environment. The agent can generate plots 
and perform data analysis securely.

## Setup

Configure environment variables in a `.env` file in the project root:

```bash
cat > .env << 'EOF'
OPENAI_API_KEY=your-openai-api-key
E2B_API_KEY=your-e2b-api-key
EOF
```

Both API keys are required.

## Running the Agent

### Install Dependencies

First time setup - install dependencies in the Docker container:

```bash
docker compose run --rm data-analyzer pip install -r requirements.txt
```

**Note:** Dependencies are stored in Docker volumes for persistence:
- `pip-cache`: Pip download cache
- `python-packages`: Installed packages

To force a fresh install:

```bash
docker volume rm data-analyzer-agent_pip-cache data-analyzer-agent_python-packages
```

### Run the Agent

```bash
docker compose run --rm data-analyzer
```

---

## Running Tests

Run all tests using Docker:

```bash
docker compose run --rm data-analyzer python tests/test_unified_agent.py
```


---

## Project Structure

```
data-analyzer-agent/
├── agent/                      # Core agent implementation
│   ├── __init__.py
│   ├── coding_agent.py         # Main agent loop
│   ├── execute_code_tool.py    # Execute code tool implementation
│   └── tools.py                # Tool registry and execution logic
├── docs/                       # Documentation
│   ├── ARCHITECTURE.md         # Architecture overview
│   └── CHANGELOG.md            # Recent changes
├── output/                     # Generated plots (auto-created)
├── tests/                      # Test files
│   ├── __init__.py
│   └── test_unified_agent.py   # Tests for sandbox agent
├── docker-compose.yml          # Docker configuration
├── main.py                     # Entry point for sandbox execution
├── README.md                   # This file
└── requirements.txt            # Python dependencies
```

---

## Architecture

### Coding Agent with E2B Sandbox

The `coding_agent` function executes Python code in a secure E2B sandbox environment.

**Features:**
- Secure isolated code execution
- Automatic plot generation and capture
- Data analysis libraries (numpy, pandas, matplotlib)
- Structured results with images

**Example:**

```python
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from agent.coding_agent import coding_agent
from agent.execute_code_tool import execute_code_schema
from agent.tools import tools

client = OpenAI()
sbx = Sandbox.create()

messages, metadata = coding_agent(
    client=client,
    query="Generate a histogram of 20 random numbers",
    system="You are a data analyst.",
    tools=tools,
    tools_schemas=[execute_code_schema],
    sbx=sbx
)

# Access generated plots
if "images" in metadata:
    print(f"Generated {len(metadata['images'])} plot(s)")
```

---## Notes

- E2B sandbox required for all code execution
- Secure isolated cloud environment
- Plots automatically captured as base64-encoded PNG images
- Add new tools by creating files like `agent/new_tool.py` and registering in `agent/tools.py`

---## Additional Documentation

For more detailed information, see the documentation in the `docs/` directory:

- **[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System architecture and data flow
- **[docs/CHANGELOG.md](docs/CHANGELOG.md)** - Recent changes and migration guide

