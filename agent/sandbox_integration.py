from IPython.display import Image, display
import base64
import json
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from .tools import execute_tool


def execute_code(code: str, sbx: Sandbox):
    """Run code inside an E2B sandbox and collect results."""
    execution = sbx.run_code(code)
    metadata = {}
    if execution.results:
        for result in execution.results:
            if result.png:
                metadata.setdefault("images", []).append(result.png)
                result.png = None
    if execution.error:
        metadata["error"] = execution.error
    return execution.to_json(), metadata


def execute_tool_sbx(name: str, args: str, tools: dict, **kwargs):
    try:
        parsed_args = json.loads(args)
        if name not in tools:
            return {"error": f"Tool {name} not found."}, {}
        return tools[name](**parsed_args, **kwargs)
    except Exception as e:
        return {"error": str(e)}, {}


def coding_agent_sandbox(client: OpenAI, sbx: Sandbox, query: str, system: str, tools: dict, tools_schemas: list, max_steps: int = 5):
    messages = [{"role": "user", "content": query}]
    metadata = {}
    steps = 0

    while steps < max_steps:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[{"role": "developer", "content": system}, *messages],
            tools=tools_schemas
        )
        has_function_call = False

        for part in response.output:
            messages.append(part.to_dict())
            if part.type == "message":
                print(part.content)
            elif part.type == "function_call":
                has_function_call = True
                result, meta = execute_tool_sbx(part.name, part.arguments, tools, sbx=sbx)
                metadata.update(meta)
                messages.append({
                    "type": "function_call_output",
                    "call_id": part.call_id,
                    "output": json.dumps(result)
                })
        if not has_function_call:
            break
        steps += 1
    return messages, metadata