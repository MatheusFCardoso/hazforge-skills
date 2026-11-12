# Security, privacy, and sanitization

## Default prohibition

Do not log passwords, tokens, API keys, cookies or sessions, `Authorization` or `Proxy-Authorization` headers, database credentials, private keys, infrastructure secrets, complete bodies, or unnecessary personal data. A value is not safe merely because it already appears in an exception.

## Minimization

- Prefer a field allowlist over a blacklist.
- Log a parameterized route; discard the query string and fragment.
- Use non-sensitive internal IDs only when operationally necessary and within the retention policy.
- For email, government identifiers, phone numbers, addresses, and IP addresses, confirm legal basis and purpose, and use reduction, pseudonymization, or organization-approved hashing.
- Do not use a simple hash for values with a small search space.

## Sanitization

- Normalize CR, LF, and other control characters in untrusted values to prevent log injection.
- Keep messages fixed or parameterized and place permitted values in structured fields.
- Redact `secret=value` pairs, JWTs, bearer tokens, URLs containing userinfo, and PEM material before serialization.
- Limit the length of messages, stack traces, and external values.
- Do not expose internals in the HTTP response; logging and the API's public contract are separate decisions.

## Exceptions

Map to a safe type and code. `error.message` and `error.stack` are potential sources of PII and secrets. Production stack traces require an explicit policy with appropriate retention and access; avoid duplicating them across layers.

The validator detects obvious patterns; it does not prove compliance with privacy laws and does not replace data review, threat modeling, or ingestion controls.
