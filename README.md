# hazforge-skills

Reusable Agent Skills maintained under the HazForge brand.

**English** | [Português (Brasil)](README.pt-BR.md)

[![Agent Skills specification](https://img.shields.io/badge/Agent%20Skills-specification-2f6feb)](https://agentskills.io/specification)

## About

`hazforge-skills` is a collection of focused instructions, references, assets, and local tools that help AI agents perform engineering tasks consistently. Each skill is stored in its own directory and follows the [Agent Skills specification](https://agentskills.io/specification).

The repository contains skills for structured logging in Java APIs, Docker across application stacks, Python development, Python MCP servers, and database design. They provide evidence-based guidance while preserving application and deployment contracts.

## Features

- Version-aware guidance for Spring Boot and Quarkus Java APIs.
- A framework-independent JSON Lines logging contract.
- OpenTelemetry trace and span correlation guidance.
- Clear separation between application logging and Splunk transport or administration.
- Security and privacy safeguards for structured events.
- Dependency-free Python validation with valid and invalid fixtures.
- Progressive disclosure through focused reference files and reusable configuration examples.

- Dockerfile and Docker Compose creation, optimization, auditing, and refactoring.
- Image selection considering size, security, maintenance, and compatibility.
- Java, Node.js, Python, Go, Rust, and frontend references, with templates and local-by-default validation.

## Available skills

### Observability

| Skill | Purpose | Stack and resources |
| --- | --- | --- |
| [`java-api-logging-standards`](java-api-logging-standards/SKILL.md) | Audits, plans, applies, migrates, validates, and explains structured JSON logging for Java APIs. | Spring Boot, Quarkus, JSON Lines, OpenTelemetry, Splunk integration boundaries, Python validator |

The skill offers six modes: `audit` (the default), `plan`, `apply`, `validate`, `migrate`, and `explain`. Changes are only authorized in `apply` or `migrate` mode when the user's request permits them.

### Containers

| Skill | Purpose | Stack and resources |
| --- | --- | --- |
| [`docker-best-practices`](docker-best-practices/SKILL.md) | Creates, optimizes, audits, and refactors Dockerfiles, Docker Compose, and dockerignore. | Language-agnostic general guidance; Java, Node.js, Python, Go, Rust, and frontend; templates, production checklist, and Bash validator |

Intent selects `CREATE`, `OPTIMIZE`, `AUDIT`, or `REFACTOR`; ambiguous requests use `AUDIT` without editing files. Improvements preserve existing application and deployment behavior. Image selection considers ABI, architecture, maintenance, security, and size; optimization results are reported as measured only with evidence.

Install only this skill with the existing installer:

```bash
python3 "/path/to/hazforge-skills/install.py" --skill docker-best-practices
```

Example requests:

```text
Use docker-best-practices in CREATE mode to containerize this project using its actual build and runtime requirements.
Use docker-best-practices in OPTIMIZE mode to improve image size and build caching. Report measured comparisons when available.
Use docker-best-practices in AUDIT mode to review Dockerfile and Compose security and production readiness without changing files.
Use docker-best-practices in REFACTOR mode to modernize these Docker files while preserving deployment behavior.
```

Validate a project from this checkout's root:

```bash
bash docker-best-practices/scripts/validate.sh --project-dir /path/to/project
```

The helper uses Bash 3.2+ and standard macOS/Linux utilities. It detects Hadolint, Trivy, Docker Scout, Buildx, Compose, Dive, and Syft; it automates Hadolint linting, Compose structural validation, and Trivy Dockerfile misconfiguration analysis when available and compatible. Scout, Dive, and Syft are documented complementary tools. Nothing is installed automatically.

The default is local: no variable interpolation, environment-file resolution, or BuildKit invocation. Compose `include`, `extends`, or YAML outside the safe subset is reported as unverified. `--allow-network` permits reference resolution and check updates; Buildx also requires `--build-check` and an existing running local builder. The script never starts applications, publishes images, or deletes resources. Exit `0` may indicate partial coverage; `1` means failure, `2` invalid input, and `3` no checks executed. See [security and validation](docker-best-practices/references/security-standards.md) for details, secret-management limitations, exit codes, and permissions.

### Python

[Python Best Practices](python-best-practices/SKILL.md) guides creation, maintenance, review, and refactoring of Python projects within their supported interpreter versions. Load the references relevant to the task. The checkout installer discovers the skill locally. The [registry](registry.json) pins version `0.1.0` to its content commit.

### Model Context Protocol

[Python MCP Best Practices](python-mcp-best-practices/SKILL.md) guides Python MCP servers built with the official SDK or FastMCP, from design to deployment, in five modes: `CREATE`, `EXTEND`, `REFACTOR`, `AUDIT`, and `OPTIMIZE`. It identifies the project's versions before proposing code, and ambiguous requests use `AUDIT` without editing files. The [registry](registry.json) pins version `0.1.0` to its content commit.

```text
Use python-mcp-best-practices in AUDIT mode to review this MCP server and report findings by severity without changing files.
```

### Data architecture

[Database Design](database-design/SKILL.md) plans a project's data layer: it gathers requirements, compares storage technologies, models the data, and documents decisions as a proposal for you to validate. It does not run SQL, create migrations, or write persistence code. The [registry](registry.json) pins version `0.1.0` to its content commit.

```text
Use database-design to propose a data architecture for this project, stating assumptions and open questions.
```

## Compatibility

The repository follows the portable Agent Skills directory and `SKILL.md` format. Actual support depends on whether the agent or client implements that specification. The included installer targets Codex.

The included [`agents/openai.yaml`](java-api-logging-standards/agents/openai.yaml) provides optional display metadata for OpenAI-based hosts that recognize this file. It is not evidence of compatibility with every OpenAI product or with any other agent. This repository does not yet publish a tested agent compatibility matrix.

## Installation

Download or clone this repository and make sure Python 3 is available. From the root of your target project, run the installer using the path to your checkout.

```bash
# Install all skills in this project
python3 "/path/to/hazforge-skills/install.py"

# Install all skills for your user
python3 "/path/to/hazforge-skills/install.py" --global
```

The project destination is `.agents/skills/`. Global installation uses `~/.agents/skills/`. Running the installer again preserves existing skill folders and adds any missing ones. Open a new Codex session in the target project after installing.

### Install a single skill in another repository

1. In your terminal, go to the root of the repository where you want to use the skill.

   ```bash
   cd "/path/to/your-repository"
   ```

2. Run the installer from your copy of `hazforge-skills` with `--skill NAME`.

   ```bash
   python3 "/path/to/hazforge-skills/install.py" --skill java-api-logging-standards
   ```

   To look up available skill names, run `python3 "/path/to/hazforge-skills/install.py" --list`.

3. Open a new Codex session in the target repository. In this example, the skill is installed in `.agents/skills/java-api-logging-standards/`.

## Quick start

After installation, ask the agent to use the skill and state the intended mode. For example:

```text
Use java-api-logging-standards in audit mode to review structured logging in this Spring Boot API. Report evidence, gaps, risks, and prioritized recommendations without changing files.
```

For an authorized implementation:

```text
Use java-api-logging-standards in apply mode to implement the approved logging plan. Preserve the current framework and logging backend, add the necessary tests, and report rollback steps.
```

Validate a captured JSON Lines file directly from the skill directory:

```bash
python3 scripts/validate_logging.py path/to/events.jsonl
```

The validator uses only Python's standard library, sends no data, and exits with a nonzero status when an event violates contract v1.

## Repository structure

```text
hazforge-skills/
├── install.py
├── README.md
├── README.pt-BR.md
├── CONTRIBUTING.md
├── CONTRIBUTING.pt-BR.md
├── SECURITY.md
├── SECURITY.pt-BR.md
├── CODE_OF_CONDUCT.md
├── CODE_OF_CONDUCT.pt-BR.md
├── java-api-logging-standards/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── assets/
│   │   ├── examples/
│   │   ├── quarkus/
│   │   └── spring/
│   ├── references/
│   └── scripts/
│       └── validate_logging.py
├── database-design/
│   ├── SKILL.md
│   ├── agents/
│   ├── assets/templates/
│   └── references/
├── python-best-practices/
│   ├── SKILL.md
│   ├── agents/
│   └── references/
├── python-mcp-best-practices/
│   ├── SKILL.md
│   ├── agents/
│   ├── evals/
│   └── references/
└── docker-best-practices/
    ├── SKILL.md
    ├── agents/
    ├── assets/templates/
    ├── references/
    │   └── stacks/
    └── scripts/validate.sh
```

Skills are currently stored at the repository root. Contributors should preserve this convention unless a separately reviewed migration updates installation and links safely.

## Creating a skill

Create a lowercase, hyphenated directory whose name matches the required `name` field in `SKILL.md`:

```text
my-skill/
├── SKILL.md
├── scripts/       # optional executable tools
├── references/    # optional detailed guidance
└── assets/        # optional templates and resources
```

At minimum, `SKILL.md` must contain YAML frontmatter followed by Markdown instructions:

```yaml
---
name: my-skill
description: Explain what the skill does and when an agent should use it.
---
```

Keep the main file concise and route the agent to supporting material only when needed. Document requirements and side effects explicitly, use relative links, include deterministic scripts for fragile operations, and never commit credentials or real sensitive data. See [CONTRIBUTING.md](CONTRIBUTING.md) for the review checklist.

## Contributing

Contributions that improve existing guidance or add well-scoped skills are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) or [CONTRIBUTING.pt-BR.md](CONTRIBUTING.pt-BR.md) before opening a change. Documentation changes that affect shared information must update the English and Brazilian Portuguese versions together.

All contributors must follow the [Code of Conduct](CODE_OF_CONDUCT.md). For vulnerabilities or unsafe skill behavior, follow [SECURITY.md](SECURITY.md) instead of opening a public report containing sensitive details.

## Security

Treat every third-party skill and executable script as code: review it before installation, understand its external effects, and grant the minimum required access. The logging validator runs locally using only Python's standard library. The Docker helper uses existing optional tools and stays local by default; explicit options permit its documented network effects. Validators cannot prove complete security, legal, privacy, or ingestion compliance. See [SECURITY.md](SECURITY.md) for supported reporting procedures and operational guidance.

## License

No `LICENSE` file or explicit licensing decision exists in this checkout. Source availability alone does not grant permission to use, modify, or redistribute the repository. The maintainers must select and add a license before presenting the project as licensed open source.

## Maintainers

Maintained under the **HazForge** brand. A canonical public repository URL and private maintainer contact are not configured in this checkout; both remain publishing prerequisites.

## Skill registry and versions

[`registry.json`](registry.json) is the contract for the future Hazforge CLI.
`schemaVersion` versions the format independently of the CLI and the skills.
Each skill has a stable ID, a root-level path, a `latest` version, and a
history. For example, `java-api-logging-standards@0.1.0` points to a full
Git commit and its path in that commit, not to `main`. The initial entry is a
snapshot of content already in Git.

Skills in the checkout may not yet have a catalog release. The installer discovers these folders normally; validation requires every registered skill to exist but permits unpublished content. Register releases separately using the full content commit SHA after merging into `main`.

To register a new skill version:

1. Merge the content change and record the full commit SHA on main.
2. In a separate PR, add a `versions` entry with that SHA and the skill path
   at that commit. Set `latest` to the highest stable version.
3. Run `python3 scripts/validate_registry.py` and
   `python3 -m unittest discover -s tests`. CI also checks the prior catalog
   and rejects changes to or removal of registered versions.

Use stable [SemVer](https://semver.org/) (`X.Y.Z`): patch for compatible fixes,
minor for compatible capabilities, and major for breaking changes after 1.0.
During `0.x`, use a new minor version for breaking changes and call them out
in the PR. Registry v1 does not accept prereleases. Never reuse a version.

Leave skill folders at the repository root. The existing `install.py`
continues to install from the checkout without reading the registry.
Installing by version is for the future CLI; no npm publication is needed.
