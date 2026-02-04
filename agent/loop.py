import json
from openai import OpenAI
from .tools import execute_tool

def coding_agent(client: OpenAI, query: str, system: str, tools: dict, tools_schemas: list, messages: list = None, max_steps: int = 5):
    if messages is None:
        messages = []

    messages.append({"role": "user", "content": query})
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
                result = execute_tool(part.name, part.arguments, tools)
                messages.append({
                    "type": "function_call_output",
                    "call_id": part.call_id,
                    "output": json.dumps(result)
                })
        if not has_function_call:
            break
        steps += 1

    return messages