import json
from mcp.server.mcpserver import MCPServer

# Initialize MCPServer (transport settings go in run(), not here)
mcp = MCPServer("EnterpriseOrderServerHTTP")

ORDERS_DB = {
    "ORD-101": {
        "customer": "Aarav Patel",
        "item": "Enterprise GPU Node (8x H100)",
        "status": "Shipped",
        "eta": "2026-12-28",
        "amount_usd": 24000,
    },
    "ORD-102": {
        "customer": "Rohan Sharma",
        "item": "Dedicated Vector DB Cluster",
        "status": "Payment Failed",
        "eta": None,
        "amount_usd": 4500,
    },
    "ORD-103": {
        "customer": "Priya Nair",
        "item": "Managed Kubernetes Control Plane",
        "status": "Delivered",
        "eta": "2026-12-20",
        "amount_usd": 1200,
    },
}


# 1. RESOURCE: Company Return & Billing Policy
@mcp.resource("policy://returns")
def get_return_policy() -> str:
    """Official enterprise return, refund, and failed payment policy."""
    return (
        "ENTERPRISE SUPPORT POLICY:\n"
        "1. Hardware (GPU Nodes): 14-day return window from delivery; 15% restocking fee if opened.\n"
        "2. Cloud Clusters & Managed Services: Full refund within 7 days of provisioning.\n"
        "3. Payment Failed Orders: Orders are held for 48 hours before automatic cancellation. "
        "Customers can update billing details in the Enterprise Portal to resume fulfillment immediately."
    )


# 2. PROMPT: Standardized Escalation Template
@mcp.prompt()
def escalation_email(order_id: str, issue_summary: str) -> str:
    """Draft a formal customer support escalation response."""
    return (
        f"Draft a polite, clear, and empathetic customer support email regarding Order {order_id}.\n"
        f"Customer Issue: {issue_summary}\n"
        "Instructions:\n"
        "- First, look up the live order status using the available tools.\n"
        "- Cross-reference the company return/billing policy in your system instructions.\n"
        "- Provide exact next steps and timelines based on the order's current status."
    )


# 3. TOOLS: Live Database Operations
@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Look up live status, item, ETA, and amount for an order ID (e.g., ORD-101)."""
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return json.dumps({"error": f"Order {order_id} not found."})
    return json.dumps({"order_id": order_id.upper(), **order})


@mcp.tool()
def cancel_order(order_id: str, reason: str) -> str:
    """Cancel an existing order if it has not yet been delivered."""
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return json.dumps({"error": f"Order {order_id} not found."})
    if order["status"] == "Delivered":
        return json.dumps({"error": "Cannot cancel an order that has already been delivered."})

    order["status"] = "Cancelled"
    order["cancellation_reason"] = reason
    return json.dumps({"message": f"Order {order_id.upper()} cancelled.", "order": order})


if __name__ == "__main__":
    # MCP SDK v2: Streamable HTTP runs on /mcp by default
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
