"""Comprehensive tests for the data analyzer agent."""

import sys
import os
# Add parent directory to path so we can import agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from agent.coding_agent import coding_agent
from agent.execute_code_tool import execute_code, execute_code_schema
from agent.tools import tools, execute_tool
from dotenv import load_dotenv


# Global sandbox instance to reuse across tests
_test_sandbox = None


def get_test_sandbox():
    """Get or create a shared test sandbox"""
    global _test_sandbox
    if _test_sandbox is None:
        load_dotenv()
        _test_sandbox = Sandbox.create(timeout=600)
    return _test_sandbox


def cleanup_sandbox():
    """Cleanup the test sandbox"""
    global _test_sandbox
    if _test_sandbox is not None:
        try:
            _test_sandbox.kill()
        except:
            pass
        _test_sandbox = None


# ============================================================================
# Unit Tests for execute_code_tool
# ============================================================================

def test_execute_code_success():
    """Test execute_code with successful execution"""
    print("\n" + "=" * 60)
    print("TEST: execute_code - Success Case")
    print("=" * 60)

    sbx = get_test_sandbox()
    result = execute_code("print('Hello, World!')", sbx)

    print(f"Result structure: {list(result.keys())}")
    print(f"Has results: {len(result['results']) > 0}")
    print(f"Has errors: {len(result['errors']) == 0}")
    print(f"Metadata: {result['metadata']}")

    assert "results" in result
    assert "errors" in result
    assert "metadata" in result
    assert len(result["errors"]) == 0

    print("✓ Test passed!")


def test_execute_code_with_error():
    """Test execute_code with code that raises an error"""
    print("\n" + "=" * 60)
    print("TEST: execute_code - Error Handling")
    print("=" * 60)

    sbx = get_test_sandbox()
    result = execute_code("raise ValueError('Test error')", sbx)

    print(f"Errors: {result['errors']}")
    print(f"Has errors: {len(result['errors']) > 0}")
    print(f"Metadata: {result['metadata']}")

    assert len(result["errors"]) > 0
    assert "ValueError" in str(result["errors"][0])

    print("✓ Test passed!")


def test_execute_code_with_plot():
    """Test execute_code with matplotlib plot generation"""
    print("\n" + "=" * 60)
    print("TEST: execute_code - Plot Generation")
    print("=" * 60)

    sbx = get_test_sandbox()
    code = """
import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)
y = np.sin(x)

plt.figure(figsize=(8, 6))
plt.plot(x, y)
plt.title('Sine Wave')
plt.xlabel('x')
plt.ylabel('sin(x)')
plt.grid(True)
plt.show()
"""

    result = execute_code(code, sbx)

    print(f"Has images: {'images' in result['metadata']}")
    if 'images' in result['metadata']:
        print(f"Number of images: {len(result['metadata']['images'])}")
        print(f"Image data length: {len(result['metadata']['images'][0])} chars")

    assert "images" in result["metadata"]
    assert len(result["metadata"]["images"]) > 0

    print("✓ Test passed!")


# ============================================================================
# Unit Tests for execute_tool
# ============================================================================

def test_execute_tool_success():
    """Test execute_tool wrapper function"""
    print("\n" + "=" * 60)
    print("TEST: execute_tool - Success Case")
    print("=" * 60)

    sbx = get_test_sandbox()
    args = json.dumps({"code": "result = 5 + 3\nprint(result)"})
    result = execute_tool("execute_code", args, tools, sbx=sbx)

    print(f"Result structure: {list(result.keys())}")
    print(f"Has errors: {len(result['errors']) == 0}")

    assert "results" in result
    assert "errors" in result
    assert "metadata" in result

    print("✓ Test passed!")


def test_execute_tool_invalid_tool():
    """Test execute_tool with invalid tool name"""
    print("\n" + "=" * 60)
    print("TEST: execute_tool - Invalid Tool Name")
    print("=" * 60)

    sbx = get_test_sandbox()
    args = json.dumps({"code": "print('test')"})
    result = execute_tool("invalid_tool_name", args, tools, sbx=sbx)

    print(f"Errors: {result['errors']}")
    print(f"Has error about tool not found: {'not found' in str(result['errors'])}")

    assert len(result["errors"]) > 0
    assert "not found" in result["errors"][0].lower()

    print("✓ Test passed!")


def test_execute_tool_invalid_json():
    """Test execute_tool with invalid JSON arguments"""
    print("\n" + "=" * 60)
    print("TEST: execute_tool - Invalid JSON")
    print("=" * 60)

    sbx = get_test_sandbox()
    result = execute_tool("execute_code", "not valid json", tools, sbx=sbx)

    print(f"Errors: {result['errors']}")
    print(f"Has JSON error: {'JSONDecodeError' in str(result['errors'])}")

    assert len(result["errors"]) > 0
    assert "JSONDecodeError" in result["errors"][0]

    print("✓ Test passed!")


# ============================================================================
# Integration Tests for coding_agent
# ============================================================================

def test_coding_agent_basic():
    """Test coding_agent with basic execution"""
    print("\n" + "=" * 60)
    print("TEST: coding_agent - Basic Execution")
    print("=" * 60)

    load_dotenv()
    client = OpenAI()
    sbx = get_test_sandbox()

    system = "You are a data analysis agent. Use execute_code to perform calculations."
    query = "Calculate the sum of numbers from 1 to 10 using Python. Use execute_code."

    messages, metadata = coding_agent(
        client=client,
        query=query,
        system=system,
        tools=tools,
        tools_schemas=[execute_code_schema],
        sbx=sbx,
        max_steps=3
    )

    print(f"Messages count: {len(messages)}")
    print(f"Metadata: {metadata}")
    print(f"Agent completed successfully: {len(messages) > 0}")

    assert len(messages) > 0
    assert isinstance(metadata, dict)

    print("✓ Test passed!")


def test_coding_agent_with_plot():
    """Test coding_agent with plot generation"""
    print("\n" + "=" * 60)
    print("TEST: coding_agent - Plot Generation")
    print("=" * 60)

    load_dotenv()
    client = OpenAI()
    sbx = get_test_sandbox()

    system = "You are a data analysis agent. Use execute_code to create visualizations."
    query = "Generate 20 random numbers and create a histogram plot. Use execute_code."

    messages, metadata = coding_agent(
        client=client,
        query=query,
        system=system,
        tools=tools,
        tools_schemas=[execute_code_schema],
        sbx=sbx,
        max_steps=3
    )

    print(f"Messages count: {len(messages)}")
    print(f"Images generated: {len(metadata.get('images', []))}")
    print(f"Has images: {'images' in metadata}")

    assert len(messages) > 0
    # Note: This might not always generate images depending on model behavior
    # assert "images" in metadata

    print("✓ Test passed!")


def test_coding_agent_data_analysis():
    """Test coding_agent with data analysis task"""
    print("\n" + "=" * 60)
    print("TEST: coding_agent - Data Analysis")
    print("=" * 60)

    load_dotenv()
    client = OpenAI()
    sbx = get_test_sandbox()

    system = "You are a data analysis expert. Use execute_code for analysis."
    query = "Create a list of 50 random numbers, calculate their mean and standard deviation, and print the results."

    messages, metadata = coding_agent(
        client=client,
        query=query,
        system=system,
        tools=tools,
        tools_schemas=[execute_code_schema],
        sbx=sbx,
        max_steps=5
    )

    print(f"Messages count: {len(messages)}")
    print(f"Metadata: {metadata}")
    print(f"Analysis completed: {len(messages) > 0}")

    assert len(messages) > 0

    print("✓ Test passed!")


# ============================================================================
# Schema Validation Tests
# ============================================================================

def test_execute_code_schema():
    """Test that execute_code_schema is properly structured"""
    print("\n" + "=" * 60)
    print("TEST: Schema Validation")
    print("=" * 60)

    print(f"Schema name: {execute_code_schema['name']}")
    print(f"Schema type: {execute_code_schema['type']}")
    print(f"Has parameters: {'parameters' in execute_code_schema}")

    assert execute_code_schema["name"] == "execute_code"
    assert execute_code_schema["type"] == "function"
    assert "parameters" in execute_code_schema
    assert "code" in execute_code_schema["parameters"]["properties"]
    assert "code" in execute_code_schema["parameters"]["required"]

    print("✓ Test passed!")


def test_tools_registry():
    """Test that tools are properly registered"""
    print("\n" + "=" * 60)
    print("TEST: Tools Registry")
    print("=" * 60)

    print(f"Registered tools: {list(tools.keys())}")
    print(f"execute_code registered: {'execute_code' in tools}")
    print(f"execute_code callable: {callable(tools['execute_code'])}")

    assert "execute_code" in tools
    assert callable(tools["execute_code"])

    print("✓ Test passed!")


# ============================================================================
# Main Test Runner
# ============================================================================

def run_all_tests():
    """Run all tests in sequence"""
    print("\n" + "=" * 70)
    print(" " * 20 + "RUNNING ALL TESTS")
    print("=" * 70)
    print("\nInitializing shared E2B sandbox...")

    # Initialize sandbox once for all tests
    get_test_sandbox()
    print("✓ Sandbox ready\n")

    tests = [
        # Schema and Registry Tests
        ("Schema Validation", test_execute_code_schema),
        ("Tools Registry", test_tools_registry),

        # Unit Tests - execute_code
        ("execute_code Success", test_execute_code_success),
        ("execute_code Error Handling", test_execute_code_with_error),
        ("execute_code Plot Generation", test_execute_code_with_plot),

        # Unit Tests - execute_tool
        ("execute_tool Success", test_execute_tool_success),
        ("execute_tool Invalid Tool", test_execute_tool_invalid_tool),
        ("execute_tool Invalid JSON", test_execute_tool_invalid_json),

        # Integration Tests - coding_agent
        ("coding_agent Basic", test_coding_agent_basic),
        ("coding_agent Plot Generation", test_coding_agent_with_plot),
        ("coding_agent Data Analysis", test_coding_agent_data_analysis),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            test_func()
            passed += 1
        except AssertionError as e:
            print(f"\n✗ Test failed: {name}")
            print(f"  Error: {e}")
            failed += 1
        except Exception as e:
            print(f"\n✗ Test error: {name}")
            print(f"  Exception: {e}")
            failed += 1

    # Cleanup sandbox
    print("\n" + "=" * 70)
    print("Cleaning up sandbox...")
    cleanup_sandbox()
    print("✓ Cleanup complete")

    print("\n" + "=" * 70)
    print(f"TEST RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 70)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

