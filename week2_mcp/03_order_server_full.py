import json
from mcp.server.mcpserver import MCPServer

# Initialize FastMCP server
mcp = MCPServer("EnterpriseOrderServerFull")

ORDERS_DB = {
    "ORD-101": {
        "order_id": "ORD-101",
        "customer": "Priya Nair",
        "item": "Noise-Cancelling Headphones",
        "amount_inr": 14999,
        "status": "Shipped",
        "carrier": "BlueDart",
        "eta": "December 25, 2026",
    },
    "ORD-102": {
        "order_id": "ORD-102",
        "customer": "Rohan Sharma",
        "item": "Mechanical Keyboard",
        "amount_inr": 8499,
        "status": "Payment Failed",
        "carrier": None,
        "eta": None,
    },
    "ORD-103": {
        "order_id": "ORD-103",
        "customer": "Ananya Iyer",
        "item": "4K USB-C Monitor",
        "amount_inr": 32500,
        "status": "Processing",
        "carrier": "Delhivery",
        "eta": "December 28, 2026",
    },
}

# =====================================================================
# 1. TOOLS (Model-Controlled: Executable functions & parameterized queries)
# =====================================================================

@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Fetch live order status, carrier, and ETA for a specific order ID (e.g., 'ORD-101')."""
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return json.dumps({"error": f"Order '{order_id}' not found."})
    return json.dumps(order, indent=2)


@mcp.tool()
def list_failed_orders() -> str:
    """List all customer orders whose status is currently 'Payment Failed'."""
    failed = [o for o in ORDERS_DB.values() if o["status"] == "Payment Failed"]
    return json.dumps(failed, indent=2)


# =====================================================================
# 2. RESOURCES (Application-Controlled: Read-only context via URIs)
# =====================================================================

@mcp.resource("policy://returns")
def get_return_policy() -> str:
    """Official Return, Refund, and Failed Payment SOP for customer support agents."""
    return (
        "COMPANY RETURN & REFUND POLICY (Updated Dec 2026):\n"
        "1. Return Window: Customers may return unopened electronics within 14 days of delivery.\n"
        "2. Defective Items: Free replacement or full refund within 30 days with unboxing video.\n"
        "3. Failed Payments: Orders in 'Payment Failed' status are held for 48 hours before auto-cancellation. "
        "Support agents should send a retry payment link via the escalation workflow.\n"
        "4. Refund Timeline: Approved refunds credit back to the original payment method within 5-7 business days."
    )


@mcp.resource("orders://{order_id}/receipt")
def get_order_receipt(order_id: str) -> str:
    """Dynamic Resource Template: Generates a plain-text receipt for a given order ID."""
    order = ORDERS_DB.get(order_id.upper())
    if not order:
        return f"Receipt unavailable: Order '{order_id}' does not exist."
    return (
        f"=== OFFICIAL TAX RECEIPT ===\n"
        f"Order ID : {order['order_id']}\n"
        f"Customer : {order['customer']}\n"
        f"Item     : {order['item']}\n"
        f"Total    : INR {order['amount_inr']:,}\n"
        f"Status   : {order['status']}\n"
    )


# =====================================================================
# 3. PROMPTS (User-Controlled: Reusable parameterized prompt workflows)
# =====================================================================

@mcp.prompt()
def escalation_email(order_id: str, issue_summary: str) -> str:
    """Generate a standardized customer support escalation email template."""
    return (
        f"Draft a polite, empathetic customer support email regarding Order {order_id}.\n"
        f"Issue Summary: {issue_summary}\n"
        f"Requirements:\n"
        f"- Address the customer by name using live order details.\n"
        f"- Reference the exact company policy where applicable.\n"
        f"- Provide clear next steps and keep the tone professional and concise."
    )


if __name__ == "__main__":
    mcp.run()
