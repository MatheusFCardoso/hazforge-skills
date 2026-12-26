# Security

Assume a caller can send any arguments, and that a well-meaning model can be steered by text it read elsewhere. The controls live in the server.

## Contents

- Authentication and authorization
- Tokens
- Network exposure
- Untrusted input
- Prompt injection and tool poisoning
- Destructive operations
- Secrets, sensitive data, limits, and audit

## Authentication and authorization

Authorization is optional in the protocol, but a remote server with private data or side effects needs it. stdio servers take credentials from the environment and do not use the HTTP authorization flow.

For HTTP, an MCP server is an OAuth **resource server**. **[Spec]** when it implements authorization:

- Publish Protected Resource Metadata (RFC 9728); answer 401 with `WWW-Authenticate`, and 403 `insufficient_scope` when scope is missing.
- Accept only tokens issued for this server (audience, RFC 8707), sent in the `Authorization` header, never in the query string.

Use an existing identity provider. Writing an authorization server is rarely justified. Clients now register preferably through Client ID Metadata Documents or pre-registration; Dynamic Client Registration is deprecated.

SDK 2.x:

```python
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import AnyHttpUrl

RESOURCE = "https://mcp.example.com/mcp"


class Verifier(TokenVerifier):
    async def verify_token(self, token: str) -> AccessToken | None:
        # Verify signature, issuer, expiry, and audience with the identity
        # provider or a maintained JWT library. Return None on any failure.
        return None


mcp = MCPServer(
    "notes",
    token_verifier=Verifier(),
    auth=AuthSettings(
        issuer_url=AnyHttpUrl("https://auth.example.com"),
        resource_server_url=AnyHttpUrl(RESOURCE),
        required_scopes=["notes:read"],
        validate_token_resource=True,
    ),
)


@mcp.tool()
def delete_note(note_id: str) -> str:
    """Permanently delete one of your notes."""
    token = get_access_token()
    if token is None or "notes:write" not in token.scopes:
        raise ToolError("This action needs the notes:write permission.")
    # Then check that token.subject owns note_id before deleting.
    return f"Deleted {note_id}."
```

`validate_token_resource=True` checks `AccessToken.resource`, so the verifier must fill it from the token. In FastMCP use its providers (`JWTVerifier` with `issuer` and `audience`, `RemoteAuthProvider`) and `@mcp.tool(auth=require_scopes("notes:write"))`. Auth does not apply to FastMCP or SDK custom routes; protect them yourself.

Authorization has two levels, both checked on every call: may this principal use this operation, and may it touch this particular object. Missing the second lets one user read another's data by changing an ID. Grant the narrowest scopes and downstream roles, separate read from write, and avoid wildcard scopes. Hiding a tool from the list is convenience, not enforcement, unless the server also rejects the call.

## Tokens

No tool parameter should ask the model for a token, password, or API key. It puts the secret into model context, transcripts, and logs, and lets the caller choose whose credential is used.

**[Spec]** Do not accept tokens issued for other services, and do not pass the client's token to a downstream API. Forwarding breaks audience restriction, audit, and revocation. Obtain a separate downstream credential: the server's own, or a token exchange for the user.

A server that proxies a third-party OAuth provider with one static client ID can become a confused deputy: require per-client consent before redirecting, exact redirect URI matching, and single-use short-lived `state`. Prefer a maintained proxy implementation and follow the [security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices).

## Network exposure

DNS rebinding lets a web page reach a server on your machine or network. **[Spec]** Validate `Origin`; bind local servers to `127.0.0.1`.

| Stack | Default | Behind a real hostname |
| --- | --- | --- |
| SDK 2.x | Loopback Host and Origin only | `transport_security=TransportSecuritySettings(allowed_hosts=[...], allowed_origins=[...])` |
| SDK 1.x (`FastMCP`, default host) | Loopback allow-list enabled | Set `transport_security` explicitly |
| FastMCP 4 | Automatic only for `run()` on a loopback host; **off for `run()` on any other host, such as `0.0.0.0`, and for `http_app()`** | `host_origin_protection=True`, `allowed_hosts=[...]`, `allowed_origins=[...]` |

Verify with a request carrying a forged `Host` or `Origin`. Terminate TLS in front of the server. Host validation is not authentication, and CORS is neither.

## Untrusted input

| Risk | Control |
| --- | --- |
| SQL injection | Bound parameters; allow-list identifiers and sort orders; read-only role for read tools |
| Command injection | No shell; argument lists to `subprocess.run`; reject values beginning with `-` where they could become options |
| Path traversal | Resolve, then require containment in an allowed root |
| SSRF | Allow-list hosts; see below |
| Resource exhaustion | Bound lengths, list sizes, page sizes, decompression, and regular expressions |

```python
from pathlib import Path


def resolve_inside(root: Path, relative: str) -> Path:
    base = root.resolve()
    candidate = (base / relative).resolve()
    if not candidate.is_relative_to(base):
        raise ValueError("Path is outside the allowed directory")
    return candidate
```

This rejects `..`, absolute paths, and symlinks that already point outside. It cannot stop a symlink swapped in between check and use; if others can write to the directory, isolate at the OS level. The default resource-template checks in SDK 2.x and FastMCP cover URI parameters only, not tool arguments.

For SSRF, prefer mapping an ID to a configured URL over accepting URLs. If URLs are required: HTTPS only, an allow-list of hosts, no automatic redirects (or validate each hop), and enforcement at the network egress. Checking the resolved IP in application code alone is defeated by DNS changes between check and connect. Block loopback, private, link-local, and cloud metadata ranges.

Schema validation checks shape, not authority. "Sanitizing" text cannot make it safe for every consumer; encode or parameterize for the specific sink.

## Prompt injection and tool poisoning

No filter reliably detects injected instructions. Limit what a hijacked model can do:

- Separate tools that read untrusted content from tools that send data out or write; require confirmation for the latter. Private data, untrusted content, and an outbound channel together allow exfiltration.
- Label provenance in results and never concatenate external text into descriptions, instructions, or prompts.
- Keep tool definitions static and code-reviewed. Do not build descriptions from database rows or remote configuration.
- When aggregating or proxying third-party servers, pin versions and review definition changes.

## Destructive operations

Require, as the risk warrants: a distinct scope; a preview that returns what will be affected; a commit that carries a short-lived, server-signed token bound to the user and that exact preview; a confirmation from the person through elicitation where supported; idempotency; limits on blast radius; and recovery (soft delete, backup). A `confirm: bool` argument is filled in by the model, so it is not human approval.

## Secrets, sensitive data, limits, and audit

- Load secrets from the environment or a secret manager; never return them, log them, or place them in images or repository files. Rotate on exposure.
- Return the minimum personal data. Do not cache per-user results under a shared key, and set `cacheScope` to `private` for them. Keep no user data in module globals.
- Rate limit per principal and per costly tool; bound concurrency, execution time, payload size, and downstream spend. Behind several instances the limit needs shared state or a gateway.
- Audit writes and denials: time, principal, client, tool, target IDs, outcome, correlation ID. Exclude secrets and full payloads, and protect the audit trail from the principals it records.

Sources: [authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [SDK authorization](https://py.sdk.modelcontextprotocol.io/run/authorization/), [SDK deployment](https://py.sdk.modelcontextprotocol.io/run/deploy/), [FastMCP HTTP](https://gofastmcp.com/docs/deployment/http).
