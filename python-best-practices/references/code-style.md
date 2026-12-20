# Code style

Follow PEP 8 for naming and layout and PEP 257 for docstrings. Match local formatting settings. Name functions for their effects and values for their domain meaning. Document units, ownership, side effects, and exceptions when the signature leaves them unclear.

Keep branching shallow with guard clauses. Split a function when its parts have distinct reasons to change. Prefer plain functions and composition when combining behaviors. Apply SOLID to actual coupling, DRY to duplicated rules, KISS to the current implementation, and YAGNI to speculative extension points. Two similar expressions can represent rules that will change independently.

Use context managers for owned resources and an explicit encoding for a known text format. Let each call own its mutable state. A list or dictionary in a default argument persists across calls.

```python
from pathlib import Path


def read_title(path: Path) -> str:
    """Read the first line of a UTF-8 document, excluding its line ending."""
    with path.open(encoding="utf-8") as document:
        return document.readline().rstrip("\r\n")
```

Prefer a standard-library facility that meets the contract. Avoid a file-reader class with a factory and lifecycle methods when a single scoped read suffices.

[PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/)
