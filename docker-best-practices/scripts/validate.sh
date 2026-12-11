#!/usr/bin/env bash
# Local configuration checks; see references/security-standards.md for coverage.
# Bash 3.2+ and standard macOS/Linux utilities only. Never install tools here.
set +x
set -o pipefail
umask 077

usage() {
    cat <<'HELP'
Usage: validate.sh [--project-dir PATH] [--dockerfile PATH ...]
                   [--compose-file PATH ...] [--build-check] [--allow-network]
Repeat file options; relative paths use the project directory (default: cwd).
Default: local checks, no environment interpolation, no BuildKit invocation.
Buildx requires both flags and a running local Docker-driver builder.
Exit: 0 executed checks passed; 1 failure; 2 invalid input; 3 no checks ran.
A zero exit code can still mean partial coverage. Raw tool output is suppressed.
HELP
}
invalid() { printf '%s\n' 'ERROR: invalid arguments, project directory, or selected file.' >&2; exit 2; }
project=.
dockerfiles=()
composefiles=()
build_check=0
allow_network=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --help|-h) usage; exit 0 ;;
        --project-dir|--dockerfile|--compose-file)
            [ "$#" -ge 2 ] && [ -n "$2" ] || invalid
            case "$2" in --*) invalid ;; esac
            case "$1" in
                --project-dir) project=$2 ;;
                --dockerfile) dockerfiles+=("$2") ;;
                --compose-file) composefiles+=("$2") ;;
            esac
            shift 2 ;;
        --build-check) build_check=1; shift ;;
        --allow-network) allow_network=1; shift ;;
        *) invalid ;;
    esac
done
[ "$build_check" -eq 0 ] || [ "$allow_network" -eq 1 ] || invalid
cd -- "$project" 2>/dev/null || invalid
project=$(pwd -P) || invalid
if [ "${#dockerfiles[@]}" -eq 0 ]; then
    for file in Dockerfile Dockerfile.* *.Dockerfile; do
        [ -f "$file" ] || continue
        # Overlapping glob patterns must not execute checks twice.
        duplicate=0
        for known in "${dockerfiles[@]}"; do [ "$known" != "$file" ] || duplicate=1; done
        [ "$duplicate" -eq 1 ] || dockerfiles+=("$file")
    done
fi
if [ "${#composefiles[@]}" -eq 0 ]; then
    for file in compose.yaml compose.yml docker-compose.yaml docker-compose.yml; do
        if [ -f "$file" ]; then composefiles+=("$file"); break; fi
    done
fi
for file in "${dockerfiles[@]}" "${composefiles[@]}"; do
    [ -f "$file" ] && [ -r "$file" ] || invalid
done
# Resolve before changing into the isolated tool working directory.
for ((i=0; i<${#dockerfiles[@]}; i++)); do
    case "${dockerfiles[$i]}" in /*) ;; *) dockerfiles[$i]="$project/${dockerfiles[$i]}" ;; esac
done
for ((i=0; i<${#composefiles[@]}; i++)); do
    case "${composefiles[$i]}" in /*) ;; *) composefiles[$i]="$project/${composefiles[$i]}" ;; esac
done
# The fixed /tmp parent avoids untrusted TMPDIR and keeps cleanup scoped.
tmp=$(mktemp -d /tmp/hazforge-docker-validation.XXXXXXXX) || exit 1
cleanup() { rm -rf -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
mkdir "$tmp/scan" "$tmp/home" || exit 1
printf '{}\n' > "$tmp/trivy.yaml"
printf '{}\n' > "$tmp/hadolint.yaml"
cd -- "$tmp" || exit 1
passed=0
failed=0
skipped=0
pass() { passed=$((passed + 1)); printf 'PASS: %s\n' "$1"; }
fail() { failed=$((failed + 1)); printf 'FAIL: %s\n' "$1"; }
skip() { skipped=$((skipped + 1)); printf 'SKIP: %s\n' "$1"; }
# Do not inherit project TRIVY_*, HADOLINT_*, COMPOSE_*, proxy settings,
# custom service endpoints, or tool configuration via the environment.
local_tool() { env -i PATH="$PATH" HOME="$tmp/home" "$@"; }
docker_tool() {
    env -i PATH="$PATH" HOME="${HOME:-/}" \
        DOCKER_CONFIG="${DOCKER_CONFIG:-${HOME:-/}/.docker}" \
        COMPOSE_DISABLE_ENV_FILE=1 docker "$@"
}
has_flag() { case "$1" in *"$2"*) return 0 ;; *) return 1 ;; esac; }
check() {
    label=$1; shift
    if "$@" >/dev/null 2>&1; then pass "$label"; else fail "$label (diagnostics suppressed; inspect sanitized input locally)"; fi
}
for tool in hadolint trivy dive syft; do
    if command -v "$tool" >/dev/null 2>&1; then
        printf 'AVAILABLE: %s\n' "$tool"
    else
        printf 'UNAVAILABLE: %s (optional; not installed automatically)\n' "$tool"
    fi
done
compose=0
buildx=0
if command -v docker >/dev/null 2>&1; then
    if docker_tool compose version >/dev/null 2>&1; then compose=1; fi
    if docker_tool buildx version >/dev/null 2>&1; then buildx=1; fi
    if docker_tool scout version >/dev/null 2>&1; then
        printf '%s\n' 'AVAILABLE: Docker Scout (complementary image analysis only)'
    else
        printf '%s\n' 'UNAVAILABLE: Docker Scout (optional)'
    fi
fi
printf 'AVAILABLE: Compose=%s Buildx=%s (1=available, 0=unavailable)\n' "$compose" "$buildx"

if [ "${#dockerfiles[@]}" -eq 0 ]; then
    skip 'Dockerfile lint: no selected Dockerfiles'
elif command -v hadolint >/dev/null 2>&1 && \
    lint_help=$(local_tool hadolint --help 2>/dev/null) && has_flag "$lint_help" '--config'; then
    for ((i=0; i<${#dockerfiles[@]}; i++)); do
        check "Hadolint Dockerfile $((i + 1))" local_tool hadolint --config "$tmp/hadolint.yaml" "${dockerfiles[$i]}"
    done
else
    skip 'Dockerfile lint: Hadolint unavailable or incompatible'
fi

# Fail closed for YAML constructs that could hide include/extends keys.
# This intentionally accepts a subset of YAML rather than pretending to parse it.
local_compose_safe() {
    LC_ALL=C awk '
        /^[[:space:]]*#/ { next }
        {
            line=$0
            gsub(/\$\{[^}]*\}/, "", line)
            if (line ~ /(^|[^[:alnum:]_])(include|extends)[[:space:]]*:/ ||
                line ~ /[{}]/ || line ~ /^[[:space:]]*["\047?*!&%]/ ||
                line ~ /!!/) unsafe=1
        }
        END { exit unsafe ? 1 : 0 }
    ' "$1"
}
if [ "${#composefiles[@]}" -eq 0 ]; then
    skip 'Compose: no selected configuration'
elif [ "$compose" -eq 0 ]; then
    skip 'Compose: plugin unavailable'
else
    compose_help=$(docker_tool compose config --help 2>/dev/null)
    compatible=1
    for flag in --quiet --no-interpolate --no-env-resolution; do
        has_flag "$compose_help" "$flag" || compatible=0
    done
    safe=1
    if [ "$allow_network" -eq 0 ]; then
        for file in "${composefiles[@]}"; do local_compose_safe "$file" || safe=0; done
    fi
    if [ "$compatible" -eq 0 ]; then
        skip 'Compose: required safe validation flags unavailable'
    elif [ "$safe" -eq 0 ]; then
        skip 'Compose: include/extends or unsupported YAML needs reviewed --allow-network resolution'
    else
        compose_args=(compose --project-directory "$project" --env-file /dev/null)
        for file in "${composefiles[@]}"; do compose_args+=(-f "$file"); done
        check 'Compose structural model (environment and interpolation NOT VERIFIED)' \
            docker_tool "${compose_args[@]}" config --quiet --no-interpolate --no-env-resolution
    fi
fi

if [ "${#dockerfiles[@]}" -eq 0 ]; then
    skip 'Trivy: no selected Dockerfiles'
elif ! command -v trivy >/dev/null 2>&1; then
    skip 'Trivy: unavailable'
else
    trivy_help=$(local_tool trivy config --help 2>/dev/null)
    compatible=1
    for flag in --config --cache-dir --exit-code --misconfig-scanners --skip-check-update --skip-version-check --disable-telemetry; do
        has_flag "$trivy_help" "$flag" || compatible=0
    done
    if [ "$compatible" -eq 0 ]; then
        skip 'Trivy: required isolation/offline flags unavailable'
    else
        copied=1
        for ((i=0; i<${#dockerfiles[@]}; i++)); do
            cp -- "${dockerfiles[$i]}" "$tmp/scan/Dockerfile.$i" >/dev/null 2>&1 || copied=0
        done
        if [ "$copied" -eq 0 ]; then
            fail 'Trivy: could not prepare isolated Dockerfile inputs'
        else
            trivy_args=(config --config "$tmp/trivy.yaml" --cache-dir "$tmp/cache" \
                --exit-code 1 --misconfig-scanners dockerfile --skip-version-check --disable-telemetry)
            [ "$allow_network" -eq 1 ] || trivy_args+=(--skip-check-update)
            check 'Trivy Dockerfile misconfigurations (not an image vulnerability scan)' \
                local_tool trivy "${trivy_args[@]}" "$tmp/scan"
        fi
    fi
fi

if [ "$build_check" -eq 0 ]; then
    skip 'Buildx: opt-in --build-check --allow-network required'
elif [ "${#dockerfiles[@]}" -eq 0 ]; then
    fail 'Buildx requested but no Dockerfiles selected'
elif [ "$buildx" -eq 0 ]; then
    fail 'Buildx requested but plugin unavailable'
else
    build_help=$(docker_tool buildx build --help 2>/dev/null)
    context=$(docker_tool context show 2>/dev/null)
    endpoint=$(docker_tool context inspect --format '{{.Endpoints.docker.Host}}' "$context" 2>/dev/null)
    ready=1
    has_flag "$build_help" '--check' || ready=0
    case "$endpoint" in unix://*) ;; *) ready=0 ;; esac
    if [ "$ready" -eq 1 ]; then
        builder=$(docker_tool buildx inspect --builder "$context" 2>/dev/null) || ready=0
        printf '%s\n' "$builder" | grep -Eq '^Driver:[[:space:]]+docker[[:space:]]*$' || ready=0
        printf '%s\n' "$builder" | grep -Eq '^Status:[[:space:]]+running[[:space:]]*$' || ready=0
    fi
    if [ "$ready" -eq 0 ]; then
        fail 'Buildx: compatible running local Docker-driver builder required; none created or bootstrapped'
    else
        for ((i=0; i<${#dockerfiles[@]}; i++)); do
            check "Buildx Dockerfile $((i + 1)) (--check only)" docker_tool buildx build \
                --builder "$context" --check --build-arg BUILDKIT_DOCKERFILE_CHECK=error=true --file "${dockerfiles[$i]}" "$project"
        done
    fi
fi
printf '%s\n' 'NOT VERIFIED: image vulnerabilities, runtime behavior, tag existence, SBOM, provenance, and size/resource metrics.'
printf 'Coverage: %s passed, %s failed, %s skipped. Skips mean partial coverage.\n' "$passed" "$failed" "$skipped"
[ "$failed" -eq 0 ] || exit 1
[ "$passed" -gt 0 ] || exit 3
exit 0
