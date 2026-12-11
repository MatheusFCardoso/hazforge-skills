# Production readiness checklist

Use PASS, FAIL, NOT APPLICABLE, or NOT VERIFIED for every item. Record evidence and next action; a recommendation or a template is not evidence of passing. NOT VERIFIED is never an approval. Mark NOT APPLICABLE only with a reason.

| Control | Status | Evidence / next action |
| --- | --- | --- |
| Base image supports application ABI and native libraries | NOT VERIFIED | |
| Image publisher and runtime/distribution line are maintained | NOT VERIFIED | |
| Exact tag exists and digest/update policy is recorded | NOT VERIFIED | |
| Final image contains only required runtime dependencies/artifacts | NOT VERIFIED | |
| Build uses lockfiles and reproducible installation | NOT VERIFIED | |
| Clean-cache build succeeds | NOT VERIFIED | |
| Non-root identity, permissions, and volume ownership work | NOT VERIFIED | |
| Least privilege, capabilities, no-new-privileges, read-only paths are assessed | NOT VERIFIED | |
| Secrets stay out of source, layers, caches, logs, and reports | NOT VERIFIED | |
| Image vulnerability scan has recorded tool/database/platform and triage | NOT VERIFIED | |
| SBOM and provenance requirements are satisfied and artifacts retained | NOT VERIFIED | |
| Internal networks and published ports match actual access needs | NOT VERIFIED | |
| CPU, memory, process, temporary-storage budgets reflect requirements | NOT VERIFIED | |
| Health command exists and checks a meaningful application condition | NOT VERIFIED | |
| Startup dependencies and retry/reconnection behavior are appropriate | NOT VERIFIED | |
| Persistent data, backup/restore, migration, and writable paths are covered | NOT VERIFIED | |
| Stdout/stderr logging, redaction, rotation, and collection are verified | NOT VERIFIED | |
| SIGTERM, draining, child handling, and stop grace period are verified | NOT VERIFIED | |
| Target CPU architecture and runtime libraries match built artifacts | NOT VERIFIED | |
| Effective production overrides match the deployment environment | NOT VERIFIED | |
| Dockerfile/Compose checks and authorized build/runtime checks pass | NOT VERIFIED | |

Report outstanding FAIL and NOT VERIFIED items, their impact, owner when known, and the next verification. Do not call a configuration production-ready solely because static validation passes. Use [security standards](security-standards.md) for finding severity and report fields.

Sources: [Docker security](https://docs.docker.com/engine/security/), [Docker best practices](https://docs.docker.com/build/building/best-practices/), [Compose specification](https://docs.docker.com/reference/compose-file/).
