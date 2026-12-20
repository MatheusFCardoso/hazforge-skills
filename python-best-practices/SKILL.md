---
name: python-best-practices
description: Create, maintain, review, and refactor Python scripts, libraries, and applications. Use when making or assessing Python implementation, packaging, testing, or runtime decisions within a project's supported Python versions.
---

# Python Best Practices

Start with the behavior the caller needs. For a review, report concrete findings with locations, consequences, and a way to verify each fix. Edit files only when the request calls for changes.

## Workflow

1. Inspect the relevant entry points, callers, tests, packaging metadata, tool configuration, and CI matrix. Identify the minimum supported interpreter and the commands CI actually runs. A developer's installed interpreter alone does not establish support.
2. Follow explicit user instructions, project requirements, and established conventions before applying defaults from this skill. Resolve conflicting compatibility requirements before making a breaking change.
3. Select only the references needed for the current decision. For a fix, reproduce the behavior with a focused example or existing test. For a refactor, capture the behavior that must survive.
4. Make the smallest coherent change. Exercise the public entry point, then run the relevant project checks. Report what ran, what failed or was skipped, and the resulting limits on confidence.

| Decision | Reference |
| --- | --- |
| Simplify a function, name a concept, or manage a resource | [Code style](references/code-style.md) |
| Describe an interface or narrow external data | [Type hints](references/type-hints.md) |
| Choose a package layout or break an import cycle | [Project structure](references/project-structure.md) |
| Declare, lock, or update dependencies | [Dependency management](references/dependency-management.md) |
| Recover from or translate a failure | [Error handling](references/error-handling.md) |
| Select test boundaries and cases | [Testing](references/testing.md) |
| Handle untrusted input, credentials, or external commands | [Security](references/security.md) |
| Investigate latency or memory use | [Performance](references/performance.md) |
| Coordinate concurrent work and cancellation | [Concurrency](references/concurrency.md) |
| Choose log events, levels, and correlation fields | [Observability](references/observability.md) |

## Tools and permissions

Reading this skill requires no packages, network access, or service credentials. Keep the project's toolchain. For new projects, consider uv for environments and dependencies, Ruff for linting and formatting, mypy for static type checks, pytest for tests, and pytest-cov for coverage. Consider Bandit for static security checks and pip-audit for dependency advisories. All are optional. Check project permissions before fetching packages, querying an external advisory service, or running checks against live resources.

## Guardrails

- Respect the minimum Python version across syntax, standard-library APIs, and dependencies. Preserve project conventions.
- Obtain authorization before introducing a framework, changing a public contract, or performing a destructive operation.
- Justify each new dependency against the standard library and existing packages. Keep architecture proportional to the problem and refactoring within the requested scope.
- Keep regression tests. Never remove a test to make the implementation pass or suppress a lint or typing rule to hide a defect.
- Keep sensitive data out of code, fixtures, logs, and review output. Claim a check passed only after observing its result.

## Final check

- [ ] Does the change satisfy the requested behavior through existing entry points, including relevant failure paths?
- [ ] Are public contracts, supported versions, and project tooling accounted for?
- [ ] Are the diff and dependency changes scoped and justified?
- [ ] Does the report distinguish verified behavior from assumptions and skipped checks?
