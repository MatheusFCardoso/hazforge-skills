# Audit

Read-only. Do not edit files, call tools that write, or probe systems the user has not authorized. Listing tools and running existing tests against local fakes is fine.

## Method

1. Record stack and versions, transports, exposure, auth, and who the users are. Severity depends on them.
2. Inventory every tool, resource, and prompt with its effect (read, write, destructive) and authorization check.
3. Trace each argument to its sink: query, path, URL, command, template.
4. Read the published schemas as a model would.
5. Walk the checklists. Verify a suspicion by reading the code path or reproducing it safely before reporting it as fact. To reproduce safely: import the server, call it through an in-memory client with the database, HTTP client, filesystem deletes, and subprocesses replaced by fakes, and test HTTP protections against the ASGI app in process. Open no port and touch no real system.

The security and design checklists below are enough to start; open [tool design](tool-design.md) or [performance](performance-resilience.md) when a finding in that area needs detail.

## Severity

| Severity | Meaning |
| --- | --- |
| Critical | Exploitable now: code execution, unauthenticated access to private data or destructive operations, cross-user access, secret exposure |
| High | Likely serious harm under realistic conditions: injection behind auth, token passthrough, missing Origin validation, unsafe retries of writes, stdout corruption that breaks the server |
| Medium | Degrades reliability or model behavior: overlapping tools, unbounded results, no timeouts, unhelpful or leaky errors, untested contracts |
| Low | Maintainability and polish with limited effect |

Injection, traversal, or SSRF reachable without authentication is Critical. Judge by impact and likelihood in this deployment. A local single-user stdio server and a public multi-tenant one do not score the same.

## Report

Start with scope, versions, and a short verdict in plain language. If the server is already exposed and has a Critical finding, say how to contain it now (stop it or restrict network access), and leave that action to the user. Then findings, worst first:

```markdown
### [High] delete_document trusts the path argument
- **Evidence:** `server.py:41` joins `name` to `DOCS_DIR` without containment; `name="../.env"` resolves outside it.
- **Impact:** Any caller can delete files the process can write.
- **Recommendation:** Resolve and require containment; require a confirmation; add a traversal test.
- **Confidence:** Reproduced | Confirmed by reading | Suspected (what would confirm it)
```

End with what was not checked and a suggested fix order. Separate defects from optional improvements. Do not quote secret values; give their location.

## Checklists

Security:

- [ ] Remote endpoints authenticate, and tokens are checked for signature, expiry, issuer, and audience
- [ ] Each call checks permission for the operation and ownership of the object
- [ ] No client token is forwarded downstream; downstream credentials have least privilege
- [ ] Origin and Host validation is active; local servers bind to loopback
- [ ] No injection, traversal, or SSRF path from any argument or fetched content
- [ ] Destructive tools have safeguards that the model cannot satisfy by itself
- [ ] No destructive tool is annotated as read-only or non-destructive, which can make a client skip confirmation
- [ ] No tool parameter asks for a credential
- [ ] Errors and logs expose no secrets or internals
- [ ] Rate, size, time, and concurrency limits exist; writes are audited
- [ ] No per-user data in shared globals or shared cache entries

Design and development:

- [ ] Versions are pinned and imports match one stack
- [ ] Tool names and descriptions are distinct and say when to use each
- [ ] Schemas constrain values; results are bounded and typed
- [ ] Failures return `isError` with a recovery step
- [ ] Annotations are accurate
- [ ] No blocking calls on the event loop; clients are pooled and closed
- [ ] Nothing writes to stdout under stdio

Review before release:

- [ ] Protocol tests cover success, validation, and error paths
- [ ] Contract diff reviewed; breaking changes versioned
- [ ] Tool selection evaluated, or stated as not evaluated
- [ ] Deployment has health, shutdown, telemetry, and rollback
- [ ] Documentation matches configuration and behavior
