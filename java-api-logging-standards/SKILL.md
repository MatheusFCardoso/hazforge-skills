---
name: java-api-logging-standards
description: Audit, plan, implement, migrate, validate, and explain structured JSON logging in Spring Boot or Quarkus Java APIs, with OpenTelemetry correlation and decoupled Splunk integration. Use for Java API logging standardization; do not use to administer Splunk infrastructure or for non-Java observability stacks.
---

# Java API Logging Standards

Standardize logs with the smallest change compatible with the project. Preserve existing versions, libraries, ingestion conventions, and public contracts. Never assume that a property or API exists without confirming the effective version in the build and the corresponding official documentation.

## Choose the mode

- `audit` (default): inspect and report without editing files.
- `plan`: propose minimal changes, dependencies, and tests without editing.
- `apply`: implement only when the request authorizes changes.
- `validate`: check configuration and events against the contract.
- `migrate`: adapt an existing logging implementation while preserving behavior and compatibility.
- `explain`: explain the current configuration and its implications.

If intent is ambiguous, use `audit`. Requests to analyze, review, or explain do not authorize `apply`.

## Required diagnosis

Before proposing or editing, determine from repository evidence:

1. Java and framework versions, including resolved versions; Maven or Gradle and relevant modules.
2. Servlet/MVC, WebFlux, or Quarkus REST/RESTEasy/reactive API model; runtime and packaging.
3. Logging facade and backend, encoders/formatters, appenders/handlers, and environment-specific configuration.
4. MDC, filters/interceptors, exception handling, and the current HTTP logging emission point.
5. Micrometer Tracing, OpenTelemetry, W3C Trace Context, and existing observability libraries.
6. Docker/Kubernetes, stdout/files, and evidence of a forwarder, Collector, or HEC/Splunk.
7. Current format, already indexed fields, and possible sensitive data.

Inspect build files, lockfiles/version catalogs, configuration, code, and tests. Do not read secret values; property names and environment-variable references are normally sufficient. If the resolved version cannot be determined offline, record the uncertainty and do not invent a configuration.

## Load only what is needed

Read [references/logging-contract.md](references/logging-contract.md) for any mode that evaluates or produces events.

- Spring Boot: [references/spring-boot.md](references/spring-boot.md).
- Quarkus: [references/quarkus.md](references/quarkus.md).
- Correlation/tracing: [references/opentelemetry.md](references/opentelemetry.md).
- Splunk, stdout, files, Collector, or HEC: [references/splunk.md](references/splunk.md).
- Fields, bodies, exceptions, or user data: [references/security.md](references/security.md).
- Migration: [references/migration.md](references/migration.md).
- Testing or validation: [references/testing.md](references/testing.md).

Consult current official documentation whenever the task depends on a version, property, extension, or API. Links in the references are starting points, not substitutes for checking the project's version line.

## Implementation decisions

- Reuse existing logging and tracing before adding components.
- Prefer JSON Lines on stdout for containers. Preserve file output and rotation when they are existing requirements.
- Separate event generation from collection, transport, and indexing. Do not configure Splunk or HEC without understanding the infrastructure and obtaining explicit authorization.
- Use a parameterized route, never a full URL or query string, in HTTP logs.
- Emit at most one completion event per request when that policy is adopted.
- Do not block event loops with serialization, I/O, or log transport.
- Do not generate a `trace_id` to simulate tracing. Preserve valid context and treat `request_id` as complementary correlation.
- Clear or restore MDC at request boundaries and preserve context in asynchronous flows.
- Do not log the same exception at multiple layers. HTTP 4xx does not automatically imply `ERROR`.
- Do not replace the backend, force an upgrade, or change the API's public response solely to standardize logs.

## Workflow by mode

In `audit`, report stack evidence, compliant items, gaps, risks, uncertainties, and prioritized recommendations.

In `plan`, add affected files, compatibility, strictly necessary dependencies, testing strategy, and rollback.

In `apply` or `migrate`:

1. Make minimal, localized changes.
2. Adapt names and format to existing ingestion, or document the mapping.
3. Add success, failure, concurrency, and asynchronous tests when the affected code requires them.
4. Run tests and the validator when captured JSONL is available.
5. Report files, dependencies, configuration, decisions, results, pending work, risks, and rollback.

In `validate`, run as applicable:

```bash
python3 scripts/validate_logging.py path/to/events.jsonl
```

The script runs locally, uses only the standard library, and sends no data. Treat errors as compliance failures; do not adjust events merely to hide failures.

## Boundaries

Do not read credentials unnecessarily, send code or logs to third parties, execute remote commands, install unknown packages, delete logs, disable auditing, or change a real Splunk environment without authorization. Never place HEC tokens in versioned files. Stop before any external mutation that requires new authorization.
