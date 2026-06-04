# CDC Search Pipeline Repo Rules

## Canonical Docs
- Runtime boundaries and component responsibilities: `ARCHITECTURE.md`
- Local setup, simulation flow, and commands: `README.md`
- Environment contract: `.env.example`
- Kafka Connect registration payload: `connectors/postgres-connector.json`

## Repo Intent
- This repo demonstrates a WAL-based CDC pipeline from PostgreSQL to a search engine.
- PostgreSQL remains the source of truth; search is a projection.
- The listener service owns Debezium event normalization and search index synchronization.
- The FastAPI service owns product write APIs and direct search APIs.

## Non-Negotiable Invariants
- Debezium consumes PostgreSQL logical replication through a publication and replication slot.
- The listener must treat create, update, snapshot-read, and delete as separate operations.
- Search provider selection is configuration-driven and must not leak provider specifics into the CDC parsing layer.
- Replays must be safe: document writes are idempotent by primary key.

## Structure Expectations
- Keep `app/` as the Python service root.
- Prefer interface/impl separation for replaceable integrations.
- Keep transport concerns separate from transformation concerns:
  - consumer reads events
  - parser normalizes events
  - sink writes to search
  - API writes to PostgreSQL and queries search directly

## Documentation Discipline
- Update `ARCHITECTURE.md` when component boundaries or flow shape changes.
- Update `README.md` when setup, commands, or simulation behavior changes.
- Do not leave connector assumptions only in chat history.
