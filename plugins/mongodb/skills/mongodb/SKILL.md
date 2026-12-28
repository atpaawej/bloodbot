---
name: "mongodb"
description: "Query MongoDB collections, manage indexes, and inspect Atlas clusters via MongoDB MCP"
---
# MongoDB MCP

Use the `mongodb` MCP server tools (`mcp__mongodb__*`) for database queries, aggregations, indexes, and Atlas management.

## Setup & Environment Variables

This plugin runs `mongodb-mcp-server` locally over stdio via `npx`. Configure credentials in your environment before connecting:

- `MDB_MCP_CONNECTION_STRING` — MongoDB connection URI for direct database access (e.g., local or Atlas cluster)
- `MDB_MCP_API_CLIENT_ID` and `MDB_MCP_API_CLIENT_SECRET` — optional Atlas API credentials for cluster/project administration
- Set `MDB_MCP_READ_ONLY=true` when you only need read-only inspection

## Common Workflows

1. **Inspect topology**: list databases, collections, and sample documents to verify schema shapes before writing queries.
2. **Queries & aggregations**: use projections and `limit` on exploratory queries; review aggregation pipelines stage by stage.
3. **Index analysis**: check existing indexes and run `explain` plans before creating or dropping indexes.
4. **Atlas management**: inspect cluster status, IP access lists, and project resources when Atlas API env vars are configured.

## Safety

- Confirm with the user before dropping databases/collections, running bulk `deleteMany`/`updateMany`, or deleting Atlas clusters.
- Never echo connection strings, passwords, or Atlas client secrets into logs.
