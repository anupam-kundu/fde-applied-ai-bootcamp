# Week 1: LLM Foundations, Context Management & Tool Calling

This folder covers the foundational building blocks of an Applied AI / Forward Deployed Engineer (FDE) workflow using the official `google-genai` SDK (`gemini-3.5-flash-lite`).

---

## 1. Environment Setup & Execution Commands

Run all commands from the root directory (`fde-applied-ai-bootcamp`) with your virtual environment activated:

```bash
# 1. Activate the Python virtual environment (macOS/Linux)
source venv/bin/activate

# 2. Install required dependencies
pip install google-genai python-dotenv pydantic

# 3. Set your Gemini API key (or store GEMINI_API_KEY in a root .env file)
export GEMINI_API_KEY="your-api-key-here"

# 4. Run Week 1 modules in execution order
python week1_fundamentals/01_hello_gemini.py
python week1_fundamentals/02_context_and_chat.py
python week1_fundamentals/03_tool_calling.py
```

---

## 2. Module-by-Module Breakdown

### `01_hello_gemini.py` — Stateless Generation & Inference Configuration

- **What it does:** Initializes the `genai.Client`, sends a single-turn prompt to `gemini-3.5-flash-lite`, and configures generation behavior via `types.GenerateContentConfig`.
- **Key mechanics:**
  - Uses `system_instruction` to enforce persona, tone, and enterprise guardrails separately from user input.
  - Controls randomness via `temperature` (`0.0` for deterministic enterprise tasks vs. higher values for creative generation) and limits output length via `max_output_tokens`.
  - Inspects token usage (`prompt_token_count`, `candidates_token_count`) to track latency and API cost.

### `02_context_and_chat.py` — Multi-Turn State & Conversation Memory

- **What it does:** Demonstrates how stateless LLM APIs maintain multi-turn conversation history using `client.chats.create(...)`.
- **Key mechanics:**
  - Manages the `contents` list behind the scenes by appending alternating `user` and `model` turns on each `.send_message()` call.
  - Illustrates why context windows grow linearly with every turn and how system instructions persist across the session.

### `03_tool_calling.py` — Function Calling & Grounding in Live Data

- **What it does:** Connects Gemini to local Python functions (e.g., checking live inventory/order status or performing deterministic calculations) so the model can fetch real-time facts instead of hallucinating.
- **Key mechanics:**
  - Uses Python type hints and docstrings to automatically generate JSON tool schemas for the model.
  - Demonstrates the **Tool Execution Loop**:
    1. User sends a prompt along with available tool declarations.
    2. Model returns a `function_call` request (or executes automatically via the `google-genai` SDK).
    3. Local Python code executes the function and returns a `function_response`.
    4. Model synthesizes the final natural-language answer grounded in the tool output.
  - Uses `client.chats.create` cleanly without deprecated SDK warnings.

---

## 3. Core Concepts Discussed in Week 1

- **Stateless APIs vs. Stateful Sessions:** LLM endpoints do not remember past requests on their own. "Memory" in a chat application is created by re-sending prior messages (`user` + `model` history) on every API call.
- **System Instructions vs. User Prompts:** Separating developer-controlled rules (`system_instruction`) from untrusted end-user input (`contents`) improves reliability and reduces prompt-injection risk.
- **Temperature & Determinism:** FDE production workflows (classification, data extraction, tool routing) require `temperature=0` so outputs remain predictable and testable.
- **Why Tool Calling Exists:** LLMs are frozen at their training cutoff and struggle with exact arithmetic or private database lookups. Tool calling turns the LLM into a **reasoning and routing engine** while delegating truth and side effects to deterministic code.
- **Token Economics & Latency:** Every message in chat history, system instruction, and tool schema counts toward input tokens on _every_ turn—making context pruning and concise tool schemas essential in production.

---

## 4. Checkpoint Questions & FDE Takeaways

1. **Why do we set `temperature=0` when building enterprise support or tool-calling agents?**
   - _Answer:_ Lowering temperature minimizes sampling randomness so the model consistently picks the right tool, adheres to schemas, and produces reproducible results across evaluations.
2. **What happens under the hood on Turn 5 of a `client.chats.create()` session?**
   - _Answer:_ The SDK sends the system instruction plus all prior user and model messages (Turns 1–4) alongside Turn 5's prompt. Input token count and latency increase with conversation length.
3. **Why shouldn't you hardcode business data directly into the system prompt instead of using tools?**
   - _Answer:_ Hardcoding bloats token usage on every request, goes stale immediately when database records change, and does not scale beyond small datasets. Tools fetch only the exact record needed at runtime.
4. **What makes a good tool docstring for an LLM?**
   - _Answer:_ Clear description of _when_ to call the tool, explicit parameter types/formats (e.g., `"ORD-101"`), and what the return structure looks like—because the LLM relies on the schema and docstring to decide how to invoke it.
