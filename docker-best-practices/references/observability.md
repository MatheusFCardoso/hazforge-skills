# Observability

Keep application containers compatible with external collection without requiring a vendor or installing an agent in each container.

## Logs

Prefer application logs on stdout/stderr. Preserve structured logs and configurable levels when already supported. Avoid secrets, tokens, personal data, and sensitive request bodies in both application and build output. Container configuration cannot turn an unstructured application into structured logging by itself.

Check the effective daemon or service logging driver. For `json-file`, configure bounded `max-size` and `max-file` values from the retention and disk budget. Docker's `local` driver provides rotation by default; confirm the chosen driver's supported options. Do not copy arbitrary retention numbers into production. Excessive logging and blocking backpressure can exhaust disk or affect latency; select delivery behavior deliberately.

## Probes, metrics, and shutdown

Use existing health endpoints or application-native probe commands. Distinguish readiness to receive work from liveness and dependency health. Compose has one container health status rather than a full orchestrator readiness contract. A check must run using executables in the runtime image, with a meaningful timeout and startup allowance.

Expose existing metrics only to the intended network. Record their real port, path, authentication, and scraping requirements; do not invent `/metrics` or `/health`. Reuse OpenTelemetry configuration only if the application already supports it or code changes are authorized. Container environment variables alone do not instrument arbitrary programs.

Verify stdout flush, signal delivery, in-flight work draining, telemetry flushing, and exit before the configured stop deadline. Test these effects only when starting the application is authorized.

## Collector choices

| Existing ecosystem | Possible external integration |
| --- | --- |
| Grafana | Alloy collects/forwards telemetry; Loki receives logs |
| Prometheus | Scrape an existing supported metrics endpoint |
| OpenTelemetry | Collector receives supported OTLP telemetry |
| Splunk | Existing forwarder, collector, or approved ingestion route |
| Elasticsearch | Existing collection pipeline and authorized index destination |

These are integration choices, not required dependencies. Collector sidecars or separate services are separate operational components with their own resource, storage, secret, and network requirements. Do not add them or change application code solely for observability without authorization.

Sources: [Docker logging](https://docs.docker.com/engine/logging/), [logging drivers](https://docs.docker.com/engine/logging/configure/), [local driver](https://docs.docker.com/engine/logging/drivers/local/), [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/).
