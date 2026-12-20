# Testing

Keep the project's test runner. Prefer pytest for new projects. Start with the public behavior that would regress. Use a unit test for a pure decision, an integration test for interaction with a real dependency such as a temporary database, and an end-to-end test when the deployed entry point or wiring is the risk.

For the [port parser](error-handling.md), put the following tests alongside that example's definitions in a test module. Each parameter arranges one input. Calling the parser exercises the behavior, and the assertion checks its contract.

```python
import pytest


@pytest.mark.parametrize("text, expected", [("1", 1), ("8080", 8080), ("65535", 65535)])
def test_valid_port(text, expected):
    assert parse_port(text) == expected


@pytest.mark.parametrize("text", ["0", "65536", "", "abc"])
def test_invalid_port(text):
    with pytest.raises(InvalidPort):
        parse_port(text)
```

Keep setup local unless a fixture clarifies ownership or cleanup. Use temporary directories and controlled clocks to make tests repeatable in any order. Mock external boundaries when a live dependency would make a unit test slow or nondeterministic. Avoid asserting private call sequences when an observable result captures the requirement. Use coverage gaps to find missing cases, including error paths. A higher percentage alone does not establish correctness.

[pytest good practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
