import base64
import os

from e2b_code_interpreter import Sandbox
from agent.sandbox_integration import coding_agent_sandbox, execute_code
from agent.tools import execute_code_schema
from dotenv import load_dotenv


def main():
    load_dotenv()

    openai_api_key = os.getenv("OPENAI_API_KEY")
    e2b_api_key = os.getenv("E2B_API_KEY")

    if not openai_api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    if not e2b_api_key:
        raise RuntimeError("E2B_API_KEY is not set")

    client = OpenAI()
    sbx = Sandbox.create(timeout=3600)
    system = "You are a data analysis agent. Use execute_code to perform analyses and generate plots."
    query = "Generate 50 random numbers and plot histogram"
    messages, metadata = coding_agent(client, sbx, query, system, tools, [execute_code_schema])

    if "images" in metadata:
        for png_data in metadata["images"]:
            display(Image(data=base64.b64decode(png_data)))


if __name__ == "__main__":
    main()