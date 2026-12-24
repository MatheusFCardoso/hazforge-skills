# Requirements

Fill these from existing evidence first. Ask only about what is missing and would change a decision.

| Area | What to learn | Blocks a decision when |
| --- | --- | --- |
| Function | Core operations; non-functional targets such as latency or recovery | The core operations are unknown |
| Domain | Entities, relationships, business rules, invariants | No entities or rules can be identified |
| Volume | Current size, record size, growth rate, peak traffic | The order of magnitude could exceed one node |
| Access | Dominant reads and writes, ratio, lookup keys | Modeling a non-relational store |
| Queries | Joins, traversals, aggregations, search, ad hoc reporting | Query shape separates the candidates |
| Consistency | What must change atomically; tolerated staleness | Money, stock, or other invariants may be involved |
| Scale and availability | Concurrent writers, regions, offline use, downtime tolerance | Targets may require replication or distribution |
| Security and privacy | Sensitive or regulated data, tenancy, residency | Regulation or isolation may limit options |
| Cost and operations | Budget, team skills, who runs and backs up the database | Managed or self-hosted changes the answer |
| Infrastructure | Databases, platforms, and tools already in use | Unknown whether a project already has a database |

## Asking

- Ask at most five questions per round, ordered by how much the answer changes the design.
- Make them answerable: offer ranges or concrete alternatives ("hundreds, thousands, or millions of orders per month?") instead of "what are your non-functional requirements?".
- Say what each answer affects.
- Record "unknown" as an assumption with a revisit trigger; do not ask again.

Missing exact volumes rarely block a small system; missing invariants or access patterns often do.
