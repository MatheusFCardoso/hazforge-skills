# Security, auditing, and validation

## Runtime and supply chain

Use least privilege: a tested non-root identity, narrowly scoped mounts/networks, reduced capabilities, and no-new-privileges where compatible. A read-only root filesystem needs explicit writable paths for real runtime needs. Do not expose the Docker Socket, host network, or privileged containers without explicit justification and authorization.

Build secrets belong in BuildKit secret/SSH mounts, never build arguments, environment instructions, credential-bearing URLs, or copied files. Deleting a credential in a later layer does not remove it from history. Inspect generated outputs and logs without printing sensitive values.

Local Compose secrets expose selected values as files to services, but are not a complete encrypted secret store, rotation system, or access-audited vault. Protect source files on the host; verify support for file permissions and ownership in the effective implementation. Do not assume Swarm secret encryption guarantees apply to local Compose. Follow the deployment's actual secret-management mechanism.

Use trusted base images and dependency integrity controls. Record scan tool, database age, image digest, platform, and exceptions. A configuration scanner does not identify all vulnerabilities in an image. A clean scan is time-bound evidence, not proof of safety.

Generate an SBOM with an available approved tool such as Syft, Trivy, Scout, or BuildKit when required. Provenance records build inputs and process; neither SBOM nor provenance alone proves that an image is trusted. Signature verification requires a trusted identity/policy. Do not publish attestations containing private build arguments or sources without reviewing their contents and destination.

## Audit report

For each finding include title, severity, file and line when available, sanitized evidence, technical explanation, potential impact, recommended correction, and possible side effects. Redact secret values rather than copying them into findings. Separate confirmed findings from unknowns and recommendations.

| Severity | Use when supported by evidence |
| --- | --- |
| CRITICAL | Confirmed immediate severe exposure or exploitation path, such as a usable production credential exposed to an attacker |
| HIGH | Material privilege, data-exposure, or exploitable vulnerability risk in the actual deployment |
| MEDIUM | Meaningful risk requiring additional preconditions, or an operational weakness with credible impact |
| LOW | Limited impact or defense-in-depth weakness |
| INFO | Observations, maintenance suggestions, and evidence gaps without a demonstrated vulnerability |

Consider reachability, privileges, exposed data, exploitability, and deployment context. Do not automatically assign CRITICAL to root execution, an unpinned digest, image size, or a stylistic preference. Preserve scanner severity separately if contextual triage changes the remediation priority.

## Validator interface

Run the installed helper against the target project:

```bash
bash scripts/validate.sh --project-dir /path/to/project
bash scripts/validate.sh --project-dir /path/to/project \
  --dockerfile Dockerfile.api --compose-file compose.yaml --compose-file compose.prod.yaml
```

Repeat `--dockerfile` and `--compose-file` for multiple files. Paths are relative to `--project-dir`, which defaults to the current directory. Root Dockerfile, Dockerfile.*, and *.Dockerfile are discovered if no Dockerfiles are specified. The first existing base Compose file in this order is used unless explicit files are supplied: compose.yaml, compose.yml, docker-compose.yaml, docker-compose.yml. Overrides are never guessed. Invoke separately for different build contexts: `--project-dir` is also the Buildx context.

The helper detects Hadolint, Trivy, Docker Scout, Buildx, Compose, Dive, and Syft. It installs nothing. Results are PASS, FAIL, or SKIP, with coverage counts. Raw tool output is suppressed to avoid echoing secrets in diagnostics. A failure requires local investigation using sanitized input; the helper does not print source excerpts or interpolate configuration into reports.

Default checks:

- Hadolint on selected Dockerfiles, with an empty explicit configuration to prevent project/global exclusions from silently hiding findings.
- Compose structural validation with `config --quiet --no-interpolate --no-env-resolution`, an empty environment file, and no automatic `.env` loading. Required variable values and runtime environment files are not verified. Placeholder-dependent typed fields may fail and need separate authorized validation with synthetic values.
- Compose files containing `include` or `extends` are skipped in local mode, including local references. The conservative textual guard also rejects flow-style/quoted spellings; unusual YAML that cannot be ruled safe is skipped. These features may load additional files or remote models. Do not interpret SKIP as a valid effective composition.
- Trivy misconfiguration analysis only if required capability flags can disable check downloads, version checks, telemetry, and limit scanning to Dockerfiles. Only selected Dockerfiles are copied into an isolated scan directory; no project Trivy configuration is loaded. Missing capabilities cause SKIP. This is not an image vulnerability or secret scan.

Explicit `--allow-network` permits Trivy check updates and Compose reference resolution. It does not start applications or run Buildx automatically. Add both `--build-check --allow-network` for Buildx checks; inspect the Dockerfile's frontend before authorizing it. The helper accepts only a running existing builder with the local Docker driver, never creates a builder, bootstraps one, or executes a full build. Checks may resolve/pull base metadata or frontend images and write BuildKit caches. Custom Dockerfile frontends can execute code in BuildKit even for check requests; review their trust first.

Exit codes: 0 means all executed checks passed (possibly partial coverage); 1 means a check failed; 2 means invalid arguments or missing explicit inputs; 3 means no checks executed. Requested Buildx prerequisites not met count as failure. Optional unavailable tools are SKIP. Always inspect coverage, not just the exit code.

The script does not offer container startup, image publication, deletion, builder creation, or automatic image downloads for scanning. Network mode permits only the explicitly described resolution/update effects.

## Complementary checks

Use available tools appropriate to the task: Scout or Trivy for an authorized image vulnerability scan, Syft for an SBOM, Dive for layer inspection, Buildx for verified build/platform checks, and Compose for the effective deployment model. Check the installed version's help and official documentation before constructing commands. Do not invoke tool subcommands that pull images, upload inventory, start analyzers, or contact services unless those effects are authorized.

When tools, databases, a daemon, registry access, or runtime authorization are unavailable, report exactly what remains NOT VERIFIED. Never imply that documentation review or tool discovery executed a scan.

Sources: [Docker security](https://docs.docker.com/engine/security/), [build secrets](https://docs.docker.com/build/building/secrets/), [Compose secrets](https://docs.docker.com/compose/how-tos/use-secrets/), [Buildx checks](https://docs.docker.com/reference/cli/docker/buildx/build/#call-check---check), [Trivy config](https://trivy.dev/latest/docs/references/configuration/cli/trivy_config/), [Scout](https://docs.docker.com/scout/), [SBOM attestations](https://docs.docker.com/build/metadata/attestations/sbom/), [provenance](https://docs.docker.com/build/metadata/attestations/slsa-provenance/), [Syft](https://github.com/anchore/syft), [Dive](https://github.com/wagoodman/dive).
