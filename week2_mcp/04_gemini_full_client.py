import asyncio
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters

load_dotenv()

# Initialize Gemini client (reads GEMINI_API_KEY from .env)
gemini_client = genai.Client()
MODEL_ID = "gemini-3.5-flash-lite"


async def run_support_agent():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["week2_mcp/03_order_server_full.py"],
    )

    # MCP SDK v2: Client manages transport + session lifecycle automatically
    async with Client(server_params) as mcp_client:
        print(f"Connected to: {mcp_client.server_info.name} (Protocol: {mcp_client.protocol_version})\n")

        # -----------------------------------------------------------------
        # 1. RESOURCE (Application-Controlled): Fetch Return Policy upfront
        # -----------------------------------------------------------------
        policy_result = await mcp_client.read_resource("policy://returns")
        policy_text = policy_result.contents[0].text
        print("--- Loaded Resource: policy://returns ---")
        print(policy_text)
        print("-" * 45 + "\n")

        # -----------------------------------------------------------------
        # 2. PROMPT (User-Controlled): Fetch standardized escalation prompt
        # -----------------------------------------------------------------
        prompt_result = await mcp_client.get_prompt(
            "escalation_email",
            arguments={
                "order_id": "ORD-102",
                "issue_summary": "Customer's payment failed and they are asking if their order is cancelled.",
            },
        )
        user_task_prompt = prompt_result.messages[0].content.text
        print("--- Loaded Prompt: escalation_email ---")
        print(user_task_prompt)
        print("-" * 45 + "\n")

        # -----------------------------------------------------------------
        # 3. TOOLS (Model-Controlled): Convert MCP tools to Gemini schemas
        # -----------------------------------------------------------------
        tools_list = await mcp_client.list_tools()
        gemini_tools = [
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name=tool.name,
                        description=tool.description,
                        # MCP v2 uses snake_case: input_schema
                        parameters_json_schema=tool.input_schema,
                    )
                    for tool in tools_list.tools
                ]
            )
        ]

        # Inject the MCP Resource into system_instruction so Gemini has policy context
        config = types.GenerateContentConfig(
            system_instruction=(
                "You are a helpful enterprise customer support agent. "
                "Use the official company policy below and call tools to check live order data.\n\n"
                f"{policy_text}"
            ),
            tools=gemini_tools,
            temperature=0.2,
        )

        # Start conversation with the MCP Prompt
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_task_prompt)])]

        print("--- Running Gemini Agent Loop ---")
        while True:
            response = gemini_client.models.generate_content(
                model=MODEL_ID,
                contents=contents,
                config=config,
            )

            candidate = response.candidates[0]
            contents.append(candidate.content)

            # Check if Gemini requested any tool calls
            function_calls = [part.function_call for part in candidate.content.parts if part.function_call]

            if not function_calls:
                print("\n=== Final Support Email Draft ===\n")
                print(response.text)
                break

            # Execute each requested tool on the MCP server
            tool_response_parts = []
            for fn_call in function_calls:
                print(f"[Tool Call] {fn_call.name}({dict(fn_call.args)})")
                mcp_result = await mcp_client.call_tool(fn_call.name, arguments=dict(fn_call.args))
                tool_output = mcp_result.content[0].text
                print(f"[Tool Result] {tool_output}\n")

                tool_response_parts.append(
                    types.Part.from_function_response(
                        name=fn_call.name,
                        response={"result": tool_output},
                    )
                )

            contents.append(types.Content(role="user", parts=tool_response_parts))


if __name__ == "__main__":
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("Missing GEMINI_API_KEY. Please add it to your .env file.")
    asyncio.run(run_support_agent())
