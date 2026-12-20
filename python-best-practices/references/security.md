# Security

Validate external data at entry points. Bound input size and check type, shape, allowed values, and authorization for the operation. A valid identifier alone grants no access. Use least-privileged service identities and obtain secrets from the project's secret provider. Never embed or echo credentials, tokens, or complete sensitive payloads.

Bind SQL values with the driver's parameter syntax. For example, given an authorized account scope and a SQLite connection, keep both values separate from the query text.

```python
import sqlite3


def count_orders(db: sqlite3.Connection, account_id: int, status: str) -> int:
    row = db.execute(
        "SELECT COUNT(*) FROM orders WHERE account_id = ? AND status = ?",
        (account_id, status),
    ).fetchone()
    return row[0]
```

Map dynamic SQL identifiers to fixed trusted choices. Avoid interpolating user text into SQL or shell strings. Prefer a library call for OS operations. When a subprocess is needed, choose a trusted executable, pass arguments separately, and validate their allowed meanings, including option-like values.

Parse bounded data with a data-only format such as JSON and validate the result. Never unpickle untrusted data or pass it to eval or exec. Consider Bandit for risky code patterns and pip-audit for known dependency advisories. Review applicability, fixed versions, and compatibility before an update.

[SQLite parameter binding](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries), [subprocess security](https://docs.python.org/3/library/subprocess.html#security-considerations), and [pickle trust boundary](https://docs.python.org/3/library/pickle.html)
