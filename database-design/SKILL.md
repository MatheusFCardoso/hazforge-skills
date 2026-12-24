---
name: database-design
description: Plan data architecture, choose a database technology, and model persistence structures. Use when starting or evolving a project's data layer - comparing relational, document, key-value, graph, time-series, vector, columnar, or embedded storage, designing entities, schemas, collections, indexes, or writing a database ADR or ER diagram, even if the user only asks "which database should I use?". Planning and documentation only; not for writing queries, migrations, or persistence code, or for operating a live database.
---

# Database Design

Turn requirements into a justified data architecture. Recommend the simplest design that meets current requirements and foreseeable evolution, and make every choice traceable to a requirement or a stated assumption.

## Scope

The deliverable is analysis and documentation. Do not run SQL or database commands, connect to or alter databases, create or run migrations, install dependencies, write persistence code, or modify application source. Reading code, schemas, and configuration as evidence is allowed. If asked for excluded work, say in one plain sentence that it is out of scope and that the design is what implementation needs. Do not name this skill or its process, or suggest a way around the limit.

Stay neutral about languages, frameworks, ORMs, and providers. Name a product only where the choice depends on its capabilities, and verify version-specific claims or mark them unverified.

## Workflow

Open a reference or template only when the current step needs it; do not preload or browse them.

1. **Gather evidence.** Read what already answers the questions: the conversation, project documents, existing schemas, models, and infrastructure files. Do not read secret values. Follow [requirements](references/requirements.md).
2. **Close gaps.** Separate blocking unknowns from those an explicit assumption can cover. If an unknown would change the technology or the core model, ask a short, prioritized set of questions and stop there: no recommendation yet. State what you can already conclude, without opening further files. If the user asks you to proceed anyway, label the result provisional.
3. **Select the technology** with [technology selection](references/technology-selection.md). Skip the comparison when the technology is already fixed or unchanged; note a mismatch only if it puts a requirement at risk.
4. **Model the data** with the one reference for the selected category (both only when the design mixes them, such as vectors in a relational database):
   - Relational, including embedded relational: [relational modeling](references/relational-modeling.md)
   - Anything else: [non-relational modeling](references/non-relational-modeling.md)
5. **Address cross-cutting concerns** that the requirements raise, using [data architecture](references/data-architecture.md).
6. **Present as a proposal.** List assumptions, risks, and open items, and ask the user to confirm or correct. It becomes final only on their explicit approval.

## Deliverables

Produce only what the request and project need. For a small, low-risk project, answer directly from the modeling reference, without opening any template. Otherwise, open a template only for an artifact you are actually going to deliver, and drop sections that do not apply. Use the comparison matrix only when candidates are genuinely close or a comparison was requested, and the ADR only for a decision worth recording.

| Need | Template |
| --- | --- |
| Compare technologies | [Comparison matrix](assets/templates/comparison-matrix.md) |
| Record a decision | [ADR](assets/templates/adr.md) |
| Diagram, data dictionary, structures, indexes, constraints | [Data model](assets/templates/data-model.md) |

Answer in the user's language and follow the project's naming conventions. Deliver in the conversation unless the user asks for files; write documentation where the project keeps it.

## Guardrails

- Do not invent requirements, business rules, volumes, or retention periods. Label each assumption and say what changes if it is wrong.
- Propose a second database only when a named requirement cannot be met acceptably by the first; state the synchronization, consistency, and operational cost it adds.
- Tie every index to a query or constraint. Omit speculative ones.
- Add partitioning, sharding, caching, event sourcing, replicas, or similar only on demonstrated need. Otherwise name the signal that would justify revisiting it.
