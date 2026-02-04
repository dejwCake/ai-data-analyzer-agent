from IPython.display import display, Image
import base64
from e2b_code_interpreter import Sandbox
from openai import OpenAI
import json
from .tools import execute_tool

def coding_agent(client: OpenAI, query: str, system: str, tools: dict, tools_schemas: list, sbx: Sandbox, messages: list = None, max_steps: int = 5):
    """Coding agent that executes code in E2B sandbox.

    Args:
        client: OpenAI client instance
        query: User query/task to execute
        system: System prompt
        tools: Dictionary of available tools
        tools_schemas: List of tool schemas for the API
        sbx: E2B Sandbox instance for code execution (required)
        messages: Optional list of existing messages to continue from
        max_steps: Maximum number of agent loop iterations

    Returns:
        tuple of (messages_list, metadata_dict)
    """
    if messages is None:
        messages = []

    messages.append({"role": "user", "content": query})
    steps = 0
    metadata = {}

    while steps < max_steps:
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {"role": "developer", "content": system},
                *messages
            ],
            tools=tools_schemas
        )
        has_function_call = False

        for part in response.output:
            messages.append(part.to_dict())

            if part.type == "message":
                print(part.content)

            elif part.type == "function_call":
                has_function_call = True
                name = part.name
                args = part.arguments
                call_id = part.call_id

                # Pass sandbox to execute_tool
                result = execute_tool(name, args, tools, sbx=sbx)

                # Extract and accumulate metadata from result
                if "metadata" in result and result["metadata"]:
                    metadata.update(result["metadata"])

                messages.append({
                    "type": "function_call_output",
                    "call_id": call_id,
                    "output": json.dumps(result)
                })

        if not has_function_call:
            break

        steps += 1

    return messages, metadata

