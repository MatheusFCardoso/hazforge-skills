# Cross-cutting data architecture

Address a topic only when a requirement or risk calls for it, and tie the recommendation to that reason.

## Concurrency and transactions

Name each invariant that concurrent requests can break, then pick its protection: a constraint, an atomic conditional write, optimistic version checks (rare conflicts), or pessimistic locks (frequent conflicts or costly retries). State the isolation level needed and the anomaly it prevents; isolation names behave differently between engines. Plan retries and idempotency keys for operations clients may repeat. Avoid holding transactions open across external calls; where a database change must trigger one reliably, consider an outbox.

## Security and privacy

Classify sensitive data. Collect and keep the minimum. Specify least-privilege roles, encryption in transit and at rest, field-level protection where operators or backups must not see values (noting the effect on queries), password hashing instead of encryption, tenant isolation and how it is enforced, and secrets outside the data model. Flag legal questions for the user; do not declare compliance.

## Audit and traceability

Decide what must be answerable: who changed what, when, and why. Creation and update timestamps are not an audit trail. Use history tables or append-only records only for entities that need it, and protect them from the writers they audit.

## Retention and deletion

Define retention per data class from stated obligations. Choose hard delete, soft delete, anonymization, or archival, considering references, unique constraints, erasure requests, derived copies, indexes, and backups.

## Schema evolution

Prefer expand, migrate, contract: add compatibly, backfill, switch readers and writers, remove later. Name what old and new application versions must both tolerate during rollout, and how to roll back. Describe the plan; do not author migrations.

## Recovery and availability

Derive backup frequency and restore procedure from the tolerated data loss and downtime, and require restore tests. A replica is not a backup.
