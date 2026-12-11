# Dockerfile standards

Use this reference for Dockerfiles and dockerignore. Image-family decisions belong in [image selection](image-selection.md); cache details belong in [build optimization](build-optimization.md).

## Build and runtime boundary

- Use named multi-stage builds when compilation or packaging needs tools absent from runtime. A prebuilt artifact or interpreted application may not need an extra stage.
- Keep toolchains, source maps containing private source, tests, development dependencies, and package caches out of runtime unless required by the deployment contract.
- Copy only the required artifact set, including runtime libraries and data files. A Quarkus fast-jar or Next.js standalone output is a directory contract, not necessarily one executable.
- Declare `WORKDIR`. Prefer `COPY` over `ADD` unless ADD's extraction or remote-source behavior is intentional and verified.
- Use a maintained explicit image version; choose digest pinning and an update process according to the image-selection reference.

## Identity, files, and process

Use a numeric non-root UID/GID or a verified publisher-provided user. Distroless and scratch may lack user-management utilities; use their supported identity or numeric `USER`. Verify access to certificates, assets, mounted volumes, and required writable paths.

Prefer `COPY --chown` to a recursive ownership-changing layer when compatible. Do not apply `chmod 777`; grant only necessary access. An image's ownership does not initialize permissions of an existing volume.

Use exec-form `ENTRYPOINT` and `CMD`. For example, with a verified executable already copied to this location:

```dockerfile
WORKDIR /app
USER 10001:10001
ENTRYPOINT ["/app/service"]
```

JSON exec form does not expand shell variables. Supply arguments through the deployment configuration or a justified entrypoint that ends with `exec`. Verify PID 1 signal handling and child reaping; add an init only when required. Match the application's real shutdown behavior and grace period.

## Dependency installation and metadata

Install from the project's lockfile using its supported frozen or immutable mode. Separate dependency manifests from frequently changing sources when that preserves dependency resolution. Install only necessary OS packages, clean package indexes in the same installation layer, and never disable signature or TLS checks.

Use OCI labels such as `org.opencontainers.image.source`, `revision`, and `version` when their values are known. Do not bake tokens, private repository credentials, or fabricated release identifiers into labels.

## Build context and dockerignore

Exclude version control data, local caches, credentials, local environments, logs, and irrelevant artifacts. Preserve lockfiles, wrappers, workspace package manifests, required generated artifacts, and files used by `COPY` or mounts. A Dockerfile-specific ignore file may take precedence over the context root's ignore file; inspect both.

Apply the [dockerignore template](../assets/templates/.dockerignore.template) selectively. Do not ignore all `dist`, `target`, or `build` directories when the Dockerfile copies prebuilt outputs. Verify the effective context and every copy path; ignore files are not a substitute for secret mounts.

## Architecture and health

Confirm the deployment platform and native dependency ABI. Do not force `linux/amd64` to hide portability problems. Build-stage host tools and runtime artifacts can target different platforms; follow the stack-specific cross-compilation rules.

Add health checks only for an existing meaningful probe executable available in the final image. Shell-less images cannot run shell pipelines, curl, or wget unless those tools actually exist. Do not install a diagnostic tool solely to mask an undefined health contract.

Sources: [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), [multi-stage builds](https://docs.docker.com/build/building/multi-stage/), [build context and ignore files](https://docs.docker.com/build/building/context/), [OCI image annotations](https://github.com/opencontainers/image-spec/blob/main/annotations.md).
