# Observability

Use the project's logging solution or the standard logging module. Let the application configure handlers, levels, and formatters. Libraries can emit events through a module logger. Reserve print for intentional command output so scripts consuming stdout keep a stable interface.

```python
import logging

logger = logging.getLogger(__name__)


def record_completion(request_id: str, processed: int) -> None:
    logger.info(
        "Import completed",
        extra={"request_id": request_id, "records_processed": processed},
    )
```

Use an approved opaque correlation ID. For production applications, prefer a structured formatter that emits the extra fields. Choose stable field names and avoid collisions with LogRecord attributes. Configure the formatter to handle events that lack optional fields.

Use DEBUG for diagnostic detail, INFO for normal milestones, WARNING for recoverable degradation, and ERROR for a failed operation. Use logger.exception inside an exception handler at the boundary responsible for reporting the failure, when the traceback is safe to emit. Avoid logging and rethrowing at every layer. Exclude credentials, raw payloads, and sensitive values in exception messages or traces. Add metrics when an aggregate question, such as failure rate, cannot be answered efficiently from individual events.

[Python logging cookbook](https://docs.python.org/3/howto/logging-cookbook.html)
