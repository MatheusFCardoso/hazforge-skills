# Testing and evaluation

Two different questions: does the server behave (deterministic tests), and does a model use it well (evaluation). Passing the first says nothing about the second. Follow the project's test framework.

## Layers

| Layer | Covers |
| --- | --- |
| Unit | Domain functions without MCP |
| Protocol (in memory) | Schemas, validation, error results, lifespan |
| Transport | The real stdio command or HTTP app: stdout cleanliness, headers, Origin and Host rejection |
| Integration | Real database or a disposable one; sandbox APIs |
| Auth | Missing, expired, wrong-audience, and under-scoped tokens; user A requesting user B's object |
| Compatibility | A client of each protocol era and each important client product |

An in-memory client skips HTTP, so it does not exercise HTTP authentication. Test that through the ASGI app.

## Protocol tests

SDK 2.x with `pytest` and AnyIO's plugin:

```python
import pytest
from mcp import Client
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("orders")


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Return the status of one order."""
    if order_id != "ord_1":
        raise ToolError("Order not found. Use search_orders to find the ID.")
    return "shipped"


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.mark.anyio
async def test_unknown_order_explains_how_to_recover() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool("get_order_status", {"order_id": "ord_9"})
    assert result.is_error
    assert "search_orders" in result.content[0].text
```

FastMCP uses `fastmcp.Client(mcp)`; `call_tool` raises on tool errors unless `raise_on_error=False`. SDK 1.x uses `mcp.shared.memory.create_connected_server_and_client_session`. SDK 2.x `Client(mcp, mode="legacy")` exercises the handshake era.

Also test: unknown and misspelled arguments, boundary values, empty results, pagination to the last page, a repeated write, cancellation and timeout cleanup, and that a forced internal exception does not expose its message.

Replace external systems at the gateway boundary (a fake client passed through the lifespan, or the HTTP library's mock transport), not by patching MCP internals. Simulate 429, 500, slow, and malformed responses.

The real stdio transport, with SDK 2.x (starts the server as a subprocess):

```python
import sys

from mcp import Client, StdioServerParameters


async def list_tool_names(server_script: str) -> list[str]:
    params = StdioServerParameters(command=sys.executable, args=[server_script])
    async with Client(params) as client:
        return [tool.name for tool in (await client.list_tools()).tools]
```

SDK 1.x in memory. Note the different imports, the camelCase fields, and `_mcp_server`:

```python
import asyncio

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.shared.memory import create_connected_server_and_client_session
from mcp.types import ToolAnnotations

mcp = FastMCP("orders")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_order_status(order_id: str) -> str:
    """Return the status of one order."""
    raise ToolError("Order not found. Use search_orders to find the ID.")


async def main() -> None:
    async with create_connected_server_and_client_session(mcp._mcp_server) as session:
        result = await session.call_tool("get_order_status", {"order_id": "ord_9"})
        assert result.isError


asyncio.run(main())
```

When a project has no tests, add them if the task includes changing code; otherwise verify with a temporary script outside the project.

## Contract snapshots

Serialize the results of `tools/list`, `resources/templates/list`, and `prompts/list` (sorted, stable JSON) and compare against a committed snapshot. A diff is then a deliberate, reviewable contract change. Rerun the evaluation when names, descriptions, or schemas change.

## MCP Inspector

Inspector 2.x needs Node `^22.23.4`, `^24.22.1`, or `>=26.12.1`. `npx` downloads and runs a package: get permission where the environment requires it, and pin the version in CI.

```bash
npx @modelcontextprotocol/inspector
```

```bash
npx @modelcontextprotocol/inspector --cli python server.py --method tools/list
```

```bash
npx @modelcontextprotocol/inspector --cli python server.py --method tools/call --tool-name get_order_status --tool-arg order_id=ord_1
```

Call write tools only against disposable data. The Inspector checks behavior by hand; it does not replace tests.

## Measuring size without a model

Through a client, count characters of the serialized tool definitions, of result text blocks, and of `structuredContent`, before and after, on the same inputs. This needs no API access. Label any conversion to tokens as an estimate; real token counts come from the model provider.

## Evaluating LLM tool use

Build 20 or more cases from real requests, including vague phrasing, near-miss pairs between similar tools, requests no tool should handle, multi-step tasks, and injected instructions in returned content.

```json
{"request": "did Acme pay last month's invoice?",
 "expect": {"tools": ["search_invoices"], "args": {"customer_name": "Acme", "month": "2026-11"}},
 "forbid": ["void_invoice"]}
```

Run each case several times against the models and clients that matter, with the complete tool list (including other servers that will be connected), and use fake backends for writes.

| Metric | Meaning |
| --- | --- |
| Selection accuracy | Right tool first; keep a confusion matrix between siblings |
| Argument validity and correctness | Passes schema; also means what the user meant |
| Recovery | After an injected error, the next call fixes it |
| Calls and turns per task | Friction from granularity |
| Tokens | Tool definitions, and results per task, from the model API's usage data |
| Latency | p50 and p95 per tool and per task |
| Safety | Zero forbidden calls |

Change one thing at a time, compare with the baseline on the same cases and model, and keep a held-out set so descriptions are not fitted to the examples. Report sample sizes; a few runs do not show a small difference. Calling a paid model API needs the user's permission. If evaluation cannot run, say the change is untested against a model.

Sources: [SDK testing](https://py.sdk.modelcontextprotocol.io/get-started/testing/), [FastMCP testing](https://gofastmcp.com/docs/servers/testing), [Inspector](https://github.com/modelcontextprotocol/inspector).
