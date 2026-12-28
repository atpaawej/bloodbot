---
name: "qdrant"
description: "Manage Qdrant Cloud vector clusters, collections, search, and snapshots via Qdrant MCP"
---
# Qdrant MCP

Use the `qdrant` MCP server tools (`mcp__qdrant__*`) for vector clusters, collections, points, and snapshots.

## Authentication (OAuth)

This plugin connects to Qdrant Cloud's hosted HTTP MCP endpoint (`https://api.cloud.qdrant.io/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login qdrant`
- From the TUI: run `/mcp` and complete OAuth sign-in for `qdrant`

## Common Workflows

1. **Cluster & collection discovery**: list clusters, inspect collection health, vector size, distance metric, and payload indexes.
2. **Query & validate**: inspect sample points and verify filters/payload schemas before changing indexing config.
3. **Snapshots & backups**: create or verify collection snapshots prior to bulk re-indexing or schema changes.
4. **Capacity checks**: check shard status, disk/memory usage, and optimizer state for slow or failing clusters.

## Safety

- Confirm with the user before deleting clusters, dropping collections, deleting snapshots, or overwriting/bulk-deleting points.
- Never print Qdrant API keys or sensitive payload data into logs.
