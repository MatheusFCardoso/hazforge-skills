# Deployment and maintenance

## Pick the shape

| Shape | Use when | Delivery |
| --- | --- | --- |
| stdio package | One user, local resources | Versioned package run with `uvx` or `pipx`, or an installed entry point |
| Remote Streamable HTTP | Shared data or many users | Container or platform service behind TLS, with auth |

Do not containerize a local stdio server just because it can be done. If you do, the client must run it with `docker run -i` (no TTY), and it sees only mounted paths.

## Connecting a client

A CREATE task should end with how to register the server. Use absolute paths. For Claude Code:

```bash
claude mcp add --transport stdio orders -- /abs/path/.venv/bin/python /abs/path/server.py
```

Clients configured with JSON (for example a project `.mcp.json`) generally take this shape:

```json
{"mcpServers": {"orders": {"command": "/abs/path/.venv/bin/python", "args": ["/abs/path/server.py"], "env": {}}}}
```

For Codex, the form is `codex mcp add orders -- <command>`. Client syntax changes independently of the protocol: check the client's current [Claude Code](https://code.claude.com/docs/en/mcp) or [Codex](https://developers.openai.com/codex/mcp) documentation. Do not put secrets in a committed configuration file.

## Reproducible dependencies

Declare compatible ranges in `pyproject.toml` with an upper bound on the SDK major (`mcp>=2.4,<3`), and commit a lockfile (`uv lock`, or the project's tool). Build with the lock enforced (`uv sync --locked`). Update deliberately, with contract tests.

## Container

```dockerfile
# Check current tags; pin by digest for releases.
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS build
WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY . .
RUN uv sync --locked --no-dev --no-editable

FROM python:3.13-slim-bookworm
RUN useradd --system --uid 10001 app
COPY --from=build /app/.venv /app/.venv
USER 10001
EXPOSE 8000
ENTRYPOINT ["/app/.venv/bin/orders-mcp"]
```

`orders-mcp` is the project's own entry point. Inside a container it must listen on `0.0.0.0`, which removes the loopback protections: configure allowed hosts and origins, and auth ([security](security.md#network-exposure)). Add a `.dockerignore` for `.env`, `.git`, `.venv`, and local data. Never bake secrets into layers.

```yaml
services:
  orders-mcp:
    build: .
    ports: ["127.0.0.1:8000:8000"]
    environment:
      ORDERS_API_TOKEN: ${ORDERS_API_TOKEN:?set ORDERS_API_TOKEN}
    read_only: true
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    stop_grace_period: 30s
```

## Health

The protocol's `ping` no longer exists in the modern revision, so expose plain HTTP routes:

```python
from mcp.server import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse

mcp = MCPServer("orders")


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})
```

FastMCP has the same `custom_route` decorator. These routes bypass MCP authentication, so reveal nothing. Keep liveness free of dependencies; if readiness checks them, keep it cheap, time-bounded, and cached. A slim image has no `curl`: probe from the orchestrator or with a Python one-liner. Behind Host protection, make the probe's `Host` acceptable.

## Graceful shutdown

- Run the server as PID 1 (exec-form `ENTRYPOINT`) or under an init, so SIGTERM arrives.
- Let the ASGI server drain: stop accepting, wait for in-flight calls up to a limit shorter than the platform's kill timeout, then close pools in the lifespan.
- Long subscription streams will be cut; clients must reconnect.
- stdio: exit when stdin closes **[Spec]**.

## Remote configuration

- When mounting the server in another ASGI app, run its lifespan (FastMCP: pass `lifespan=mcp_app.lifespan`; SDK: run the session manager in the host lifespan), or requests fail.
- Configure the proxy to pass `Authorization` and `Mcp-*` headers, preserve `Host`, disable response buffering for event streams, and set idle timeouts longer than the longest call.
- Run more than one worker only after the [scaling checks](performance-resilience.md#horizontal-scaling).
- Keep the same settings schema locally and in production, and test the production-like configuration (auth on, real hostname) before release.

## Releases

Version the server with SemVer by its public contract: breaking tool or resource changes are major (minor before 1.0). Keep a changelog that names tool changes, set the server `version`, and record supported protocol revisions and tested clients. Deploy so that old and new instances can coexist, or drain first: a rolling update serves both contracts at once. Keep a rollback to the previous image and compatible stored state.

Sources: [SDK deployment](https://py.sdk.modelcontextprotocol.io/run/deploy/), [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/), [Compose reference](https://docs.docker.com/reference/compose-file/services/).
