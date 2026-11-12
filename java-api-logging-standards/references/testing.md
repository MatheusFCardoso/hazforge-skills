# Testing and validation

## Minimum test pyramid

1. Unit tests for normalization, severity, sanitization, and exception mapping.
2. Integration tests that capture actual backend output and validate every line as JSON.
3. HTTP tests for success, expected 4xx, internal error, and dependency timeout/failure.
4. Concurrent tests for MDC isolation and asynchronous tests for context propagation and cleanup.
5. Load tests when serialization, asynchronous appenders/handlers, or transport changes.

Assert invariants rather than textual field order: one completion event per request, parameterized route, typed status and duration, valid trace/span pairs, no secrets, and no cross-request contamination.

## Included validator

```bash
python3 scripts/validate_logging.py events.jsonl
cat events.jsonl | python3 scripts/validate_logging.py -
```

It accepts a JSONL file or stdin, validates contract v1, and returns `0` only when every non-empty line passes. Use `--allow-stack` only when policy permits `error.stack`; this does not make the content safe.

The secret detector is conservative and limited to common patterns. Review synthetic samples and the field allowlist; never copy real sensitive logs into a fixture.

## Frameworks

- Spring Boot: capture output from the actual appender or encoder; test MVC or WebFlux as applicable and asynchronous dispatch when present.
- Quarkus: use the test profile and capture the actual handler; cover reactive REST, Mutiny/context propagation, and native mode only when they are part of the deliverable.
- Splunk/Collector: for ordinary tasks, validate the envelope locally. External integration testing requires infrastructure, authorization, and synthetic data.
