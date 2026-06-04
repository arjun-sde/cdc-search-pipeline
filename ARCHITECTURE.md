# Architecture

## Objective

This repo models a production-style CDC path from PostgreSQL into a search index while exposing an ecommerce-style API layer for writes and search.

## Runtime Shape

```text
FastAPI Catalog API
    |
    +--> Product CRUD -> PostgreSQL
    |
    +--> Product Search -> Search Engine
    |
    v
Application Writes
    |
    v
PostgreSQL
    |
    v
WAL (wal_level=logical)
    |
    v
Publication + Replication Slot
    |
    v
Debezium PostgreSQL Connector
    |
    v
Kafka Topic
    |
    v
CDC Listener Service
    |
    +--> Debezium Event Parser
    |
    +--> Search Sink Factory
             |
             +--> OpenSearch Sink
             +--> Elasticsearch Sink
             +--> Mock Search Sink
    |
    v
Search Index
```

## Listener Responsibilities

- Consume CDC events from Kafka or a local simulation source.
- Normalize Debezium envelopes into internal change events.
- Apply idempotent upsert/delete operations to the configured search provider.
- Keep provider-specific HTTP details behind the sink interface.

## API Responsibilities

- Accept product create, update, read, and delete requests against PostgreSQL.
- Expose a direct search endpoint backed by OpenSearch, Elasticsearch, or the mock provider.
- Keep search reads separate from source-of-truth writes to reflect eventual consistency.

## Boundaries

### Consumer Layer
- Owns message intake.
- Does not know table-specific indexing rules.

### Parser Layer
- Owns Debezium envelope decoding.
- Produces a provider-agnostic internal change event.

### Search Sink Layer
- Owns index creation and document write/delete behavior.
- Is selected by configuration through a factory.

## Simulation Mode

Simulation mode reads newline-delimited Debezium-style JSON events from `samples/debezium/products-cdc.jsonl` and writes the resulting search projection to `var/mock-search-index/products.json`.

This allows the repo to demonstrate:
- Debezium event semantics
- replay-safe indexing
- provider abstraction

without needing Kafka or OpenSearch at development time.

## Current Scope

- One logical table: `public.products`
- One consumer process
- One search projection index: `products`

## Planned Extension Points

- Multiple table handlers with per-table document transforms
- Dead-letter queue strategy for poison messages
- Bulk indexing and backoff policies
- Observability via structured logs and metrics
