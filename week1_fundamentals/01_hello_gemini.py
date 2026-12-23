import os
from dotenv import load_dotenv
from google import genai

# Load GEMINI_API_KEY from the .env file
load_dotenv()

# The SDK automatically reads GEMINI_API_KEY from your environment
client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain what a Forward Deployed Engineer does in two simple sentences.",
)

print(response.text)
