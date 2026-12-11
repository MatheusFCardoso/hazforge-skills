# Image selection

Choose the smallest safe, compatible, maintained runtime, not the smallest image in isolation.

## Decision record

For each candidate record the publisher, exact tag or digest, maintenance policy, target platforms, libc/ABI, runtime dependencies, operational limitations, and verification evidence. Prefer official images or trusted vendors. Verify tags actually exist and support the target architecture; examples and documentation links do not prove registry availability.

Compare compressed registry transfer size and local unpacked image size separately, on the same platform. Registry indexes contain multiple architectures and attestations: do not sum the entire index as one deployment image. Shared local layers affect incremental disk usage; local image size is not the same as marginal storage cost.

Never invent sizes, vulnerability counts, tag existence, or support dates. When registry or scanner access is unavailable, mark those criteria NOT VERIFIED.

## Candidate families

| Family | Useful when | Verify before selecting |
| --- | --- | --- |
| Debian Slim | glibc and a small conventional distribution are needed | Required libraries, CA certificates, supported distribution/runtime line |
| Alpine | The application and all native components support musl | Native addons, Python wheels, DNS behavior, binary loader, architecture; size alone is insufficient |
| Ubuntu Chiseled | Vendor-provided minimal runtime slices fit the application | Available slices, runtime variants, certificates, writable paths, diagnostic constraints |
| Google Distroless | A maintained language/static runtime fits production | Language/ABI line, non-root variant, no shell/package manager, exec-form command |
| Red Hat UBI Minimal | RPM-based runtime needs minimal package management | Available runtime packages, support and redistribution conditions |
| Red Hat UBI Micro | Runtime dependencies can be assembled outside the final image | No package manager, library closure and vendor-supported assembly |
| Eclipse Temurin JRE | A Java application needs a JVM but not compiler tools | Java major, JRE variant availability, native agents/JNI and architecture |
| Scratch | A verified self-contained executable and required data are sufficient | Static linkage, CA trust, DNS, timezone data, user identity, writable directories |

Never copy a glibc-linked artifact into a musl runtime without verifying compatibility. Static compilation is evidence to inspect, not a guarantee that certificates, timezone data, or name resolution will work.

Prefer JRE over JDK for Java runtime when tools such as dynamic compilation, attach diagnostics, or JDK modules are not required. A custom runtime is optional and must be tested against reflection, modules, JNI, and operational tooling.

## Versioning and lifecycle

Avoid `latest`; use explicit maintained versions. Tags can move. Digests provide immutable content identity, but do not provide automatic security updates. Pair pinning with reviewed updates, rebuilds, scans, and platform verification. Record whether a digest identifies a multi-platform index or one platform manifest.

Consider registry manifest inspection before pulling. Any registry access requires network availability; private registry credentials must remain outside reports. A successful pull is not a vulnerability scan or maintenance guarantee.

Minimal images reduce unnecessary components but do not eliminate vulnerabilities. If production diagnostics need a shell, plan approved external debugging or an appropriate image rather than silently shipping a debugging toolchain.

Sources: [Docker base images](https://docs.docker.com/build/building/base-images/), [pinning versions](https://docs.docker.com/build/building/best-practices/#pin-base-image-versions), [Distroless](https://github.com/GoogleContainerTools/distroless), [Ubuntu Chiseled](https://documentation.ubuntu.com/chiseled/), [Red Hat UBI](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/building_running_and_managing_containers/assembly_types-of-container-images_building-running-and-managing-containers), [Temurin](https://adoptium.net/docs/containers).
