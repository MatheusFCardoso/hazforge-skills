# Build optimization

Optimize only after identifying the deployment artifact and preserving its behavior. Use [image selection](image-selection.md) for base-image tradeoffs and [Dockerfile standards](dockerfile-standards.md) for runtime packaging.

## Cache and artifact strategy

Copy dependency manifests and lockfiles before frequently changing source when the package manager supports this ordering. Include workspace manifests, wrapper configuration, local packages, generated metadata, and any source needed by install hooks before dependency installation.

Use BuildKit cache mounts for package-manager caches; the cache is a performance aid, not a required source of build output. A clean builder must still work. Do not mount the final artifact directory as a cache and then expect its contents to appear in the committed layer. Isolate incompatible caches by architecture/toolchain where necessary; use locking for package managers that require exclusive access.

Example fragment for a Debian-based builder that genuinely needs the listed package:

```dockerfile
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends ca-certificates
```

Check the image's apt cleanup configuration before relying on this cache. Without cache mounts, remove package indexes in the same layer as installation. Deleting files in later layers does not erase earlier layer content.

Independent stages can build concurrently through BuildKit's dependency graph. Do not add sequential stages merely to give them names. Keep the context small and copy only runtime outputs from builders.

Private dependencies need BuildKit secret or SSH mounts, not `ARG`, `ENV`, credentials in URLs, or copied credential files. A secret mount prevents automatic inclusion of the mount; a build command can still leak it through output or generated artifacts. Review caches and exports for sensitive content.

## Measurement protocol

Record source revision, Dockerfile, exact base identity, platform, build context, builder version, cache state, build arguments without secret values, and measurement command. Compare equivalent builds on the same environment. Separate cold and warm cache results; do not prune shared builders to obtain a cold baseline.

| Metric | Before | After | Evidence |
| --- | --- | --- | --- |
| Compressed image size for target platform | NOT MEASURED | NOT MEASURED | Registry manifest/layer data |
| Local image size | NOT MEASURED | NOT MEASURED | Local image metadata |
| Build duration, cold/warm | NOT MEASURED | NOT MEASURED | Timed build log |
| Layer count | NOT MEASURED | NOT MEASURED | Image metadata/history without secret output |
| Vulnerabilities by severity | NOT VERIFIED | NOT VERIFIED | Same scanner, database timestamp, platform |

Compute reduction as `(before - after) / before * 100` only for comparable measured values and a nonzero baseline. Report increases honestly. Fewer layers do not automatically mean smaller or faster images. Configuration checks alone do not measure runtime CPU/memory, successful compilation, or image vulnerabilities.

Sources: [Docker cache](https://docs.docker.com/build/cache/), [cache optimization](https://docs.docker.com/build/cache/optimize/), [build secrets](https://docs.docker.com/build/building/secrets/), [multi-stage builds](https://docs.docker.com/build/building/multi-stage/).
