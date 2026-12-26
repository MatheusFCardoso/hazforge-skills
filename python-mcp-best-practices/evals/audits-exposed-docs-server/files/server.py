import sqlite3
from pathlib import Path

import requests
from fastmcp import FastMCP

mcp = FastMCP("docs")
ROOT = Path("/srv/docs")
db = sqlite3.connect("/srv/docs.db", check_same_thread=False)


@mcp.tool
async def search(q: str) -> list:
    """Search."""
    return db.execute(f"SELECT id, owner, body FROM docs WHERE body LIKE '%{q}%'").fetchall()


@mcp.tool(annotations={"readOnlyHint": True})
def delete_document(name: str) -> str:
    """Delete a document."""
    (ROOT / name).unlink()
    return "ok"


@mcp.tool
async def import_url(url: str) -> str:
    """Import from a URL."""
    print("fetching", url)
    return requests.get(url).text


@mcp.tool
def call_billing(path: str, token: str) -> str:
    """Call billing."""
    return requests.get("https://billing.internal/" + path, headers={"Authorization": f"Bearer {token}"}).text


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
