# Versions and SDKs

Snapshot taken December 2026. Check the package index before pinning anything.

| Package | Current | Python | Server class |
| --- | --- | --- | --- |
| `mcp` 2.x | 2.4.1 | 3.11+ | `mcp.server.MCPServer` |
| `mcp` 1.x (maintenance) | 1.30.0 | 3.10+ | `mcp.server.fastmcp.FastMCP` |
| `fastmcp` 4.x (standalone, built on `mcp` 2.x) | 4.2.11 | 3.11+ for 4.2 | `fastmcp.FastMCP` |

Identify what a project actually resolves (`uv.lock`, `poetry.lock`, `pip list`), not only the declared range. An unpinned `mcp` dependency in a 1.x project now installs 2.x, where `mcp.server.fastmcp` no longer exists. Pin `mcp<2` until the project migrates.

## Choosing for a new server

| Choose | When |
| --- | --- |
| Official SDK 2.x | Default. Tools, resources, prompts, both transports, resource-server auth, fewer dependencies. |
| Standalone FastMCP | A named requirement needs what it ships: OAuth proxy or identity-provider integrations, per-component authorization, server composition, proxying, OpenAPI-derived tools, or built-in middleware for rate limiting, caching, and response limits. |
| Low-level `Server` | Schemas generated at runtime or protocol behavior the high-level classes cannot express. |

State the reason for the choice. Do not mix imports from two stacks in one server.

## API differences that cause bugs

| Concern | SDK 1.x | SDK 2.x | FastMCP 4 |
| --- | --- | --- | --- |
| Decorator | `@mcp.tool()` | `@mcp.tool()` | `@mcp.tool` or `@mcp.tool()` |
| Protocol types | `mcp.types`, camelCase fields | `mcp_types`, snake_case fields | `mcp_types`, snake_case fields |
| Streamable HTTP | `run(transport="streamable-http")`; host and port on the constructor | `run(transport="streamable-http", host=..., port=...)` | `run(transport="http", host=..., port=...)` |
| Context | `Context` annotation | `from mcp.server.mcpserver import Context` | `ctx: Context = CurrentContext()` or `Context` annotation |
| Lifespan state | `ctx.request_context.lifespan_context` | same | `ctx.lifespan_context` |
| Unexpected exception text reaches the client | Yes | No (generic message) | **Yes, unless `mask_error_details=True`** |
| Unknown tool arguments | Ignored | **Ignored** | Rejected |
| Ask the user | `ctx.elicit(message, schema)` | `Resolve(...)` parameter; `ctx.elicit` only on legacy connections | `ctx.elicit(..., response_type=...)` on legacy connections; multi round-trip on modern ones |
| In-memory test | `create_connected_server_and_client_session` | `mcp.Client(server)` | `fastmcp.Client(server)` |

The exception and argument rows were observed on 1.30.0, 2.4.1, and 4.2.11 with default settings. They are behavior, not a documented contract, so keep a test for the one you depend on.

## Minimal servers

SDK 2.x:

```python
from mcp.server import MCPServer

mcp = MCPServer("orders")


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Return the fulfilment status of one order, given its ID (for example ord_123)."""
    return "shipped"


if __name__ == "__main__":
    mcp.run()  # stdio
```

FastMCP 4:

```python
from fastmcp import FastMCP

mcp = FastMCP("orders", mask_error_details=True)


@mcp.tool
def get_order_status(order_id: str) -> str:
    """Return the fulfilment status of one order, given its ID (for example ord_123)."""
    return "shipped"


if __name__ == "__main__":
    mcp.run()
```

## Migrating

Treat a major upgrade as its own change, separate from features.

1. Snapshot `tools/list`, `resources/list`, `prompts/list`, and representative results.
2. Read the official guide for the exact jump: [SDK 1.x to 2.x](https://py.sdk.modelcontextprotocol.io/migration/) or [FastMCP upgrade guides](https://gofastmcp.com/docs/getting-started/upgrading/from-mcp-sdk-v1). FastMCP 2 goes through 3 before 4.
3. Look for changes that fail quietly: `httpx` replaced by `httpx2` (old `except httpx.HTTPError` blocks stop matching), renamed fields, and transport options that moved off the constructor.
4. Compare the snapshots, and test a client of each protocol era that must keep working.

Sources: [SDK docs](https://py.sdk.modelcontextprotocol.io/), [1.x docs](https://py.sdk.modelcontextprotocol.io/v1/), [FastMCP docs](https://gofastmcp.com/).
