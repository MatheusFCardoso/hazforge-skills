# Type hints

Annotate public contracts and internal boundaries where types clarify decisions. Match the oldest supported syntax and imports. For example, the dedicated type alias statement requires Python 3.12. Verify backports already in use before adding one for a spelling change.

Accept the narrowest set of required operations and describe the actual return value. Use a Protocol for behavior shared across unrelated implementations, a TypedDict for a known dictionary shape, and a dataclass for a record the program owns. Use a type alias for a repeated domain type and generics when a relationship between input and output matters.

```python
from typing import Sequence, TypeVar

T = TypeVar("T")


def first(items: Sequence[T]) -> T:
    """Return the first item. An empty sequence raises IndexError."""
    return items[0]
```

Here the caller retains the element type. Avoid Any when object plus explicit narrowing suffices. Treat parsed JSON as external data and check keys and values before constructing a typed record. An annotation, TypedDict declaration, or cast alone performs no runtime validation. Skip generics and protocols when a concrete type already expresses the contract.

[Python typing documentation](https://docs.python.org/3/library/typing.html)
