# Performance

Define the workload and the constraint first, such as peak memory for a large import or elapsed time per request. Profile representative inputs before making a substantial optimization. Separate time waiting for external I/O from time spent in Python. Compare the same workload and verify equivalent results after the change.

```python
from collections import Counter
from typing import Iterable, Mapping


def status_counts(statuses: Iterable[str]) -> Mapping[str, int]:
    return Counter(statuses)
```

For a one-pass stream of status names, this keeps one count per distinct name and consumes the input once. Turning the input into a list first would retain every item. When distinct keys can grow without bound, this aggregation still needs a memory budget. Use iterators or generators for one-pass pipelines and materialize data deliberately when callers require indexing or repeated traversal.

Match containers to access patterns. A set can speed up repeated membership tests when order and duplicates are irrelevant. Compare construction cost and memory as well as lookup time. Batch redundant reads or writes before adding concurrency. Cache only measured repeated work with defined keys, invalidation, size limits, and acceptable staleness. Favor clear code over unmeasured micro-optimizations.

[Python profilers](https://docs.python.org/3/library/profile.html) and [tracemalloc](https://docs.python.org/3/library/tracemalloc.html)
