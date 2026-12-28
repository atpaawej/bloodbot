---
name: "clickhouse"
description: "Run analytical SQL queries and inspect ClickHouse tables and schemas via ClickHouse MCP"
---
# ClickHouse MCP

Use the `clickhouse` MCP server tools (`mcp__clickhouse__*`) for analytical SQL queries, databases, tables, and schema inspection.

## Setup & Environment Variables

This plugin runs `mcp-clickhouse` locally over stdio via `uvx`. Configure connection settings in your environment before connecting:

- `CLICKHOUSE_HOST` — ClickHouse hostname (e.g., `localhost` or your ClickHouse Cloud host)
- `CLICKHOUSE_PORT` — port (`8443` for HTTPS cloud, `8123` for local HTTP)
- `CLICKHOUSE_USER` — database username
- `CLICKHOUSE_PASSWORD` — database password
- `CLICKHOUSE_SECURE` — `true` for TLS/HTTPS, `false` for plain HTTP (optional)
- `CLICKHOUSE_DATABASE` — default database name (optional)

## Common Workflows

1. **Schema discovery**: list databases, tables, engines, partitioning, and sorting keys before querying large datasets.
2. **Bounded analytics**: always filter on partition/time keys and apply `LIMIT` when exploring tables.
3. **Performance checks**: inspect query plans (`EXPLAIN`), row counts, and materialized view definitions for slow queries.
4. **Data quality**: verify null rates, timestamp ranges, and deduplication behavior (`ReplacingMergeTree`, `FINAL`).

## Safety

- Confirm with the user before running `DROP`, `TRUNCATE`, `ALTER TABLE ... DELETE/UPDATE`, or heavy unbounded full-table scans on production.
- Never print ClickHouse passwords or API tokens in responses or logs.
