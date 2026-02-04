# Architecture Overview

## Module Structure

```
agent/
├── coding_agent.py          # Main agent loop
│   └── coding_agent()       # Orchestrates OpenAI API + tool execution
│
├── tools.py                 # Tool registry and dispatcher
│   ├── tools                # Dict: {"execute_code": execute_code}
│   ├── tools_schemas        # List of OpenAI function schemas
│   └── execute_tool()       # Generic tool dispatcher
│
└── execute_code_tool.py     # Execute code tool implementation
    ├── execute_code()       # Runs Python in E2B sandbox
    └── execute_code_schema  # OpenAI function schema
```

## System Flow

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                              │
│               Entry point for the agent                     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              agent/coding_agent.py                          │
│                                                             │
│  coding_agent(client, query, system, tools,                │
│               tools_schemas, sbx, ...)                      │
│                                                             │
│  • Sends query to OpenAI Responses API                     │
│  • Processes tool calls from the model                     │
│  • Executes code in E2B sandbox via execute_tool           │
│  • Collects results and images                             │
│                                                             │
│  Returns: (messages, metadata)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  agent/tools.py                             │
│              (Tool Registry & Dispatcher)                   │
│                                                             │
│  tools = {"execute_code": execute_code}                     │
│  tools_schemas = [execute_code_schema]                      │
│                                                             │
│  execute_tool(name, args, tools, **kwargs)                 │
│    → Looks up tool by name                                 │
│    → Parses JSON arguments                                 │
│    → Calls the appropriate tool function                   │
│    → Returns unified result                                 │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│            agent/execute_code_tool.py                       │
│              (Execute Code Implementation)                  │
│                                                             │
│  execute_code(code, sbx)                                    │
│    → Runs code in E2B sandbox                              │
│    → Captures stdout, plots, errors                        │
│    → Extracts PNG images from matplotlib plots             │
│    → Returns unified dict:                                  │
│       {                                                     │
│         "results": [...],    # stdout/outputs              │
│         "errors": [...],     # error messages              │
│         "metadata": {        # images, etc.                │
│           "images": [...]    # Base64 PNG data             │
│         }                                                   │
│       }                                                     │
│                                                             │
│  execute_code_schema                                        │
│    → OpenAI function schema definition                     │
└─────────────────────────────────────────────────────────────┘
```

## Execution Flow

```
1. User Query
   ↓
2. OpenAI Responses API
   ↓ (decides to call execute_code)
3. E2B Sandbox Execution
   ↓ (runs Python code)
4. Results Collection
   ↓ (stdout, plots as PNG)
5. Response to User
   ↓
6. Save plots to output/
```

## Return Structure

All tool executions return a unified dict:

```python
{
    "results": ["output"],    # Execution outputs
    "errors": [],             # Error messages (if any)
    "metadata": {             # Additional info
        "images": [...]       # Base64 PNG plots
    }
}
```

## Key Features

✅ **E2B Sandbox Only** - Secure, isolated code execution  
✅ **Plot Support** - Automatic capture of matplotlib/seaborn plots  
✅ **Unified Structure** - Consistent return format  
✅ **Error Handling** - Graceful error capture and reporting
