# cdc-search-pipeline

Production-style CDC demo that streams PostgreSQL changes into a search index using Debezium semantics and a replaceable search sink, with a FastAPI layer for product CRUD and search.

## What This Repo Demonstrates

- PostgreSQL WAL-based Change Data Capture
- Logical replication with publications and replication slots
- Debezium event envelopes
- Kafka as the event transport
- A FastAPI catalog API for writes and search
- A listener service that projects relational changes into search
- Provider abstraction for OpenSearch and Elasticsearch
- A local simulation mode that works without Kafka

## Architecture

```text
FastAPI -> PostgreSQL -> WAL -> Publication -> Debezium -> Kafka -> Listener -> Search Index
```

Detailed runtime notes live in `ARCHITECTURE.md`.

## Repo Layout

```text
app/
  api/              FastAPI routes
  consumers/        Event sources: file simulation and Kafka adapter
  core/             Settings and logging
  dao/              PostgreSQL access
  parsers/          Debezium envelope normalization
  pipeline/         Pipeline orchestration
  schemas/          Internal change event schema
  search/           Search sink interface, factory, provider implementations
  search_queries/   Search read/query abstractions
  search_indexers/  CDC-to-search orchestration
  services/         Product and search services
connectors/         Kafka Connect payloads
docker/             Local infra bootstrap assets
samples/            Debezium sample events for simulation mode
tests/              Parser and pipeline tests
```

## Quick Start

### 1. Run the API

```bash
make api
```

### 2. Run the local CDC simulation worker

```bash
make simulate
```

By default this:
- reads `samples/debezium/products-cdc.jsonl`
- uses the `mock` search provider
- writes the projected search documents to `var/mock-search-index/products.json`

### 3. Run tests

```bash
python3 -m unittest discover -s tests -v
```

### 4. Run the full infra stack

```bash
docker compose up --build
```

Services included:
- PostgreSQL configured for logical replication
- Zookeeper
- Kafka
- Debezium Connect
- OpenSearch
- FastAPI catalog API
- CDC listener service

## Register the Debezium Connector

After `docker compose up`:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  -d @connectors/postgres-connector.json
```

## Environment

Copy `.env.example` into `.env` and adjust as needed.

Important variables:
- `CDC_SOURCE_MODE=simulate|kafka`
- `SEARCH_PROVIDER=mock|opensearch|elasticsearch`
- `SEARCH_BASE_URL=http://localhost:9200`
- `KAFKA_BOOTSTRAP_SERVERS=localhost:9092`
- `KAFKA_TOPIC=ecommerce.public.products`
- `DATABASE_URL=postgresql://postgres:postgres@localhost:5432/ecommerce`

## API Surface

### Product writes

- `POST /api/v1/products`
- `GET /api/v1/products/{product_id}`
- `PUT /api/v1/products/{product_id}`
- `DELETE /api/v1/products/{product_id}`

These operate on PostgreSQL, which remains the source of truth.

### Product search

- `GET /api/v1/products/search?q=keyboard&min_price=50&max_price=200&in_stock=true`

This endpoint queries the configured search provider directly. In the real CDC path, search results lag writes until Debezium events are consumed and indexed.

## Debezium Operations Handled

- `c` create
- `u` update
- `d` delete
- `r` snapshot read

The listener maps `c`, `u`, and `r` to upsert operations and maps `d` to a document delete.

## Why The Sink Abstraction Exists

The CDC pipeline should not care whether the target is OpenSearch or Elasticsearch. The listener writes through a single sink interface and the provider is selected by configuration through a factory.

That keeps:
- Debezium parsing stable
- provider-specific HTTP behavior isolated
- the project easy to extend for different CSP preferences

## Current Scope

- Single table demo: `public.products`
- Document id derived from the table primary key field `id`
- Minimal projection: the relational row becomes the indexed document
- Search API supports free-text query, price range, active flag, and stock filter

## Next Steps

- Add a DLQ flow for malformed events
- Add per-table projection transformers
- Add bulk indexing and retry policy
- Add metrics and health endpoints
