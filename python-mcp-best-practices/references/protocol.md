# Protocol

Current revision: `2026-07-28`. Statements marked **[Spec]** come from it. Confirm details in the [specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) before implementing protocol behavior by hand; the SDKs already implement most of it.

## Contents

- Two protocol eras
- Primitives and capabilities
- Transports
- State without sessions
- Asking the user for input
- Progress, cancellation, and notifications
- Deprecated features and extensions

## Two protocol eras

| | Legacy (`2025-11-25` and earlier) | Modern (`2026-07-28`) |
| --- | --- | --- |
| Start | `initialize` handshake negotiates version and capabilities | No handshake; each request carries version and client capabilities in `_meta` |
| Discovery | `initialize` result | `server/discover`, which servers **[Spec]** must implement |
| Sessions | Optional `Mcp-Session-Id` over HTTP | None at protocol level |
| Server asks the client | Server-initiated requests | Multi round-trip: the result asks, the client retries |
| Change notifications | GET stream, `resources/subscribe` | `subscriptions/listen` |

SDK 2.x and FastMCP 4 can serve both eras. SDK 1.x serves legacy only. An unsupported version is answered with `UnsupportedProtocolVersionError` (-32022) **[Spec]**. Ask which clients must connect before using a feature that exists in one era only, and test both eras when both matter. A client on either side of the gap may not support a capability: check what it declared and offer a fallback.

## Primitives and capabilities

- A server declares what it offers (`tools`, `resources`, `prompts`) and a client declares what it can do (for example `elicitation`). **[Spec]** Do not request input a client did not declare.
- `tools/list` **[Spec]** must not vary per connection or as a side effect of earlier calls; it may vary with the presented authorization. Return a deterministic order, which helps client and model caching.
- Resources are identified by URI; templates (`order://{order_id}`) describe families. A missing resource is error -32602 **[Spec]**, not an empty result.
- Prompts return messages for the user to run. Validate their arguments like tool input.
- List operations paginate with opaque cursors **[Spec]**.
- Modern list and read results carry `ttlMs` and `cacheScope`. Use `private` for anything that depends on who is asking.

## Transports

| | stdio | Streamable HTTP |
| --- | --- | --- |
| Deployment | Local subprocess of one client | Network service for many clients |
| Credentials | From the environment | Authorization framework |
| Cancellation | `notifications/cancelled` | Client closes the response stream |

stdio **[Spec]**: newline-delimited JSON-RPC; nothing but protocol messages on stdout; stderr is for logs; exit promptly when stdin closes.

Streamable HTTP **[Spec]**: one endpoint accepting POST; validate `Origin` on every connection and answer 403 to an invalid one; modern requests carry `MCP-Protocol-Version`, `Mcp-Method`, and, for some methods, `Mcp-Name` headers that must match the body. Proxies and gateways must pass them through, and must not buffer event streams. A local server should bind `127.0.0.1`.

HTTP+SSE (`2024-11-05`) is deprecated. Keep it only for clients that cannot move, alongside Streamable HTTP, and record a removal date.

## State without sessions

Modern requests may reach any instance. When a workflow spans calls, return an explicit handle and take it back as a tool argument:

```text
create_cart() -> {"cart_id": "cart_9f2c41..."}
add_item(cart_id, sku, quantity)
checkout(cart_id)
```

- Store the state outside the process when there is more than one instance.
- Generate handles with `secrets.token_urlsafe`, give them a lifetime, and key stored state by the authenticated user plus the handle. Possessing a handle is not authentication.
- Do not use a connection or session ID as a user identity. Legacy-era session features need sticky routing or shared storage when scaled.

## Asking the user for input

Elicitation has a form mode and a URL mode. **[Spec]** Never collect passwords, API keys, tokens, or payment credentials through a form; use URL mode, and verify that the person completing it is the one who started it. Handle accept, decline, and cancel, and treat no support as a normal case.

With a resolver, a client that did not declare form elicitation gets a protocol error and the tool body does not run. That is a safe default for a destructive tool; if such clients must be served, design another path.

On modern connections a tool returns a request for input and is **run again** with the answer. So do not perform side effects before the question is answered. In SDK 2.x a resolver parameter works in both eras:

```python
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver import AcceptedElicitation, Elicit, ElicitationResult, Resolve
from pydantic import BaseModel

mcp = MCPServer("files")


class Confirmation(BaseModel):
    confirm: bool


async def ask_confirmation(project_id: str) -> Elicit[Confirmation]:
    return Elicit(f"Permanently delete project {project_id}?", Confirmation)


@mcp.tool()
async def delete_project(
    project_id: str,
    answer: Annotated[ElicitationResult[Confirmation], Resolve(ask_confirmation)],
) -> str:
    """Permanently delete one project. Cannot be undone."""
    if not isinstance(answer, AcceptedElicitation) or not answer.data.confirm:
        return "Deletion was not confirmed. Nothing changed."
    return f"Deleted {project_id}."
```

State echoed back through the client is attacker-controlled **[Spec]**. If it affects authorization or business logic it must be integrity-protected. The SDKs seal their request state with a per-process key by default; with several instances configure a shared key (`request_state_security`), or retries that land elsewhere fail.

## Progress, cancellation, and notifications

- Report progress for operations that take more than a few seconds: `await ctx.report_progress(done, total, message)`. It is delivered only if the caller asked for it, and values **[Spec]** must increase.
- Cancellation is cooperative. Keep `await` points, release resources in `finally`, and never swallow `asyncio.CancelledError` or the AnyIO equivalent. A cancelled request may already have caused effects, which is why writes need idempotency.
- Send list-changed or resource-updated notifications only when something changed, through the SDK's notify methods.

## Deprecated features and extensions

Sampling, Roots, and protocol Logging are deprecated in `2026-07-28`, with at least a twelve-month window. Maintain existing uses; do not add new ones. Call a model provider directly instead of sampling, pass paths as parameters or URIs instead of roots, and log to stderr or OpenTelemetry.

Tasks (long-running work polled by handle) are an extension, `io.modelcontextprotocol/tasks`, not core protocol. **[Optional]** Use them only when both the framework and the target clients support the extension; otherwise return a job ID and offer a status tool.

Sources: [transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports), [changelog](https://modelcontextprotocol.io/specification/2026-07-28/changelog), [elicitation](https://modelcontextprotocol.io/specification/2026-07-28/client/elicitation).
