# Tool design

The model sees each tool's name, description, and schemas, competing with every other tool from every connected server. It does not see your code.

## Contents

- Granularity
- Names and descriptions
- Input contracts
- Results and structured output
- Errors the model can act on
- Effects, idempotency, and annotations
- Before and after
- Token budget
- Evolving contracts

## Granularity

Design around tasks a user would ask for, not tables or endpoints.

- **Merge** calls that are always made together, or where the model has to copy IDs from one into the next just to finish one intention. `get_customer_overview` beats five getters.
- **Split** when one tool mixes reads and writes, hides unrelated behavior behind a `mode` or `action` string, or has parameters that are only valid in some combinations.
- **Remove** overlap. If you cannot say in one sentence when to use A rather than B, the model cannot either.
- Give composed server-side operations a clear failure story: report which steps happened.

## Names and descriptions

**[Spec]** Names are case-sensitive, should be 1 to 128 characters from `A-Z a-z 0-9 _ - .`, and unique within the server.

- Use `verb_object` in the domain's words: `search_invoices`, `cancel_subscription`. Avoid `process`, `handle`, `do`, `manage`, `get_data`.
- Add a domain prefix (`billing_`) when generic names would collide with other servers.
- Describe, in this order: what it does and returns; when to use it, and when to use a named sibling instead; side effects and preconditions. Put units, formats, and examples on the parameters.
- Write for a new colleague who has not seen the system. State facts; long lists of "ALWAYS" and "NEVER" cost tokens and cause over-triggering.
- Do not put instructions about other tools' behavior or the user's conversation in a description. That is the shape of a tool-poisoning attack.
- Use server `instructions` for guidance that spans tools, such as the usual order of calls. Not every client shows it, so tools must still stand alone.

## Input contracts

Let the schema carry the rules: `Literal` or `Enum` for closed sets, `Field` constraints for ranges and patterns, `description` for meaning. Pydantic generates JSON Schema 2020-12 from them.

- Require only what cannot be defaulted safely. Do not default a destructive parameter to its destructive value.
- Accept identifiers a model can obtain from an earlier tool result. If users speak in names, accept the name or provide the search that resolves it.
- Use unambiguous names (`user_id`, not `user`) and formats (ISO 8601 dates; `amount_cents` rather than `amount`).
- Prefer a few flat parameters to deeply nested objects.
- Never accept credentials, tenant IDs, or the caller's own user ID as arguments. Derive identity from authentication.
- Check how your framework treats unknown arguments (see [versions](versions-and-sdks.md)). Where they are ignored, a misspelled optional filter silently returns unfiltered data. Echo the applied filters in the result, SDK 2.x has no switch for this on a flat signature. A model parameter with `ConfigDict(extra="forbid")` rejects unknown keys inside it, at the price of nesting the arguments under that parameter's name; accept that cost only for high-risk operations. To keep flat arguments, a server middleware can compare `tools/call` argument names with the tool's input schema and return an error result; the 2.x middleware interface is provisional, so pin the version and test it.
- Lax mode may coerce `"5"` to `5`. Where a wrong coercion matters, use `Annotated[int, Field(strict=True)]`.

## Results and structured output

A return annotation becomes the `outputSchema`, and the value is returned as `structuredContent` plus text. **[Spec]** A declared schema binds you to matching results.

- Return a Pydantic model, `TypedDict`, or dataclass with only the fields the next decision needs.
- Keep stable IDs alongside human-readable names.
- Say when the result is partial: `total`, `next_cursor`, or `truncated`, and how to narrow or continue.
- Say what an empty result means and what to try.
- Check how lists serialize: SDK 2.x emits one text block per item of a returned list. A model with an `items` field gives one block and room for paging metadata.
- Text from users, web pages, or documents is data, not instructions. Return it in clearly named fields and do not mix it with guidance to the model.
- **[Optional]** Return a resource link for large artifacts instead of inlining them.

## Errors the model can act on

**[Spec]** Execution failures, including invalid input, are results with `isError: true`, which clients pass to the model. JSON-RPC errors are for protocol problems.

State what failed, why, and what to do next: `Invoice inv_88 is already paid, so it cannot be voided. To reverse the payment use refund_invoice.`

- Schema validation failures reach the model as the framework's own Pydantic text. Where that is not enough to recover, constrain less in the type and validate in the body with a written message.
- Raise the framework's `ToolError` with a written message. Do not return `"error: ..."` as a successful result.
- Distinguish not found, not permitted, invalid input, conflict, and temporarily unavailable; say whether retrying can help.
- Never include stack traces, SQL, hostnames, or secrets. Configure masking so unexpected exceptions stay generic.

## Effects, idempotency, and annotations

| Annotation | Default when absent | Meaning |
| --- | --- | --- |
| `readOnlyHint` | false | Does not modify anything |
| `destructiveHint` | true | May delete or overwrite (only meaningful for writes) |
| `idempotentHint` | false | Repeating with the same arguments adds no effect (writes) |
| `openWorldHint` | true | Touches external entities |

Set them accurately, because defaults are pessimistic. They inform client interfaces; they enforce nothing, and clients must treat them as untrusted unless they trust the server.

For writes:

- Make repeats safe, because models and clients retry. Prefer setting a state to toggling or incrementing.
- For increments and appends, take a key the model can get from the task itself (delivery note, invoice number) or one issued by a preview step; a model cannot be relied on to reuse a random key it invented. Scope it to the principal and operation, return the stored outcome for an identical repeat, reject the same key with different arguments, and keep it where every instance and restart can see it.
- When opposite directions carry different permissions or risks, use two tools rather than one signed quantity.
- Separate preview from commit for consequential actions, and bind the commit to what was previewed (see [security](security.md#destructive-operations)).
- Cap bulk operations.

## Before and after

### A vague, unbounded, leaky lookup

Weak:

```python
from mcp.server import MCPServer

mcp = MCPServer("crm")


@mcp.tool()
def get_data(query: str, type: str = "all") -> str:
    """Gets data."""
    ...
```

The name and description do not say what data. `type` hides unknown values, the result has no size limit, and `query` invites SQL.

Improved:

```python
from typing import Annotated, Literal

from mcp.server import MCPServer
from mcp_types import ToolAnnotations
from pydantic import BaseModel, Field

mcp = MCPServer("crm")


class Customer(BaseModel):
    customer_id: str
    name: str
    status: Literal["active", "churned"]


class CustomerPage(BaseModel):
    customers: list[Customer]
    applied_status: str | None
    next_cursor: str | None


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
def search_customers(
    name_contains: Annotated[str, Field(min_length=2, description="Part of the customer name")],
    status: Literal["active", "churned"] | None = None,
    limit: Annotated[int, Field(ge=1, le=50)] = 10,
    cursor: Annotated[
        str | None,
        Field(pattern=r"^cus_[0-9]+$", description="next_cursor from the previous page"),
    ] = None,
) -> CustomerPage:
    """Find customers by name. Returns IDs for use with get_customer_overview.

    Use search_invoices instead when you have an invoice number.
    """
    rows = [Customer(customer_id="cus_1", name="Acme Ltda", status="active")]
    matches = sorted(
        (
            c
            for c in rows
            if name_contains.lower() in c.name.lower()
            and status in (None, c.status)
            and (cursor is None or c.customer_id > cursor)
        ),
        key=lambda c: c.customer_id,
    )
    page = matches[:limit]
    return CustomerPage(
        customers=page,
        applied_status=status,
        next_cursor=page[-1].customer_id if len(matches) > limit else None,
    )
```

The cursor is a keyset position (the last ID returned), so rows added or removed between pages do not shift it as an offset would. In a database, apply the same condition and order in the query. If a cursor is only valid with the same filters, say so or encode the filters in it.

### A multiplexed write

Weak: `manage_subscription(action: str, id: str, data: dict)`. The model must guess the verbs and the shape of `data`, and no annotation can be true for every action.

Improved: `change_subscription_plan(subscription_id, plan: Literal[...], effective: Literal["now", "next_cycle"])` and `cancel_subscription(subscription_id, reason)`, each with its own schema, permission, and annotations.

### Overlapping searches

Weak: `search`, `find_records`, and `query_orders`, all returning orders.

Improved: one `search_orders` with explicit filters. Keep the old names as aliases only during a deprecation window, because keeping them listed preserves the ambiguity.

## Token budget

Definitions are sent with every conversation; results accumulate in context. Measure both (see [evaluation](testing-evaluation.md)).

- Remove redundant tools before shortening good descriptions.
- Output schemas are part of the definitions; a rich return type buys validation at a token cost.
- Default page sizes small and enforce a maximum; also cap total characters.
- Offer `detail: Literal["summary", "full"]` when the two audiences really differ.
- Filter, sort, and aggregate on the server. `count_orders_by_status` beats returning every order.
- Omit nulls, internal fields, and repeated metadata. A serialized structured result also appears as text, so large objects cost twice in some clients.
- **[Optional]** With many tools, split into focused servers or use a client or framework tool-search feature. Do not replace clear tools with one generic `execute` to save tokens.

## Evolving contracts

| Compatible | Breaking |
| --- | --- |
| New tool; new optional parameter with the old behavior as default; new result field | Rename or removal; new required parameter; narrower type or enum; changed default, units, or meaning |

A description edit changes model behavior even though no schema changed, so rerun the selection evaluation. For a breaking change, add the new tool beside the old one, say in the old description what replaces it, and remove it after callers move. Snapshot-test `tools/list` so changes are deliberate.

Sources: [tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), [structured output](https://py.sdk.modelcontextprotocol.io/servers/structured-output/), [Pydantic](https://docs.pydantic.dev/latest/concepts/json_schema/).
