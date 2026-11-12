# Safe migration

## Diagnose

Inventory formats, fields and types, event names, levels, appenders/handlers, rotation, sampling/filters, MDC, tracing, transport, and consumers such as dashboards, alerts, and saved searches. Identify what emits events and what only transports them.

## Plan

Choose the smallest change that closes the gap. Avoid combining a framework upgrade, backend replacement, and contract migration in one step without necessity. For incompatible changes, version the contract and define a dual-read or transformation window; use dual writing only when volume, cost, and duplication are accepted.

Include:

- old field to new field mapping, type, and transformation;
- `index`, `source`, `sourcetype`, and query compatibility;
- gradual deployment strategy and observability of the pipeline itself;
- acceptable volume, latency, and loss thresholds;
- rollback that restores configuration and dependencies without deleting logs.

## Implement

Preserve existing events first, then add compatible fields. Remove legacy behavior only after validating consumers. Do not reduce levels, suppress errors, or discard stack traces merely to reduce cost without an explicit operational decision.

## Verify

Compare before-and-after samples, counts by event/level/status, cardinality, average and p95 size, parsing rate, trace-log correlation, and critical dashboards and alerts. Run a load test if the encoder, appender, handler, or per-request path changed.
