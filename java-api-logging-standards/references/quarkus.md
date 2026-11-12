# Quarkus

## Decision matrix

| Version line | Initial approach | Caution |
|---|---|---|
| 2.x | JBoss Logging/Log Manager and a version-compatible JSON extension | Use archived documentation and coordinates/configuration for the 2.x line. |
| 3.x | Use `quarkus-logging-json` when appropriate; preserve JBoss Log Manager | Properties from the current release may not exist in older 3.x versions. |

Do not apply Logback configuration to a Quarkus project based on JBoss Log Manager. `quarkus-logging-splunk` is a Quarkiverse extension and should be evaluated only when direct HEC integration is an explicit requirement.

## Detection

Read the BOM/platform version, build tool, and extensions. Look for `quarkus-logging-json`, `quarkus-logging-splunk`, OpenTelemetry, REST/RESTEasy Reactive, JAX-RS/Vert.x filters, `org.jboss.logging.Logger`, `org.jboss.logmanager.MDC`, SLF4J MDC, and profile-specific `quarkus.log.*` settings.

## Implementation

- Use compact JSON in production; pretty-printing breaks JSON Lines for many parsers.
- The current 3.x line provides `quarkus.log.console.json.*`, additional fields, key overrides/exclusions, and nested or flattened MDC. Confirm each property in the effective version.
- Use an HTTP filter appropriate for the REST stack and log once at completion. Avoid expensive serialization or blocking I/O on the event loop.
- Current Quarkus versions provide MDC propagation designed for reactive and asynchronous contexts; verify behavior in the version in use. Always remove or restore values added at the request boundary.
- Capturing the parameterized route may require framework- and version-specific APIs. If unavailable, document the gap; do not record a path containing IDs as `http.route`.

The example in `../assets/quarkus/application-quarkus-3.properties` applies to a 3.x version that supports the shown properties; verify it against the versioned guide before copying.

## Official references

- [Quarkus logging](https://quarkus.io/guides/logging/)
- [Quarkus OpenTelemetry tracing](https://quarkus.io/guides/opentelemetry-tracing)
- [Quarkiverse Logging Splunk](https://docs.quarkiverse.io/quarkus-logging-splunk/dev/index.html)
