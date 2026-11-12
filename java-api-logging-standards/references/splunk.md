# Splunk and transport

Separate the event produced by the application from collection, transport, and indexing. Preserve existing `index`, `source`, `sourcetype`, host, parsing, and extraction conventions; changes to those concerns belong to the observability platform.

## Scenarios

### Stdout in Docker/Kubernetes

Initial preference: JSON Lines on stdout, collected by infrastructure. The application does not know the Splunk endpoint or credentials. Check multiline handling, size limits, buffering, runtime rotation, and possible renaming of dotted keys.

### Files

Preserve existing path, rotation, retention, permissions, and forwarder policies. Do not introduce file output in containers without an operational requirement.

### OpenTelemetry Collector

Use the existing pipeline when available. Logs, traces, and metrics are distinct signals even when they share resource attributes. Document transformations, flattening, dropping/redaction, and mappings before and after the Collector.

### Direct HEC

Use only when expressly required and authorized. Evaluate TLS, token storage and rotation, connect/read/write/call timeouts, batching, backpressure, queueing, overflow policy, bounded retries, shutdown/flush, and outage behavior. Never version a token or disable certificate validation as a permanent solution.

For the Quarkiverse `quarkus-logging-splunk` extension, versions, coordinates, and properties vary. Current documentation includes sequential/parallel sending, batching, retries, asynchronous queues, overflow, and timeouts; confirm all of them in a version compatible with the project's BOM. A direct handler is not this skill's default.

## Splunk and dotted names

JSON preserves keys such as `service.name`, but searches, automatic extraction, CIM, transformations, or pipelines may handle them differently. Before changing names, capture an event in a controlled environment and confirm the resulting field. If the organization uses names without dots, maintain an explicit mapping at the boundary and do not silently change the contract.

## Official references

- [Splunk logging best practices](https://dev.splunk.com/enterprise/docs/developapps/logging/loggingbestpractices/)
- [Connect Java trace data with logs](https://help.splunk.com/en/splunk-observability-cloud/manage-data/instrument-back-end-services/instrument-back-end-applications-to-send-spans-to-splunk-apm/instrument-a-java-application/connect-trace-data-with-logs)
- [Quarkiverse Logging Splunk](https://docs.quarkiverse.io/quarkus-logging-splunk/dev/index.html)
