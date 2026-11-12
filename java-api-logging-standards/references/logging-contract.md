# Logging contract v1

Use JSON Lines: one compact, valid JSON object per line, without pretty-printing. The contract is framework-independent. Dotted names are literal top-level keys; confirm whether the Splunk pipeline preserves or normalizes them.

## Fields

| Field | Type | Requirement | Semantics |
|---|---|---|---|
| `schema.version` | string | always | Contract version, currently `1.0`. |
| `timestamp` | string | always | RFC 3339/ISO 8601 in UTC, ending in `Z`. |
| `level` | string | always | `TRACE`, `DEBUG`, `INFO`, `WARN`, or `ERROR`. |
| `service.name` | non-empty string | always | Stable service name. |
| `deployment.environment` | non-empty string | always | Runtime environment, without secrets or pod identifiers. |
| `event.name` | string | always | Stable lowercase name with dot-separated segments. |
| `message` | non-empty string | always | Human-readable summary; attributes carry searchable values. |
| `trace_id` | 32 lowercase hex characters | when a valid span exists | W3C/OpenTelemetry ID without prefixes. |
| `span_id` | 16 lowercase hex characters | when a valid span exists | Required together with `trace_id`. |
| `request_id` | string | when adopted | Local correlation; does not replace tracing. |

### HTTP

For `http.request.completed` and `http.request.failed`, require `http.request.method` (uppercase string), `http.route` (parameterized template), `http.response.status_code` (integer from 100 to 599), and `duration_ms` (finite non-negative number). Do not include a query string, full URL, body, or identifying path segments in the route.

### Errors

Events ending in `.failed` or using level `ERROR` require a non-empty `error.type`. Use `error.code` for a stable domain code and `error.message` only after sanitization. `error.stack` is opt-in by environment or policy and may contain sensitive data.

### Extensions

- `service.version`: deployed version.
- `business.operation.name`, `business.result`: low-cardinality operation and result.
- `server.address`, `server.port`, `network.protocol.version`: when useful and permitted.
- `db.system`, `db.operation.name`, `db.namespace`: without statements or values by default.
- `messaging.system`, `messaging.destination.name`, `messaging.operation.name`.
- `external.system`, `external.operation`, `external.duration_ms`: custom organization fields.
- `async.operation.name`: custom organization field.

Reuse stable OpenTelemetry conventions when their semantics match. Document organization-specific fields and do not present them as OTel conventions. `duration_ms`, `request_id`, `schema.version`, `business.*`, `external.*`, and `async.*` are custom fields in this v1 contract.

## Events and levels

Names do not contain IDs or dynamic values. Examples: `http.request.completed`, `http.request.failed`, `business.operation.completed`, `business.operation.failed`, `external.request.failed`, and `database.operation.failed`.

- `TRACE`: extremely detailed diagnostics, disabled in production by default.
- `DEBUG`: temporary or controlled technical context.
- `INFO`: expected operation or relevant operational milestone.
- `WARN`: degradation or an unexpected but still handled condition.
- `ERROR`: a real failure that requires investigation.

Validation, authentication, authorization, business-rule, and not-found outcomes may be `INFO` or `WARN` depending on policy and expectations; do not promote every 4xx response to `ERROR`. Timeouts and unavailable dependencies are normally `WARN` when handled and `ERROR` when they cause a relevant operational failure.

## Evolution

Adding an optional field is compatible. Making a field required, renaming or removing it, or changing its type or semantics requires a new contract version and migration period. Preserve existing dashboards, alerts, `index`, `source`, `sourcetype`, and field extractions, or provide an explicit mapping.

## Example

```json
{"schema.version":"1.0","timestamp":"2026-11-10T14:25:30.123Z","level":"INFO","service.name":"orders-api","service.version":"2.7.1","deployment.environment":"production","event.name":"http.request.completed","message":"HTTP request completed","trace_id":"4bf92f3577b34da6a3ce929d0e0e4736","span_id":"00f067aa0ba902b7","http.request.method":"GET","http.route":"/orders/{orderId}","http.response.status_code":200,"duration_ms":18.4}
```
