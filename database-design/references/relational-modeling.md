# Relational modeling

Work through the three levels in order, so business questions are settled before engine details.

## Conceptual

Entities, relationships, cardinalities with optionality (zero-or-one, exactly-one, many), and business rules in domain language. No keys or types. Flag rules you inferred rather than received.

## Logical

- Attributes, with required or optional and uniqueness, including composite and conditional uniqueness.
- Primary and foreign keys. Resolve many-to-many through an associative entity, which holds the relationship's own attributes.
- Normalize to third normal form by default. Denormalize only for a named query or a historical snapshot (such as the price at time of sale), and say how the copy stays correct.
- Integrity rules: which are declarative constraints and which require transactional logic in the application.

## Physical

- Types for the chosen engine. Exact numeric types for money, with currency; timestamps with an unambiguous time zone; no free text where a constrained domain exists.
- Constraints: not null, unique, check, foreign keys, and the delete and update behavior of each relationship.
- Defaults only where the value is correct whenever omitted.
- Naming: follow the project's convention; otherwise `snake_case`, one consistent singular or plural choice, `<table>_id` for foreign keys.

## Identifiers

| Strategy | Choose when | Cost |
| --- | --- | --- |
| Sequential integer | One writer database; compact keys matter | Guessable and coordinated |
| Time-ordered UUID or similar | IDs generated outside the database or merged across sources | Larger; exposes creation time |
| Random UUID | Unpredictability matters and write volume is modest | Poor index locality |
| Natural key | Truly immutable and externally guaranteed | Painful to change |

A surrogate key does not replace a unique constraint on the natural identifier. An unguessable ID does not replace authorization.

## Indexes

Primary keys and unique constraints are usually indexed already; confirm whether the engine indexes foreign keys. For each additional index, record the query it serves, column order (equality first, then range or sort), and its write and storage cost. Consider partial or covering indexes where supported. Leave the rest until measurement shows a need.

Present structures as tables, not as executable DDL.
