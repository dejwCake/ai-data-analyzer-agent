import warnings
warnings.filterwarnings("ignore")

import sys
from io import StringIO
import json
from typing import Callable
from openai import OpenAI

client = OpenAI()

def execute_code(code: str) -> dict:
    """Execute Python code locally and capture stdout."""
    execution = {"results": [], "errors": []}
    old_stdout = sys.stdout
    try:
        sys.stdout = StringIO()
        exec(code)
        execution["results"] = [sys.stdout.getvalue()]
    except Exception as e:
        execution["errors"] = [str(e)]
    finally:
        sys.stdout = old_stdout
    return execution


execute_code_schema = {
    "type": "function",
    "name": "execute_code",
    "description": "Execute Python code and return the result or error",
    "parameters": {
        "type": "object",
        "properties": {
            "code": {
                "type": "string",
                "description": "Python code to execute as a string"
            }
        },
        "required": ["code"],
        "additionalProperties": False
    }
}

tools = {"execute_code": execute_code}


def execute_tool(name: str, args: str, tools: dict):
    """Dispatch function call execution."""
    try:
        parsed_args = json.loads(args)
        if name not in tools:
            return {"error": f"Tool {name} not found."}
        return tools[name](**parsed_args)
    except json.JSONDecodeError as e:
        return {"error": f"JSONDecodeError: {str(e)}"}
    except Exception as e:
        return {"error": str(e)}