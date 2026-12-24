from mcp.server.mcpserver import MCPServer

# 1. Initialize an MCP Server with a clear name (v2 syntax)
mcp = MCPServer("EnterpriseOrderServer")

# Simulated enterprise order database
ORDERS_DB = {
    "ORD-101": {"customer": "Priya Nair", "status": "Shipped", "carrier": "BlueDart", "eta": "2026-12-25"},
    "ORD-102": {"customer": "Rohan Sharma", "status": "Payment Failed", "carrier": None, "eta": None},
    "ORD-103": {"customer": "Ananya Das", "status": "Processing", "carrier": "Delhivery", "eta": "2026-12-27"},
}

# 2. Expose a Python function as an MCP Tool
@mcp.tool()
def get_order_status(order_id: str) -> dict:
    """Look up the shipping and payment status of a customer order by its order ID.

    Args:
        order_id: The unique order identifier (e.g., ORD-101).
    """
    return ORDERS_DB.get(order_id.upper(), {"error": f"Order {order_id} not found"})

# 3. Expose a second tool to list all failed orders
@mcp.tool()
def list_failed_orders() -> list[dict]:
    """Return a list of all customer orders where payment has failed."""
    return [
        {"order_id": oid, **details}
        for oid, details in ORDERS_DB.items()
        if details["status"] == "Payment Failed"
    ]

# 4. Run the server using standard input/output (stdio) transport
if __name__ == "__main__":
    mcp.run(transport="stdio")
