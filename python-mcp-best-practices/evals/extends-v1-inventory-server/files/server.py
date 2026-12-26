from mcp.server.fastmcp import FastMCP

mcp = FastMCP("inventory")

PRODUCTS = {"sku-1": {"name": "Cable", "stock": 3}, "sku-2": {"name": "Mouse", "stock": 0}}


@mcp.tool()
def get_product(sku: str) -> dict:
    """Get one product by SKU."""
    return PRODUCTS[sku]


@mcp.tool()
def list_products() -> list[dict]:
    """List all products."""
    return [{"sku": k, **v} for k, v in PRODUCTS.items()]


if __name__ == "__main__":
    mcp.run()
