# OpenTelemetry and correlation

## Semantics

Use the semantic conventions from the stable version adopted by the project. The specification evolves; check status (`stable`, `development`, or `experimental`) and migrations before renaming attributes. In this contract, `http.request.method`, `http.route`, `http.response.status_code`, `service.name`, `service.version`, `deployment.environment`, `error.type`, and `db.*`/`messaging.*` attributes must retain OTel semantics when used.

`event.name` must be stable and contain no dynamic values. Completion logs complement spans; do not automatically duplicate every span attribute in every log.

## IDs

- Extract `trace_id` and `span_id` only from a valid span context.
- Trace ID: 32 lowercase hexadecimal characters; span ID: 16.
- Never generate a standalone trace ID merely to populate the field.
- Do not replace valid W3C context with `request_id`.
- If tracing is unavailable, omit `trace_id` and `span_id`; a local `request_id` may be used if it is already part of the architecture.

Java agents, Micrometer Tracing, and Quarkus instrumentation may inject IDs into MDC automatically, depending on version and configuration. Detect this before creating a filter or interceptor. Avoid competing propagation implementations.

## Asynchronous work

Test propagation in the executors, `CompletableFuture`, Reactor, Mutiny, messaging, and callbacks actually used. Raw `ThreadLocal` or MDC does not necessarily follow thread switches. Use the stack's context propagation mechanism and restore or clear context at the correct boundary.

## Official references

- [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [HTTP semantic conventions](https://opentelemetry.io/docs/specs/semconv/http/)
- [OpenTelemetry Java](https://opentelemetry.io/docs/languages/java/)
- [Quarkus OpenTelemetry tracing](https://quarkus.io/guides/opentelemetry-tracing)
