import base64
from IPython.display import Image, display
from openai import OpenAI
from e2b_code_interpreter import Sandbox
from agent.sandbox_integration import coding_agent_sandbox, execute_code
from agent.tools import execute_code_schema
from dotenv import load_dotenv
import os

load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")
e2b_api_key = os.getenv("E2B_API_KEY")

def main():
    client = OpenAI(api_key=openai_api_key)
    sbx = Sandbox.create(api_key=e2b_api_key, timeout=3600)
    system = "You are a data analysis agent. Use execute_code to run code in the sandbox and generate plots."
    query = "Generate 50 random numbers and plot a histogram."

    messages, metadata = coding_agent_sandbox(
        client=client,
        sbx=sbx,
        query=query,
        system=system,
        tools={"execute_code": execute_code},
        tools_schemas=[execute_code_schema]
    )

    if "images" in metadata:
        for png_data in metadata["images"]:
            display(Image(data=base64.b64decode(png_data)))

if __name__ == "__main__":
    main()