import base64
import os
import random
import string
from datetime import datetime

from e2b_code_interpreter import Sandbox
from openai import OpenAI
from agent.coding_agent import coding_agent
from agent.execute_code_tool import execute_code
from agent.tools import tools, tools_schemas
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
    query = "Generate 20 random numbers and plot histogram"

    print(f"\nRunning query: {query}\n")
    messages, metadata = coding_agent(
        client=client,
        query=query,
        system=system,
        tools=tools,
        tools_schemas=tools_schemas,
        sbx=sbx
    )

    print(f"\n{'='*60}")
    print(f"Agent completed. Total messages: {len(messages)}")
    print(f"Metadata keys: {list(metadata.keys())}")
    print(f"{'='*60}\n")

    # Save images to disk
    if "images" in metadata:
        os.makedirs("output", exist_ok=True)
        print(f"Saving {len(metadata['images'])} image(s)...")

        # Generate random suffix: timestamp + random string
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
        suffix = f"{timestamp}_{random_suffix}"

        for idx, png_data in enumerate(metadata["images"], start=1):
            out_path = os.path.join("output", f"plot_{idx}_{suffix}.png")
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(png_data))
            print(f"  ✓ Saved plot to {out_path}")


if __name__ == "__main__":
    main()