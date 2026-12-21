# Error handling

Catch the smallest exception that permits recovery. Narrow the try block to the operation whose failure has that meaning. Translate errors at a boundary when the caller can act on the new meaning, and chain the original cause.

```python
class InvalidPort(ValueError):
    """The configured port must be an integer from 1 through 65535."""


def parse_port(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise InvalidPort("Expected an integer port") from exc
    if not 1 <= port <= 65535:
        raise InvalidPort("Port outside supported range")
    return port
```

Use a custom exception when callers benefit from distinguishing that failure. Use a bare raise to propagate the current exception unchanged. Protect cleanup with a context manager or finally, including on early return. Avoid a bare except, catch-and-pass, or returning a default for unexpected failures. Prefer an ordinary conditional for an expected branch when raising an exception adds no information.

[Python errors and exceptions](https://docs.python.org/3/tutorial/errors.html)
