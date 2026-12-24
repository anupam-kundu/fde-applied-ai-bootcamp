# Week 2: Model Context Protocol (MCP) — Tools, Resources, Prompts & Transports

This folder covers building production-ready **Model Context Protocol (MCP)** servers and connecting them to **Gemini (`gemini-3.5-flash-lite`)** using **MCP Python SDK v2** (`MCPServer`).

---

## 1. Environment Setup & Execution Commands

Run all commands from the root directory (`fde-applied-ai-bootcamp`) with your virtual environment activated:

```bash
# 1. Activate the Python virtual environment (macOS/Linux)
source venv/bin/activate

# 2. Install the official MCP SDK (v2) with CLI Inspector tools
pip install "mcp[cli]" google-genai python-dotenv

# 3. Ensure GEMINI_API_KEY is set in your root .env file
export GEMINI_API_KEY="your-api-key-here"
```

### Running the `stdio` Modules (`01_` through `04_`)

```bash
# Test the basic MCP server visually in the MCP Inspector web UI
mcp dev week2_mcp/01_order_server.py

# Run the Gemini MCP client over stdio (automatically spawns 01_order_server.py)
python week2_mcp/02_gemini_mcp_client.py

# Test the full MCP server (Tools + Resources + Prompts) in the MCP Inspector
mcp dev week2_mcp/03_order_server_full.py

# Run the full Gemini MCP client consuming Resources, Prompts, and Tools
python week2_mcp/04_gemini_full_client.py
```

### Running the Streamable HTTP Modules (`05_` & `06_`)

```bash
# Terminal 1: Start the persistent Streamable HTTP MCP server on port 8000 (/mcp)
python week2_mcp/05_order_server_http.py

# Terminal 2: Connect the Gemini HTTP MCP client to the running server
python week2_mcp/06_gemini_http_client.py
```

---

## 2. Module-by-Module Breakdown

### `01_order_server.py` — Basic Local MCP Server (`stdio`)

- **What it does:** Exposes an enterprise order database (`ORDERS_DB`) as reusable MCP tools (`get_order_status` and `list_failed_orders`) using `MCPServer` over `stdio` transport.
- **Key mechanics:** Uses `@mcp.tool()` decorators with Python type hints and docstrings so any MCP-compatible host (Claude Desktop, VS Code, or custom Python agents) can discover and invoke the tools without custom glue code.

### `02_gemini_mcp_client.py` — Gemini MCP Client (`stdio`)

- **What it does:** Spawns `01_order_server.py` as a local child process via `StdioServerParameters`, initializes a `ClientSession`, dynamically lists available tools, and passes the session directly into `gemini_client.aio.chats.create(...)`.
- **Key mechanics:** Demonstrates **zero hardcoded tool schemas** on the client side—Gemini discovers the tools at runtime and chains multiple tool calls to answer compound customer queries.

### `03_order_server_full.py` — Complete MCP Server (Tools + Resources + Prompts)

- **What it does:** Expands the server to expose all three core MCP primitives:
  - **Tools (`@mcp.tool()`):** `get_order_status` and `list_failed_orders`.
  - **Resources (`@mcp.resource()`):** Static SOP document (`policy://returns`) and dynamic URI template (`orders://{order_id}/receipt`).
  - **Prompts (`@mcp.prompt()`):** Standardized customer support workflow (`escalation_email`).

### `04_gemini_full_client.py` — Full-Primitive Gemini MCP Client

- **What it does:** Orchestrates an end-to-end support workflow by fetching the `policy://returns` **Resource** into Gemini's `system_instruction`, loading the `escalation_email` **Prompt** as the user task, and executing live **Tool** calls (`get_order_status`) to draft a policy-compliant email.

### `05_order_server_http.py` — Remote Streamable HTTP MCP Server

- **What it does:** Runs `MCPServer` with `transport="streamable-http"` on Uvicorn (`http://127.0.0`), turning the order tools and policy resource into a standalone network microservice.

### `06_gemini_http_client.py` — Remote Streamable HTTP Gemini Client

- **What it does:** Connects to the running HTTP MCP server via `streamable_http_client("http://127.0.0")` (without spawning a local subprocess), loads the `policy://returns` resource over HTTP, and runs a multi-turn `AsyncChat` session with Gemini.

---

## 3. Core Concepts Discussed in Week 2

- **MCP Architecture ("USB-C for AI"):** Decouples AI hosts/agents (**MCP Clients**) from enterprise data sources (**MCP Servers**), eliminating N × M custom API integrations.
- **The Three MCP Primitives:**
  1. **Tools (Model-Controlled):** Executable functions with side effects or parameterized queries that the LLM chooses to invoke.
  2. **Resources (Application-Controlled):** Read-only data/documents addressed by URIs (`policy://returns`) that the host fetches directly without an extra LLM tool-call round-trip.
  3. **Prompts (User-Controlled):** Parameterized, reusable prompt templates exposed as standardized workflows.
- **`stdio` vs. `Streamable HTTP` Transport:**
  - **`stdio`:** Best for local, single-user processes (IDEs, desktop apps, CLI tools) communicating via OS pipes (`stdin`/`stdout`) with zero network overhead.
  - **`Streamable HTTP`:** Best for shared, cloud-deployed microservices inside an enterprise VPC, enabling multi-client concurrency, load balancing, and centralized authentication at `/mcp`.
- **MCP Python SDK v2 Migration Notes:**
  - `FastMCP` (`mcp.server.fastmcp`) was renamed to `MCPServer` (`mcp.server.mcpserver`).
  - `streamable_http_client(url)` yields a 2-tuple `(read_stream, write_stream)` in v2.

---

## 4. Checkpoint Questions & FDE Takeaways

1. **When does an FDE choose `stdio` transport vs. `Streamable HTTP` transport?**
   - _Answer:_ Use `stdio` when the MCP host and server run on the same local machine for a single user (e.g., VS Code or local prototyping). Use `Streamable HTTP` when deploying centralized enterprise tools in the cloud/VPC that multiple agents or employees share over HTTPS.
2. **Why expose a Return & Refund Policy as an MCP Resource (`policy://returns`) instead of a Tool (`get_return_policy()`)?**
   - _Answer:_ Resources are application/user-controlled—the host fetches the URI directly and injects it into `system_instruction` upfront, saving an extra LLM function-call round-trip and allowing UI browsing or live change subscriptions.
3. **Why did `POST /` return `404 Not Found` on a Streamable HTTP MCP server?**
   - _Answer:_ By default, MCP's Streamable HTTP transport mounts its endpoint at `/mcp` (e.g., `http://127.0.0`), not the root `/` path.
