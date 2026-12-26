# Observability

Follow the project's existing logging and telemetry stack. For each tool call an operator should be able to answer: who called, which tool, how long, what outcome, and what happened downstream.

## Logs

- Log to **stderr** (or a file or collector). In stdio servers, stdout belongs to the protocol **[Spec]**: one stray `print`, banner, or library log there breaks the connection. Check dependencies too.
- Emit structured events with stable names: tool, outcome, duration, error type, correlation ID, principal reference.
- Protocol logging to the client is deprecated; do not build operations on it.
- Do not log tokens, authorization headers, credentials, full arguments, or full results by default. Log IDs, sizes, and counts, or an explicit allow-list of safe fields.

```python
import json
import logging
import sys
import time
from collections.abc import Awaitable, Callable

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(message)s")
log = logging.getLogger("orders_mcp")


async def observed(tool: str, request_id: str, call: Callable[[], Awaitable[str]]) -> str:
    start = time.perf_counter()
    outcome = "error"
    try:
        result = await call()
        outcome = "ok"
        return result
    finally:
        log.info(json.dumps({
            "event": "tool_call",
            "tool": tool,
            "request_id": request_id,
            "outcome": outcome,
            "duration_ms": round((time.perf_counter() - start) * 1000, 1),
        }))
```

Apply this once, in middleware (`MCPServer(middleware=[...])`, FastMCP `add_middleware`), not by repeating it in each tool. Remember that a tool failure can return normally at the protocol level with `isError: true`; count those as errors.

## Correlation

A JSON-RPC request ID is unique only within a client's conversation, so it does not identify a request across clients or services. Use the trace ID as the correlation ID; without tracing, generate a UUID per call, include it in every log line, and send it to downstream services.

## Metrics

Per tool: call count, error count by category, duration histogram, result size, and in-flight calls; plus pool saturation, downstream latency, and rate-limit rejections. Keep labels low-cardinality: tool name and error type, never IDs or arguments.

## Tracing with OpenTelemetry

SDK 2.x and FastMCP 4 are instrumented with the OpenTelemetry API. It does nothing until the application configures an SDK and exporter, and configuration belongs in the application or the `opentelemetry-instrument` launcher, not in library code. Check what the framework already emits before adding spans, to avoid duplicates.

- **[Spec]** Trace context travels in the request's `_meta` (`traceparent`, `tracestate`, `baggage`), which also works over stdio.
- The MCP semantic conventions are in **Development** status and now live in the [GenAI conventions repository](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/mcp/README.md). Names such as `mcp.method.name`, `gen_ai.tool.name`, and `mcp.server.operation.duration` may change; pin versions and do not hard-code dashboards without noting it.
- Recording tool arguments or results in spans is opt-in and usually sensitive.
- Add child spans around database and HTTP calls through the usual instrumentation libraries.
- In stdio servers, never use a console exporter: it writes to stdout by default.
- Sample, and set the service name and version, so releases can be compared.

Export through OTLP to a collector and let the collector feed the platform in use (for example Grafana, Datadog, Splunk, or Azure Monitor). That keeps the server vendor-neutral and gives one place to redact.

Sources: [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/), [FastMCP telemetry](https://gofastmcp.com/docs/servers/telemetry), [Python logging](https://docs.python.org/3/library/logging.html).
