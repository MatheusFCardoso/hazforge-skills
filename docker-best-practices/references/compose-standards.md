# Compose standards

Use the modern Compose Specification. Prefer `compose.yaml` for new projects; retain existing filenames and override order when required by CI or deployment. Omit obsolete `version`; avoid `container_name` unless a documented integration requires it.

## Services and configuration

- Declare verified explicit images and intentional build contexts/targets. Do not assume a Compose service name, port, or command from a framework default.
- Use service DNS names for internal communication. Publish only required ports; databases usually need no host publication. Bind development-only access to the intended interface.
- Separate networks by communication needs. An `internal` network blocks external connectivity; ensure services needing outbound APIs, package repositories, or telemetry have the required route.
- Use named volumes for intentional persistent data. Document backup, restore, migration, identity, and ownership. Do not treat an image rebuild as a data migration.
- Keep secrets out of YAML. Environment interpolation is configuration, not secret storage. Follow the [security reference](security-standards.md) for file-backed Compose secrets and their limitations.
- Avoid privileged mode, host networking, host filesystem mounts, and Docker Socket access without explicit operational justification and authorization.

## Readiness and lifecycle

`depends_on` establishes dependency relationships, not ongoing availability. Use long-form `condition: service_healthy` when a dependency must pass a meaningful health check before startup:

```yaml
# Fragment only: database must already define a real healthcheck.
services:
  application:
    depends_on:
      database:
        condition: service_healthy
```

The application must still handle reconnects and dependency failure after startup. A successful probe must reflect useful health; `true`, process existence alone, or a shell command absent from the image is not sufficient.

Choose restart policy and `stop_grace_period` from the service's operational behavior. A health failure does not itself guarantee a restart in ordinary Compose. Confirm signal handling and shutdown before tightening grace periods.

## Resources and isolation

Derive `cpus`, `mem_limit`, reservations, process limits, and writable temporary storage from measurements and deployment requirements. Avoid arbitrary production budgets. Check the installed Compose and target runtime's effective support. When combining service-level resource fields with `deploy.resources`, keep values consistent. Swarm-specific scheduling and orchestration are not guarantees of local Compose.

Where compatible, use non-root execution, `cap_drop: [ALL]`, `security_opt: [no-new-privileges:true]`, and `read_only: true`. Declare only necessary `tmpfs` or writable volumes. Test applications that create PID files, caches, temporary files, or generated configuration before enabling these controls.

Configure stdout/stderr collection and bounded logging. Logging driver choices and rotation settings belong in [observability](observability.md).

## Development, production, and validation

Use explicit override files and profiles for optional tooling. Profiles are not an authorization boundary. Keep development bind mounts, reloaders, debug ports, and development dependencies out of the effective production model.

Validate the actual ordered file set, project directory, and required variable names. The helper's default local check deliberately avoids environment resolution and interpolation; a pass is structural evidence, not proof of deployability. Validate the effective environment separately using authorized, non-sensitive inputs. Never print resolved secrets with an unrestricted `compose config` invocation.

Sources: [Compose specification](https://docs.docker.com/reference/compose-file/), [service attributes](https://docs.docker.com/reference/compose-file/services/), [config validation](https://docs.docker.com/reference/cli/docker/compose/config/), [profiles](https://docs.docker.com/compose/how-tos/profiles/).
