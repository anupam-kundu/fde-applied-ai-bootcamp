import os
from typing import Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client()

# 1. Define the exact JSON structure we want back
class SupportTicket(BaseModel):
    customer_name: str = Field(description="Full name of the customer, or 'Unknown' if missing")
    urgency: Literal["low", "medium", "high"] = Field(description="Urgency level based on business impact")
    requires_refund: bool = Field(description="True if the customer is explicitly asking for money back")
    summary: str = Field(description="One-sentence technical summary of the issue")

# 2. Messy unstructured enterprise input
raw_email = """
Hi team, this is Priya Nair from FinEdge Corp. Our production payment webhook 
started returning 500 errors 20 minutes ago and our customers cannot check out! 
We don't need a refund yet, just fix this immediately before our CEO escalates.
"""

# 3. Call Gemini and enforce the Pydantic schema
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"Extract support ticket details from this email:\n{raw_email}",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=SupportTicket,
    ),
)

# 4. Print raw JSON string AND parse it directly into a Python object
print("Raw JSON from Gemini:\n", response.text)

ticket: SupportTicket = response.parsed
print("\nAccessed as a Python object:")
print(f"Customer: {ticket.customer_name} | Urgency: {ticket.urgency} | Refund: {ticket.requires_refund}")
