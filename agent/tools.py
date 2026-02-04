import warnings
warnings.filterwarnings('ignore')
import sys
from io import StringIO
import json
from typing import Callable
from openai import OpenAI

client = OpenAI()

def execute_code(code: str) -> dict:
    execution = {"results": [], "errors": []}
    old_stdout = sys.stdout
    try:
        sys.stdout = StringIO()
        exec(code)
        result = sys.stdout.getvalue()
        execution["results"] = [result]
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

tools = {
    "execute_code": execute_code
}

def execute_tool(name: str, args: str, tools: dict):
    execution = {"results": [], "errors": []}
    try:
        parsed_args = json.loads(args)
        if name not in tools:
            execution["errors"] = [f"Tool {name} not found"]
        else:
            execution = tools[name](**parsed_args)
    except json.JSONDecodeError as e:
        execution["errors"] = [f"JSONDecodeError: {str(e)}"]
    except KeyError as e:
        execution["errors"] = [f"Missing argument: {str(e)}"]
    except Exception as e:
        execution["errors"] = [str(e)]
    return execution