# Performance and resilience

Measure before changing: latency per tool (p50, p95), downstream time, payload size, error rate, and calls per completed user task. The last one often matters most, because each extra call costs a model turn.

## Where the time goes

| Symptom | Likely cause | Fix |
| --- | --- | --- |
| Everything slows when one tool runs | Blocking call on the event loop | Async client, or run it on a thread |
| Slow first and every call | Client or pool created per call | Create once in the lifespan |
| Latency grows with result size | N+1 queries, oversized payload | Batch, join, project fields, paginate |
| Model calls one tool many times | Tool too fine-grained | Accept a bounded list, or return the joined view |
| Same call repeated | Result unclear or incomplete | Make the result state what it covers and what to do next |

## Concurrency and pools

Run independent I/O concurrently with `asyncio.TaskGroup` (3.11+), and bound fan-out:

```python
import asyncio
from collections.abc import Awaitable, Callable


async def fetch_all(
    ids: list[str], fetch: Callable[[str], Awaitable[dict]], concurrency: int = 8
) -> list[dict]:
    limit = asyncio.Semaphore(concurrency)

    async def one(item_id: str) -> dict:
        async with limit:
            return await fetch(item_id)

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(one(item_id)) for item_id in ids]
    return [task.result() for task in tasks]
```

One failure cancels the rest and raises an `ExceptionGroup`; if partial results are acceptable, catch per item and report which failed. Also bound the input list in the tool's schema.

Size pools from the downstream's limit divided by the number of instances, and set an acquisition timeout so saturation fails quickly with a clear error instead of queueing forever.

## Timeouts and cancellation

Give every network and database call a timeout, and the whole tool a deadline shorter than the client's:

```python
import asyncio
from collections.abc import Awaitable, Callable


async def with_deadline(operation: Callable[[], Awaitable[str]], seconds: float = 20) -> str:
    try:
        async with asyncio.timeout(seconds):
            return await operation()
    except TimeoutError:
        raise RuntimeError("Timed out. Narrow the date range and try again.") from None
```

In a tool raise the framework's `ToolError` so the message reaches the model. FastMCP also offers `@mcp.tool(timeout=...)`. A timeout cannot interrupt a running thread: set the driver's own statement or socket timeout. After a timeout on a write the outcome is unknown; say so and provide a way to check it.

## Retries and circuit breakers

Retry only transient failures (connect errors, 429, 502, 503, 504) of operations that are safe to repeat: reads, or writes carrying an idempotency key. Use few attempts, exponential backoff with full jitter, honor `Retry-After`, and stay within the tool deadline. Retry at one layer only; client, SDK, and server retries multiply.

```python
import asyncio
import random
from collections.abc import Awaitable, Callable


class Transient(Exception):
    """A failure that is safe to retry."""


async def retry(call: Callable[[], Awaitable[str]], attempts: int = 3, base: float = 0.2) -> str:
    for attempt in range(attempts - 1):
        try:
            return await call()
        except Transient:
            await asyncio.sleep(random.uniform(0, base * 2**attempt))
    return await call()
```

**[Optional]** Add a circuit breaker when a failing dependency would otherwise tie up pools or incur cost across many requests, and timeouts plus limits are not enough. Use a maintained library the project accepts.

## Caching

Cache only when data is read much more than it changes and staleness has a stated bound.

- Key on every input that changes the answer, including tenant, user permissions, and locale.
- Define invalidation: TTL, explicit eviction on write, or a version in the key. Bound the size.
- `functools.lru_cache` has no expiry, is per process, and on an `async def` caches the coroutine, not the value.
- For protocol-level caching of list and read results, SDK 2.x takes `cache_hints` and FastMCP `cache_ttl` and `cache_scope`. Keep per-user results `private`.
- Never cache the result of a write, or an authorization decision longer than revocation can tolerate.

## Payloads and resources

Bound pages, total characters, and request bodies (both HTTP stacks default to 4 MiB). Stream or link large files instead of loading them. Release connections, files, and temporary data in `finally` or context managers, including on cancellation.

## Horizontal scaling

Make any instance able to serve any request:

- Keep workflow state in a shared store behind explicit handles.
- Legacy-era clients need `stateless_http=True` or sticky routing with more than one worker.
- Share the request-state key across instances if tools elicit input.
- Move rate limits, idempotency records, caches that must agree, and subscription fan-out (SDK `SubscriptionBus`) out of process memory.

Long work belongs in a job queue with a status handle. **[Optional]** Add queues, Redis, or multiple instances only for a measured or stated need.

Sources: [asyncio tasks](https://docs.python.org/3/library/asyncio-task.html), [HTTPX-compatible timeouts and pools](https://www.python-httpx.org/advanced/timeouts/), [FastMCP HTTP deployment](https://gofastmcp.com/docs/deployment/http).
