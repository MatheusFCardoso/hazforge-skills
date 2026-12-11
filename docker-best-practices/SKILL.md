---
name: docker-best-practices
description: Create, optimize, audit, and refactor Dockerfiles, Docker Compose configurations, and dockerignore files across application stacks. Use for container image selection, build efficiency, runtime hardening, and production readiness.
---

# Docker Best Practices

Produce the smallest maintainable image that satisfies the application's compatibility, security, and operational needs. Preserve application behavior and deployment contracts. Size alone never justifies a compatibility or security regression.

## Select the mode

| Intent | Mode | Outcome |
| --- | --- | --- |
| Containerize a project | CREATE | Dockerfile, dockerignore, and Compose when needed |
| Improve size, cache, or resource use | OPTIMIZE | Compatible improvements with measured comparisons when available |
| Review, inspect, assess readiness, or unclear intent | AUDIT | Evidence and prioritized findings; no file edits |
| Correct or modernize existing containers | REFACTOR | Minimal authorized changes preserving deployment behavior |

An audit request does not authorize fixes. In other modes, modify only what the request authorizes. Do not change application architecture or code just to enable containerization or observability without authorization.

## Establish evidence first

Inspect manifests, wrappers, lockfiles, source entrypoints, existing Docker files, configuration, CI/CD, and deployment documentation. Identify:

- Language and framework versions, package manager, lockfiles, build commands, artifacts, entrypoint, and runtime arguments.
- Runtime and native dependencies, libc requirements, CPU architecture, and deployment platform.
- Listening addresses and ports, existing health endpoints, environment variable names, external services, and persistent storage.
- Existing image constraints, CI build contexts, runtime users, writable paths, resource measurements, and shutdown behavior.

Do not read secret values when names and references suffice. Never invent ports, endpoints, commands, image tags, memory budgets, or application requirements. Report missing evidence and defer dependent decisions when an assumption could break the application.

## Load references only as needed

| Task | Reference |
| --- | --- |
| Select or change a base image | [Image selection](references/image-selection.md) |
| Create or review a Dockerfile and dockerignore | [Dockerfile standards](references/dockerfile-standards.md) |
| Configure services or Compose overrides | [Compose standards](references/compose-standards.md) |
| Audit, harden, handle secrets, scan, or validate | [Security standards and validation](references/security-standards.md) |
| Improve size, cache, or build time | [Build optimization](references/build-optimization.md) |
| Logs, probes, metrics, or shutdown | [Observability](references/observability.md) |
| Assess production readiness | [Production checklist](references/production-checklist.md) |

Load only relevant stack references: [Java](references/stacks/java.md), [Node.js](references/stacks/nodejs.md), [Python](references/stacks/python.md), [Go](references/stacks/go.md), [Rust](references/stacks/rust.md), or [frontend](references/stacks/frontend.md). Other stacks use the general standards; do not force them into these examples.

## Apply and verify

1. Establish project evidence and load relevant references.
2. Choose compatible images; verify exact tags and supported architectures from the publisher or registry. Record unresolved verification when offline.
3. Make scoped changes in CREATE, OPTIMIZE, or REFACTOR. Start from existing configuration; use the [Dockerfile](assets/templates/Dockerfile.template), [Compose](assets/templates/compose.yaml.template), and [dockerignore](assets/templates/.dockerignore.template) templates only when useful. Replace documented placeholders before validation.
4. Run [scripts/validate.sh](scripts/validate.sh) against the target project; see the security reference for its interface, coverage, exit codes, and optional checks. It never installs tools or starts applications.
5. Run builds, runtime smoke tests, scans, or measurements only when the environment and existing authorization permit their effects. Starting containers, publishing images, or changing Docker resources requires authorization; the validator cannot grant it.
6. Report mode, project evidence, files changed, image decisions, validation executed versus skipped, limitations, and remaining actions. Audit findings use the security reference's report format. Report optimization metrics only when measured under comparable conditions.

Keep credentials out of files, image layers, reports, and logs. Never weaken TLS verification or execute unverified remote installation scripts. Use official documentation for the project's effective versions; links are starting points, not proof that a feature exists in an older release.
