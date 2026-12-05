
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load environment configuration
load_dotenv(Path(__file__).resolve().parent / ".env")

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

if not api_key:
    raise ValueError("OPENAI_API_KEY is missing.")

# Initialize OpenAI client
client = OpenAI(
    api_key=api_key,
    timeout=30.0,
    max_retries=1
)

print("Connecting to OpenAI API...")
print(f"Model: {model}")

try:
    response = client.responses.create(
        model=model,
        input=(
            "You are OpsPilot AI, a production "
            "support investigation assistant. "
            "Introduce yourself in two sentences."
        ),
        max_output_tokens=150,
        store=False
    )

    print("\n--- AI Response ---")
    print(response.output_text)

    print("\nOpenAI API connection successful.")

    if response.usage:
        print("\n--- Token Usage ---")
        print(f"Input tokens: {response.usage.input_tokens}")
        print(f"Output tokens: {response.usage.output_tokens}")
        print(f"Total tokens: {response.usage.total_tokens}")

except Exception as error:
    print(f"\nAPI test failed: {type(error).__name__}")
    print(error)
