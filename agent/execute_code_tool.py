from e2b_code_interpreter import Sandbox


def execute_code(code: str, sbx: Sandbox):
    """Execute Python code in an E2B sandbox.

    Args:
        code: Python code to execute as a string
        sbx: E2B Sandbox instance for code execution

    Returns:
        dict with keys:
            - "results": list of execution results
            - "errors": list of errors (if any)
            - "metadata": dict with additional info (e.g., "images" for plots)
    """
    result = {"results": [], "errors": [], "metadata": {}}

    # Sandbox execution
    execution = sbx.run_code(code)

    if execution.results:
        for exec_result in execution.results:
            if exec_result.png:
                result["metadata"].setdefault("images", []).append(exec_result.png)
                exec_result.png = None

    if execution.error:
        error_msg = execution.error.name if hasattr(execution.error, 'name') else str(execution.error)
        result["errors"].append(error_msg)

    # Convert execution to dict and merge results
    exec_dict = execution.to_json()
    if isinstance(exec_dict, dict):
        result["results"] = exec_dict.get("results", [])
        if not result["errors"] and exec_dict.get("error"):
            result["errors"].append(str(exec_dict["error"]))

    return result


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
