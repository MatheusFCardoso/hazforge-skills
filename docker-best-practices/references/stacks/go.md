# Go containers

Inspect go.mod, go.sum, workspace files, toolchain directives, main package, build tags, CGO use, native libraries, and supported platforms. Cache modules and compilation separately; keep private module credentials in approved secret/SSH mounts.

## Static or dynamic runtime

For a pure-Go program, disabling CGO can produce a self-contained binary, but may change DNS/user lookup behavior or disable a required dependency. Verify the actual artifact and representative behavior before selecting scratch or Distroless static. CGO builds may need a matching libc, dynamic loader, and shared libraries; use a compatible Distroless base or conventional minimal runtime.

Example builder fragment; prerequisites: no required CGO behavior, an existing `./cmd/service` main package, matching module files, and a verified Go builder running on BUILDPLATFORM:

```dockerfile
ARG TARGETOS
ARG TARGETARCH
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH \
    go build -trimpath -o /out/service ./cmd/service
```

Adapt for workspaces and toolchain-specific module behavior. Do not disable integrity verification or embed private module tokens. BuildKit TARGETOS/TARGETARCH apply only when declared in the stage; map additional architecture variants when required. CGO cross-compilation additionally needs the correct C cross-toolchain and target libraries; do not assume GOARCH alone solves it.

## Minimal runtime checklist

Copy the binary, CA bundle when TLS is used, required timezone data, templates/assets, and appropriate identity data when the application requires user lookup. Provide writable temporary/storage paths and numeric non-root identity as needed. Scratch has no shell, package manager, or default certificate store. Preserve an existing Distroless non-root variant only after verifying its platform and artifact compatibility.

Use exec form for the verified binary. Confirm actual listen address, probe mechanism, signal handling, and graceful shutdown; HTTP ports and endpoints cannot be inferred from language alone.

Sources: [Docker multi-platform builds](https://docs.docker.com/build/building/multi-platform/), [Go modules](https://go.dev/ref/mod), [CGO](https://pkg.go.dev/cmd/cgo), [Distroless](https://github.com/GoogleContainerTools/distroless), [scratch constraints](https://docs.docker.com/build/building/base-images/).
