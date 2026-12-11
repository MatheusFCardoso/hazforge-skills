# Java containers

Read build files, toolchains, wrappers, packaging configuration, and deployment arguments. Match Java major, bytecode, JNI libraries, libc, framework line, and architecture. Use a JDK builder and a compatible maintained runtime, preferably a JRE when no JDK-only feature is required. Temurin, Distroless Java, and supported vendor minimal/chiseled runtimes are candidates, not universal defaults.

## Maven and Gradle

Preserve wrappers, multi-module layout, plugin versions, dependency verification, and lockfiles when present. Cache the effective Maven local repository or Gradle user home with BuildKit. Do not omit module descriptors or source needed by build plugins to improve cache reuse. Maven offline dependency preparation is not proof that all plugins and profiles can build offline. Avoid skipping tests unless the existing CI contract runs them elsewhere.

Illustrative Maven fragment; prerequisite: the repository already uses this wrapper and root packaging command:

```dockerfile
COPY . .
RUN --mount=type=cache,target=/root/.m2 ./mvnw -B verify
```

For Gradle use the project's verified wrapper task and cache path; do not replace the task with an assumed `bootJar` or force a new Gradle version.

## Packaging-specific runtime

Spring Boot executable JARs can run with `java -jar`; layered JAR extraction and launcher names depend on the project's Boot version. Check its packaging documentation rather than copying a current launcher into an older project. Copy stable dependency layers separately only when the configured packaging supports it.

Example runtime fragment; prerequisite: a verified executable JAR has been placed at `/app/application.jar` and the selected JRE supports it:

```dockerfile
WORKDIR /app
USER 10001:10001
ENTRYPOINT ["java", "-jar", "/app/application.jar"]
```

For Quarkus fast-jar copy the complete `quarkus-app` layout, including libraries and metadata; a lone runner JAR is insufficient. Preserve uber-jar or native packaging when configured. Use framework-generated Dockerfiles as evidence, then review them against this skill.

GraalVM Native Image needs a compatible builder/toolchain and verified native libraries. Native output is not automatically static; choose a matching runtime after inspecting linkage. Preserve reflection/resource configuration and exercise representative application behavior.

## JVM resources and operations

Verify that the effective JVM version recognizes container limits. Budget heap, metaspace, code cache, thread stacks, direct buffers, native agents, and other native memory within the real container memory limit. Do not set heap equal to total memory or impose a universal percentage. Retain required JVM options and verify diagnostic requirements before removing JDK tools.

Health probes must exist in the selected runtime; Distroless does not provide a shell/curl by default. Confirm graceful SIGTERM handling and actual Spring Boot/Quarkus health configuration without inventing endpoints.

Sources: [Spring Boot container images](https://docs.spring.io/spring-boot/reference/packaging/container-images/), [Quarkus images](https://quarkus.io/guides/container-image), [Temurin containers](https://adoptium.net/docs/containers), [Maven wrapper](https://maven.apache.org/wrapper/), [Gradle dependency caching](https://docs.gradle.org/current/userguide/dependency_caching.html), [GraalVM Native Image](https://www.graalvm.org/latest/reference-manual/native-image/).
