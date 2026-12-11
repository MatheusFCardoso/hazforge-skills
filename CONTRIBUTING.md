# Contributing to hazforge-skills

**English** | [Português (Brasil)](CONTRIBUTING.pt-BR.md)

Thank you for helping improve `hazforge-skills`. Contributions should remain accurate, narrowly scoped, safe to inspect, and easy to maintain.

## Before you start

1. Read the target `SKILL.md` and only the supporting files relevant to the change.
2. Search existing work before proposing a duplicate skill or convention.
3. For a new skill, explain its audience, activation conditions, boundaries, requirements, and expected side effects.
4. Keep behavior changes separate from documentation-only changes when practical.
5. Do not include credentials, production logs, personal data, or proprietary material.

## Skill layout and metadata

Each skill lives in a lowercase, hyphenated directory at the repository root. Its required `SKILL.md` starts with valid YAML frontmatter:

```yaml
---
name: skill-directory-name
description: State what the skill does and when an agent should use it.
---
```

Follow the [Agent Skills specification](https://agentskills.io/specification):

- `name` must match the parent directory and use lowercase letters, digits, and single hyphens only.
- `description` must identify both capability and activation context.
- Keep `SKILL.md` focused; place detailed material in `references/` and load it conditionally.
- Put deterministic executable helpers in `scripts/` and reusable templates or fixtures in `assets/`.
- Use relative paths and ensure every referenced file exists.
- State dependencies, network needs, permissions, mutations, and destructive or external actions explicitly.
- Do not claim compatibility with an agent, framework version, or service without evidence.

Do not change an existing skill's behavior incidentally while reorganizing or translating documentation.

## Documentation

English is the default repository language and Brazilian Portuguese is maintained in parallel. When shared content changes, update the corresponding `*.pt-BR.md` file in the same contribution. Preserve commands, paths, identifiers, and code examples across translations; translate the explanation naturally rather than word for word.

Links must be relative for repository files and point to authoritative sources for external technical claims. Do not add badges for CI, releases, coverage, packages, or licenses that do not exist.

## Validation

Before submitting a change:

1. Confirm that YAML frontmatter parses and that each skill name matches its directory.
2. Check every relative Markdown link and referenced path.
3. Run new or modified scripts against safe synthetic fixtures.
4. For `java-api-logging-standards`, run:

   ```bash
   python3 java-api-logging-standards/scripts/validate_logging.py \
     java-api-logging-standards/assets/examples/valid-events.jsonl
   ```

   The valid fixture must pass. The invalid fixture is expected to return a nonzero status.

5. Confirm that English and Portuguese documentation have equivalent sections and commands.
6. Review the diff for secrets, generated caches, unrelated edits, and unsupported claims.

## Docker skill validation

For `docker-best-practices`, run the helper against a target project with known Docker inputs and inspect both results and coverage:

```bash
bash -n docker-best-practices/scripts/validate.sh
bash docker-best-practices/scripts/validate.sh --project-dir /path/to/project
python3 -m unittest discover -s tests
```

Tests use temporary synthetic fixtures and simulated tools; they need no Docker daemon or optional packages. Run ShellCheck when available. Missing optional tools are reported, never installed automatically. Check that the default performs no network checks or BuildKit invocation and that error output does not expose secrets. Validate templates only after replacing their documented application-specific placeholders. Keep content changes separate from catalog releases; an unpublished skill may be installed from the checkout before its release is registered.

## Change review

A contribution should describe:

- the problem and intended reader;
- files and behavior affected;
- evidence for version-specific or compatibility claims;
- validation performed and results;
- security, privacy, compatibility, and rollback considerations where applicable.

Reviews may request a smaller scope, stronger evidence, safer defaults, or additional fixtures. Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Report vulnerabilities according to [SECURITY.md](SECURITY.md), not in a public issue.

## Licensing note

This checkout does not contain a license. Contributors should not assume redistribution terms, and maintainers must make a licensing decision before accepting outside contributions under defined terms.
