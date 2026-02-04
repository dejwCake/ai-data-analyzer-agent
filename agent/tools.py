import warnings
warnings.filterwarnings('ignore')
import json
from typing import Callable, Optional
from openai import OpenAI

from .execute_code_tool import execute_code, execute_code_schema


tools = {
    "execute_code": execute_code
}

tools_schemas = [execute_code_schema]


def execute_tool(name: str, args: str, tools: dict, **kwargs):
    """Execute a tool and return a unified result dict.

    Args:
        name: Tool name to execute
        args: JSON string of arguments
        tools: Dictionary of available tools
        **kwargs: Additional arguments to pass to the tool (e.g., sbx for sandbox)

    Returns:
        dict with keys:
            - "results": list of execution results
            - "errors": list of errors (if any)
            - "metadata": dict with additional info (e.g., images)
    """
    result = {"results": [], "errors": [], "metadata": {}}

    try:
        parsed_args = json.loads(args) if isinstance(args, str) else args
        if name not in tools:
            result["errors"] = [f"Tool {name} not found"]
        else:
            result = tools[name](**parsed_args, **kwargs)
            # Ensure result has the expected structure
            if not isinstance(result, dict):
                result = {"results": [result], "errors": [], "metadata": {}}
            elif "metadata" not in result:
                result["metadata"] = {}
            elif "results" not in result:
                result["results"] = []
            elif "errors" not in result:
                result["errors"] = []
    except json.JSONDecodeError as e:
        result["errors"] = [f"JSONDecodeError: {str(e)}"]
    except KeyError as e:
        result["errors"] = [f"Missing argument: {str(e)}"]
    except Exception as e:
        result["errors"] = [str(e)]

    return result