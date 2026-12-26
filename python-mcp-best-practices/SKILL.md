---
name: python-mcp-best-practices
description: Design, build, extend, refactor, audit, and optimize Model Context Protocol (MCP) servers written in Python, with the official `mcp` SDK or FastMCP. Use whenever a task involves a Python MCP server - adding or redesigning tools, resources, or prompts, stdio or Streamable HTTP transport, MCP auth and security, LLMs picking the wrong tool or wrong arguments, oversized tool output or token cost, upgrading SDK or protocol versions, testing with MCP Inspector, or deploying - even if the user only says "my MCP server" or "my agent tools". Not for MCP servers in other languages, for only configuring an existing server in a client, or for general Python work unrelated to MCP.
---

# Python MCP Best Practices

An MCP server is an API whose main reader is a language model. Judge every decision by whether a model can choose the right operation, call it correctly, recover from failure, and do no harm when it gets things wrong.

## Start with the versions

Three server APIs look alike and are not interchangeable, and the protocol changed incompatibly in revision `2026-07-28`. Before writing or judging code, read the manifest, lockfile, and imports:

| Evidence | Stack |
| --- | --- |
| `from mcp.server.fastmcp import FastMCP` | Official SDK 1.x |
| `from mcp.server import MCPServer` | Official SDK 2.x |
| `from fastmcp import FastMCP` | Standalone FastMCP (check its major version) |
| `from mcp.server import Server` or `mcp.server.lowlevel` | Low-level server (check the SDK major version) |

Then read [versions and SDKs](references/versions-and-sdks.md). Stay on the project's stack unless the user asks to migrate. If versions cannot be determined, say so before proposing code. APIs move quickly: for anything not shown in these references, check the installed package or the official documentation for that version instead of relying on memory.

## Select the mode

| Intent | Mode | Outcome |
| --- | --- | --- |
| Build a server | CREATE | Smallest working server, with tests and run instructions |
| Add a capability | EXTEND | New component that follows existing conventions and does not overlap existing tools |
| Improve structure, code, or contracts | REFACTOR | Same observable contract unless a change is approved |
| Review, assess, "is this safe?", or unclear intent | AUDIT | Findings with severity and evidence; no file edits |
| Reduce latency or tokens, improve tool selection | OPTIMIZE | Baseline, change, comparison |

An audit does not authorize fixes. In other modes, change only what the request covers.

## Workflow

1. **Gather evidence.** Entry point, registered tools, resources and prompts, transports, auth, external systems, tests, deployment files. When possible, list the tools through a client: the published schema is what the model sees, and it can differ from what the source suggests. Do not read secret values.
2. **Establish who calls what.** Which clients and protocol versions connect, local or remote, one user or many, which operations write or destroy. These decide transport, auth, and state design. Ask only when the answer would change the design and the project does not show it.
3. **Load only the references the task needs** (table below).
4. **Act by mode.**
   - CREATE: design the tool contracts first, then implement, then test.
   - EXTEND, REFACTOR, and OPTIMIZE: snapshot the current `tools/list` output first, outside the project unless it keeps snapshots, so contract changes are visible afterwards.
   - AUDIT: follow [audit](references/audit.md).
   - OPTIMIZE: measure first; report a gain only with a before and after.
5. **Verify through the protocol**, not only by calling Python functions: an in-memory client test, then the transport actually used.
6. **Report** what changed, which versions it targets, contract changes, what was verified, and what was not.

| Task | Reference |
| --- | --- |
| Pick an SDK, use version-specific APIs, migrate | [Versions and SDKs](references/versions-and-sdks.md) |
| Lay out a project, lifespan, config, async, databases and APIs | [Architecture](references/architecture.md) |
| Primitives, transports, protocol eras, state, progress, user input | [Protocol](references/protocol.md) |
| Name, scope, describe, type, or fix tools; reduce tokens | [Tool design](references/tool-design.md) |
| Auth, untrusted input, destructive operations, secrets | [Security](references/security.md) |
| Latency, pooling, caching, timeouts, retries, scaling | [Performance and resilience](references/performance-resilience.md) |
| Logs, metrics, traces | [Observability](references/observability.md) |
| Tests, Inspector, LLM tool-selection evaluation | [Testing and evaluation](references/testing-evaluation.md) |
| Containers, health, shutdown, releases | [Deployment](references/deployment.md) |
| Audit report format, severity, checklists | [Audit](references/audit.md) |

The references label protocol requirements **[Spec]**. Everything else is recommended practice that the project's own requirements may override; **[Optional]** marks techniques that need a specific justification.

## Guardrails

- Never write to stdout in a stdio server; it corrupts the protocol stream. Log to stderr.
- Tool annotations are hints to the client. Enforce authorization in server code on every call.
- Treat tool arguments, fetched content, and client-echoed state as untrusted, including when a well-behaved model produced them.
- Do not forward a client's token to a downstream API.
- Do not add a framework, database, cache, queue, or layer without a requirement that needs it. A single-file server is a valid design.
- Renaming or removing a tool or parameter, or tightening a schema, breaks callers. Get approval and plan the transition.
- Claim compatibility or a passing check only for what was run.
