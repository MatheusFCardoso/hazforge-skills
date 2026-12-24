# Non-relational modeling

Start from a list of access patterns: operation, lookup key, filters, sort, result size, frequency, and consistency need. Every structure and index must serve one. Then decide, for each relationship:

- **Embed** when data is owned by the parent, read with it, bounded in size, and changed together.
- **Reference** when it is shared, grows without bound, changes independently, or is queried on its own.
- **Duplicate** only with a named source of truth, an update path, and tolerated staleness.

For partitioned stores, choose a key from the access patterns with high cardinality and even load; identify hot keys, cross-partition queries, and the cost of changing the key. Do not partition without a demonstrated need.

A flexible schema still has a contract: document fields, types, required values, validation rules, and how readers handle older shapes.

| Category | Define |
| --- | --- |
| Document | Collections, document shape, embedding or references, size growth, atomicity boundary, indexes |
| Key-value | Key pattern and namespace, value format, expiry, eviction, behavior on a miss or loss |
| Graph | Node labels, edge types and direction, properties, key traversals, supernode risk |
| Time-series | Measurement, tags versus fields, series cardinality, time granularity, downsampling, retention |
| Vector | Chunking unit, embedding model and dimension, distance metric, filter metadata, tenant isolation, index type, recall target, source linkage, re-embedding and deletion |
| Columnar | Fact grain, dimensions, sort and partition keys, load pattern, late or corrected data |
| Embedded | File location, concurrency model, schema versioning on upgrade, synchronization, backup, encryption |

For vector search, the source records remain authoritative; the index must be rebuildable. Do not fix a dimension or metric before the embedding model is chosen, and propose measuring recall and latency on representative queries instead of assuming them.

Show structures with short illustrative examples or field tables. Use a diagram only when relationships are clearer drawn.
