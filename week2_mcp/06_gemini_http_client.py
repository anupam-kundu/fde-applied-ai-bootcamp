import asyncio
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"
MODEL_ID = "gemini-3.5-flash-lite"


async def run_http_mcp_agent(user_query: str) -> None:
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("Missing GEMINI_API_KEY. Please add it to your .env file.")

    gemini_client = genai.Client()

    print(f"Connecting to remote MCP server at {MCP_SERVER_URL}...")

    # MCP SDK v2: streamable_http_client yields 2 values (read_stream, write_stream)
    async with streamable_http_client(MCP_SERVER_URL) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Verify discovered tools over HTTP
            tools_response = await session.list_tools()
            tool_names = [t.name for t in tools_response.tools]
            print(f"[HTTP MCP Client] Connected! Discovered tools: {tool_names}\n")

            # Fetch the return policy resource over HTTP for system context
            policy_result = await session.read_resource("policy://returns")
            policy_text = policy_result.contents[0].text

            # Create a warning-free AsyncChat session with the MCP session as a tool
            chat = gemini_client.aio.chats.create(
                model=MODEL_ID,
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are an enterprise order support assistant. "
                        "Use the connected MCP tools and policy below to answer accurately.\n\n"
                        f"{policy_text}"
                    ),
                    tools=[session],
                    temperature=0,
                ),
            )

            print(f"User Query: {user_query}\n" + "-" * 50)
            response = await chat.send_message(user_query)
            print(f"\nGemini Response:\n{response.text}\n")


async def main() -> None:
    await run_http_mcp_agent(
        "Check order ORD-102. Why hasn't it shipped yet, and what happens according to our policy?"
    )


if __name__ == "__main__":
    asyncio.run(main())
