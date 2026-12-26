from mcp.server import MCPServer

mcp = MCPServer("shop")

ORDERS = [
    {"id": f"o{i}", "customer_id": f"c{i % 20}", "status": "open" if i % 7 == 0 else "paid",
     "total": i * 3.5, "created": f"2026-{1 + i % 12:02d}-{1 + i % 28:02d}",
     "internal_notes": "x" * 300, "audit_blob": {"rev": i, "hash": "f" * 64}}
    for i in range(1500)
]


@mcp.tool()
def get_orders() -> list[dict]:
    """Get orders."""
    return ORDERS


@mcp.tool()
def fetch_orders(customer: str = "") -> list[dict]:
    """Fetch orders."""
    return [o for o in ORDERS if not customer or o["customer_id"] == customer]


@mcp.tool()
def order_data(id: str) -> dict:
    """Order data."""
    return next((o for o in ORDERS if o["id"] == id), {})


if __name__ == "__main__":
    mcp.run()
