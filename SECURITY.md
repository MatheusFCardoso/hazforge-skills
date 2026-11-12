# Security policy

**English** | [Português (Brasil)](SECURITY.pt-BR.md)

Agent Skills can influence tools, file access, network use, and external systems. Review skill instructions and executable files as code before installing or invoking them.

## Supported versions

This repository does not publish releases or versioned support branches. Security fixes apply to the latest revision on the canonical default branch once a public remote is established. No other version is currently designated as supported.

## Reporting a vulnerability

Do not disclose vulnerabilities, credentials, sensitive logs, or exploit details in a public issue.

This checkout does not yet publish a private security contact or canonical hosting URL. Until maintainers add one, use the hosting provider's private vulnerability-reporting feature if it is enabled. If no private channel is available, open a public issue requesting private contact without including sensitive details.

A useful report includes:

- the affected skill and files;
- the observed and expected behavior;
- a minimal reproduction using synthetic data;
- potential impact and required permissions;
- suggested mitigation, if known.

Maintainers should acknowledge receipt, assess severity and affected revisions, coordinate a fix and disclosure timeline, and credit the reporter when requested and appropriate. No response-time commitment is published until a staffed private contact is configured.

## Security expectations

- Inspect `SKILL.md`, `scripts/`, referenced resources, and changes since the reviewed revision.
- Grant the agent and its tools only the access required for the task.
- Pin or record reviewed revisions when reproducibility matters.
- Never commit secrets, private keys, tokens, production logs, or unnecessary personal data.
- Use synthetic fixtures. Sanitize logs before sharing them with an agent or validator.
- Require explicit authorization for external mutations, infrastructure changes, and destructive operations.
- Verify version-specific instructions against authoritative documentation before applying them.
- Treat validators as limited controls, not proof of complete security, privacy, or regulatory compliance.

The `java-api-logging-standards` validator runs locally using Python's standard library and sends no data. Its secret-pattern checks are intentionally limited and do not replace data review or threat modeling.

## Maintainer publishing checklist

Before public release, maintainers should configure a canonical remote, enable private vulnerability reporting or publish a monitored security address, select a license, and update this policy with supported versions and response expectations.
