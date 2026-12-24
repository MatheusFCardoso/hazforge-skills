# Technology selection

## Categories

Evaluate only plausible candidates. "Fits" is a starting hypothesis to test against the requirements.

| Category | Fits | Watch for |
| --- | --- | --- |
| Relational | Related data, transactions, integrity, varied queries | Write scaling beyond one primary; very sparse or irregular shapes |
| Document | Self-contained aggregates read and written whole; varying shape | Cross-document invariants, joins, duplicated data drifting |
| Key-value | Lookup by known key, sessions, counters, caching | Queries by anything else; durability settings |
| Graph | Deep or variable-length traversals are the core workload | Bulk aggregation; smaller operational ecosystem |
| Time-series | High-rate timestamped appends, windowed aggregation, downsampling | Frequent updates; high series cardinality |
| Vector | Similarity search over embeddings | Recall versus latency, filtering, re-embedding, index memory |
| Columnar | Analytical scans and aggregations over large datasets | Point updates and transactional workloads |
| Embedded | Local, single-process, edge, or offline storage | Concurrent writers, network access, backup responsibility |

Categories overlap: many engines also handle documents, vectors, time series, or full-text search. A capability of the database already in use, or of a general-purpose one, is a candidate before any additional system. Object or file storage is the usual home for large binaries; keep their metadata and keys in the database.

## Method

1. Turn requirements into hard constraints (must meet) and weighted preferences.
2. Eliminate candidates that fail a hard constraint and say why.
3. Compare two or three survivors, including the simplest viable option, on: requirement fit, limitations and risks, cost, operational complexity, team familiarity, maturity and maintenance, ecosystem, and room to evolve, including how hard it is to leave.
4. Recommend one. State the deciding factors, the accepted trade-offs, and the measurable signals that would reopen the decision.

Prefer qualitative ratings with a reason over invented numeric scores. Estimate capacity with shown arithmetic (records times size times growth) and label inputs that are assumed. Do not quote prices, limits, or benchmarks from memory as facts.
