import asyncio
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()


async def run_agent_with_mcp(user_query: str) -> None:
    # 1. Configure how the client spawns your local MCP server over stdio
    server_params = StdioServerParameters(
        command=sys.executable,  # Uses your active venv's python binary
        args=["week2_mcp/01_order_server.py"],
    )

    # 2. Initialize the Gemini client
    gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    print(f"User Query: {user_query}\n" + "-" * 50)

    # 3. Open the stdio transport and initialize the MCP ClientSession
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Verify discovered tools from the MCP server
            tools_response = await session.list_tools()
            tool_names = [t.name for t in tools_response.tools]
            print(f"[MCP Client] Connected! Discovered tools: {tool_names}\n")

             # 4. Use AsyncChat (aio.chats.create) for clean, warning-free Automatic Function Calling
            chat = gemini_client.aio.chats.create(
                model="gemini-3.5-flash-lite",
                config=types.GenerateContentConfig(
                    system_instruction=(
                        "You are an enterprise order support assistant. "
                        "Use the connected MCP order tools to answer customer questions accurately."
                    ),
                    tools=[session],
                    temperature=0,
                ),
            )

            response = await chat.send_message(user_query)
            
            print(f"Gemini Response:\n{response.text}\n")


async def main() -> None:
    await run_agent_with_mcp("What is the status of order ORD-101, and are there any failed orders right now?")


if __name__ == "__main__":
    asyncio.run(main())
