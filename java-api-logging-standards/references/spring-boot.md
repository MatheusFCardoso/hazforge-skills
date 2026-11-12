# Spring Boot

## Decision matrix

| Version line | Initial approach | Caution |
|---|---|---|
| 2.x | SLF4J plus the existing backend; use a compatible JSON encoder only when already present or justified | Native structured logging introduced in Boot 3.4 is unavailable. Check Java, Logback/Log4j2, and encoder compatibility before choosing a version. |
| 3.0–3.3 | Preserve the existing backend and encoder, or configure a compatible one | Do not use `logging.structured.*` properties. |
| 3.4+ | Evaluate native structured logging (`ecs`, `gelf`, `logstash`, or a custom formatter) | A native format does not automatically satisfy the organization contract. |
| 4.x | Prefer native features confirmed in the effective version's documentation | Confirm property names and APIs; do not copy 3.x configuration blindly. |

The default starter uses Logback, but projects may use Log4j2 or bridges. Do not replace the backend when the current one can satisfy the contract.

## Detection

Read `pom.xml`, the parent/BOM, `build.gradle[.kts]`, version catalogs, and dependency locks. Look for `spring-boot-starter-logging`, exclusions, `log4j2`, `logstash-logback-encoder`, `logback-spring.xml`, `log4j2-spring.xml`, `logging.*`, `MDC`, `OncePerRequestFilter`, `WebFilter`, Micrometer Tracing, and OpenTelemetry. Distinguish MVC/Servlet from WebFlux.

## Implementation

- Boot 3.4+: `logging.structured.format.console=logstash` produces JSON, but compare the resulting keys with the contract. For exact names and types, use customization supported by the version or retain the existing encoder.
- Use MDC for cross-cutting context; event-specific fields should prefer the backend's supported structured API when available.
- In MVC, a `OncePerRequestFilter` can measure duration and log in `finally`; preserve asynchronous dispatch and guarantee a single emission.
- In WebFlux, use a `WebFilter`, reactive signals, and context propagation. Do not rely only on `ThreadLocal`, and do not block the event loop.
- Log the framework-resolved route; do not use `request.getRequestURI()` as a substitute for the parameterized route.
- Centralize exception logging at one boundary, such as a handler/advice or owning layer. Intermediate layers may propagate without repeating the stack trace.

The example in `../assets/spring/application-boot-3.4.properties` is a starting point for Boot 3.4+ and must be compared with the actual contract and ingestion pipeline.

## Official references

- [Spring Boot logging](https://docs.spring.io/spring-boot/reference/features/logging.html)
- [Structured logging in Spring Boot 3.4](https://spring.io/blog/2024/08/23/structured-logging-in-spring-boot-3-4/)

Open the documentation for the project's version before applying properties or APIs.
