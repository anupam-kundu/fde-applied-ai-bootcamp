import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

# 1. Define the Python tool with clear type hints and docstring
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

# 2. Create a chat session with the tool attached
chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        tools=[get_order_status],
        temperature=0,
    ),
)

# 3. Send a message—the chat object handles the automatic function call cleanly
response = chat.send_message(
    "Hi, I ordered a laptop under ID ord-101. Where is my package and when will it arrive?"
)
print("Turn 1 AI Response:\n", response.text)

# 4. Bonus: Ask a follow-up question in the same chat session!
followup = chat.send_message("What about order ORD-102?")
print("\nTurn 2 AI Response:\n", followup.text)
