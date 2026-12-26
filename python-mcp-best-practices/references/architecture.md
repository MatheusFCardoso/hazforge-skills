# Architecture

## Size the structure to the server

Start with one module. Split when it becomes hard to review, when domain logic needs tests without the protocol, or when several domains have separate owners.

```text
src/orders_mcp/
├── server.py      # builds the server, wires lifespan, registers components
├── settings.py    # configuration from the environment
├── tools/         # thin adapters: contract, authorization, error translation
├── resources.py
├── prompts.py
├── services/      # domain logic; no MCP imports
└── clients/       # database and HTTP gateways
```

Keep the boundary that pays for itself: MCP handlers translate between the protocol and domain functions; domain functions know nothing about MCP. Skip repositories, service interfaces, plugin systems, and dependency-injection containers until a second implementation or a test actually needs them.

Choose the primitive by who decides to use it:

| Primitive | Controlled by | Use for |
| --- | --- | --- |
| Tool | Model | Actions and parameterized queries |
| Resource or resource template | Application | Addressable read-only context identified by a URI |
| Prompt | User | Reusable workflows the user picks |

Client support for resources and prompts varies. If the target client only uses tools, expose what the model needs as tools and say why.

## Lifecycle

Open pools and HTTP clients once, in the lifespan, and close them on shutdown. The lifespan runs once per server process, so it holds shared resources, never per-user data.

SDK 2.x:

```python
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError


@dataclass
class AppContext:
    http: httpx2.AsyncClient


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[AppContext]:
    async with httpx2.AsyncClient(base_url="https://api.example.com", timeout=10) as http:
        yield AppContext(http=http)


mcp = MCPServer("orders", lifespan=lifespan)


@mcp.tool()
async def get_order_status(order_id: str, ctx: Context[AppContext]) -> str:
    """Return the fulfilment status of one order, given its ID (for example ord_123)."""
    if not order_id.startswith("ord_") or not order_id[4:].isalnum():
        raise ToolError("order_id must look like ord_123. Use search_orders to find it.")
    response = await ctx.request_context.lifespan_context.http.get(f"/orders/{order_id}")
    if response.status_code == 404:
        raise ToolError(f"No order {order_id}. Use search_orders to find the ID.")
    response.raise_for_status()
    return response.json()["status"]
```

The `ctx` parameter is injected and does not appear in the tool's input schema. In a 1.x or FastMCP project use its own Context and HTTP library.

## Configuration

Read settings from the environment into one typed object at startup and fail fast when a required value is missing. `pydantic-settings` is a reasonable choice if the project already uses Pydantic; `os.environ` is enough for two values.

- Keep secrets out of source, tool arguments, and defaults. Represent them with `SecretStr` or keep them from any `repr` that could be logged.
- Make the differences between local and production explicit settings (transport, bind host, allowed hosts, auth), not code branches on an environment name.
- Fail closed: a remote deployment with auth unconfigured should refuse to start.
- stdio clients start the server with a limited environment and an unpredictable working directory. Use absolute paths and document required variables in the client configuration.

## Sync or async

- Use `async def` with async libraries for I/O.
- A plain `def` handler runs on a worker thread in SDK 2.x and FastMCP, so it suits blocking libraries. SDK 1.x calls it on the event loop: wrap blocking calls with `await anyio.to_thread.run_sync(...)`.
- Threaded handlers run concurrently: protect shared mutable state, including an in-memory fake, with a lock, or keep the handler `async`.
- A blocking call inside `async def` stalls every concurrent request on every version. This is the most common performance defect.
- Move CPU-heavy work to a process pool or an external worker.

## Databases, APIs, and services

- Expose domain operations (`find_overdue_invoices`), not a generic `run_sql` or `call_endpoint`. A generic passthrough hands the model the server's full privileges. If free-form querying is the product, use a read-only role, restrict schemas, cap rows and time, and audit every query.
- Parameterize every query. Identifiers such as column names cannot be parameters: map them from an allow-list.
- Scope data access by the authenticated principal inside the gateway, so a new tool cannot forget it.
- Translate downstream failures into messages the model can act on; do not pass raw payloads through.
- Generating one tool per REST endpoint usually yields many low-level, overlapping tools. Treat OpenAPI generation as a draft to curate.

Source: [SDK lifespan](https://py.sdk.modelcontextprotocol.io/handlers/lifespan/).
