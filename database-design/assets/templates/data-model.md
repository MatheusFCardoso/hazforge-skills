# Data model: {system} (proposed)

## Business rules

| ID | Rule | Source (stated or assumed) | Enforced by |
| --- | --- | --- | --- |

## Diagram

```mermaid
erDiagram
    PARENT ||--o{ CHILD : "has"
    PARENT {
        type id PK
    }
    CHILD {
        type id PK
        type parent_id FK
    }
```

## Relationships

| From | To | Cardinality and optionality | On delete |
| --- | --- | --- | --- |

## Data dictionary

One block per table, collection, or equivalent structure.

### {structure}: {purpose}

| Field | Type | Required | Unique | Default | Key or constraint | Meaning and sensitivity |
| --- | --- | --- | --- | --- | --- | --- |

## Indexes

| Structure | Fields in order | Kind | Query or constraint served | Cost |
| --- | --- | --- | --- | --- |

## Risks and trade-offs

## Assumptions

## Open items
