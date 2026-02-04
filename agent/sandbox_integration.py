from IPython.display import display, Image
import base64
from e2b_code_interpreter import Sandbox
from openai import OpenAI
import json

def execute_code(code: str, sbx: Sandbox):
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

execute_code_schema = {
    "type": "function",
    "name": "execute_code",
    "description": "Execute Python code and return the result or error",
    "parameters": {
        "type": "object",
        "properties": {
            "code": {"type": "string", "description": "Python code to execute as a string"}
        },
        "required": ["code"],
        "additionalProperties": False
    }
}

tools = {"execute_code": execute_code}

def execute_tool(name: str, args: str, tools: dict, **kwargs):
    try:
        parsed_args = json.loads(args)
        if name not in tools:
            return {"error": f"Tool {name} not found."}, {}
        return tools[name](**parsed_args, **kwargs)
    except json.JSONDecodeError as e:
        return {"error": f"JSONDecodeError: {str(e)}"}, {}
    except KeyError as e:
        return {"error": f"Missing argument: {str(e)}"}, {}
    except Exception as e:
        return {"error": str(e)}, {}

def coding_agent(client: OpenAI, sbx: Sandbox, query: str, system: str, tools: dict, tools_schemas: list, messages: list = None, max_steps: int = 5):
    if messages is None:
        messages = []
    messages.append({"role": "user", "content": query})
    steps = 0
    metadata = {}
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
                name, args, call_id = part.name, part.arguments, part.call_id
                result, meta = execute_tool(name, args, tools, sbx=sbx)
                if meta:
                    metadata.update(meta)
                messages.append({"type": "function_call_output", "call_id": call_id, "output": json.dumps(result)})
        if not has_function_call:
            break
        steps += 1
    return messages, metadata