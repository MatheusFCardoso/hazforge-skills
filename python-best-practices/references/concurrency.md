# Concurrency

Keep sequential execution when it meets the requirement. Identify what occupies each worker. For I/O waits, use asyncio with awaitable clients or bounded threads for synchronous clients. For CPU-heavy Python code on a GIL-enabled CPython build, evaluate processes and account for serialization and startup cost. Check the actual interpreter, build, and whether native work releases the GIL before choosing workers.

For example, on Python 3.11+ the caller can give two independent async reads a shared deadline and own both tasks until completion.

```python
import asyncio
from collections.abc import Awaitable, Callable


async def read_pair(read: Callable[[str], Awaitable[bytes]]) -> tuple[bytes, bytes]:
    async with asyncio.timeout(5):
        async with asyncio.TaskGroup() as group:
            left = group.create_task(read("left"))
            right = group.create_task(read("right"))
    return left.result(), right.result()
```

TaskGroup waits for its children and cancels siblings when a child fails with an ordinary exception. Let cancellation propagate after cleanup. For earlier runtimes use the project's supported task-management pattern, including awaiting cancelled tasks. A deadline relies on cooperative cancellation. Blocking I/O in the event loop can prevent it from firing on time.

Limit in-flight work and queued inputs for large batches. Prefer per-worker state or message passing. Protect shared read-modify-write operations with the appropriate lock and acquire multiple locks in a consistent order. Avoid holding a lock while waiting on work that needs it. Cancelling an await does not forcibly stop a running worker thread. Give blocking operations their own timeouts.

[asyncio tasks and cancellation](https://docs.python.org/3/library/asyncio-task.html)
