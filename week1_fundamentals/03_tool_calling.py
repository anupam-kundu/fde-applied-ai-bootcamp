import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

# 1. Define a regular Python function (simulating an enterprise database lookup)
# Notice the type hints and clear docstring—Gemini reads these to know WHEN and HOW to use the tool!
def get_order_status(order_id: str) -> dict:
    """Look up the current shipping and payment status of a customer order by its order ID.

    Args:
        order_id: The unique order identifier (e.g., ORD-101).
    """
    fake_database = {
        "ORD-101": {"status": "Shipped", "carrier": "BlueDart", "eta": "2026-12-25"},
        "ORD-102": {"status": "Payment Failed", "carrier": None, "eta": None},
    }
    return fake_database.get(order_id.upper(), {"error": "Order ID not found"})

# 2. Pass the Python function into the tools list
# The Google GenAI SDK automatically handles the tool-call loop for Python functions!
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Hi, I ordered a laptop under ID ord-101. Where is my package and when will it arrive?",
    config=types.GenerateContentConfig(
        tools=[get_order_status],
        temperature=0,  # Keep deterministic for enterprise tool use
    ),
)

print("Final AI Response:\n", response.text)
