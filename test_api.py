import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Read API key
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("❌ OPENAI_API_KEY not found in .env")

print("✅ API Key Loaded Successfully")

# Initialize OpenAI client
client = OpenAI(api_key=api_key)

try:
    # Simple API request to verify connectivity
    response = client.models.list()

    print("✅ Connected to OpenAI Successfully!")
    print("\nAvailable Models (First 10):")

    for model in response.data[:10]:
        print(f"- {model.id}")

except Exception as e:
    print("❌ Failed to connect to OpenAI")
    print(e)
