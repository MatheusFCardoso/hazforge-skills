# Rust containers

Identify the toolchain file, Cargo.lock, workspace, binary target, features, build scripts, target triple, and native dependencies. Preserve the application's actual target and toolchain rather than forcing musl for size.

## Cache and release artifacts

Build deployment binaries using the project's release profile and a committed lockfile. Cache Cargo registry/git downloads; cache target artifacts only with appropriate toolchain/architecture isolation. If target is mounted as a cache, copy the required executable to a non-mounted output path inside the same RUN. Otherwise the next stage cannot copy it from the image layer.

Example fragment; prerequisite: a Cargo project with a committed lockfile and binary target named `service`:

```dockerfile
COPY . .
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/usr/local/cargo/git \
    --mount=type=cache,target=/app/target \
    cargo build --locked --release --bin service \
    && mkdir -p /out && cp target/release/service /out/service
```

This assumes `WORKDIR /app`, default target directory, and Cargo home matching the selected builder. Adapt for target triples/custom CARGO_HOME, workspaces, or profile overrides. Avoid dummy-source cache tricks that break build.rs, workspace features, generated code, or dependency resolution. Extra cache tools are optional, not a new required dependency.

## Linkage and final runtime

GNU targets commonly require glibc and may depend on OpenSSL or other native libraries. A matching Debian Slim or supported Distroless runtime can supply these; inspect all needed libraries and their versions. A musl target may permit static linkage, but crates, C libraries, and dynamic loading can still introduce dependencies.

Choose scratch only after verifying static linkage and required CA certificates, timezone data, user lookup, writable paths, and application assets. Do not copy arbitrary shared libraries from an unrelated distribution. Test native TLS and DNS behavior on the target architecture.

Copy only release runtime artifacts from the builder, set an appropriate non-root identity, and use exec-form invocation of the verified executable. Cross-compilation requires the correct Rust target, linker, native dependency toolchain, and runtime ABI; target installation alone is insufficient.

Sources: [Cargo build cache](https://doc.rust-lang.org/cargo/reference/build-cache.html), [Cargo build](https://doc.rust-lang.org/cargo/commands/cargo-build.html), [Rust target support](https://doc.rust-lang.org/rustc/platform-support.html), [Rust images](https://hub.docker.com/_/rust), [Distroless](https://github.com/GoogleContainerTools/distroless).
