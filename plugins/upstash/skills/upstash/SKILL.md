---
name: "upstash"
description: "Manage Upstash Redis, QStash, Workflow, and Vector resources via Upstash MCP"
---
# Upstash MCP

Use the `upstash` MCP server tools (`mcp__upstash__*`) for serverless Redis, QStash, Workflow, and Vector databases.

## Authentication (OAuth)

This plugin connects to Upstash's hosted HTTP MCP endpoint (`https://mcp.upstash.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login upstash`
- From the TUI: run `/mcp` and complete OAuth sign-in for `upstash`

## Common Workflows

1. **Redis operations**: list databases, inspect key patterns/TTLs, and run targeted read/write commands for debugging caches or rate limits.
2. **QStash & Workflow**: inspect schedules, queues, dead-letter messages, and workflow run statuses.
3. **Vector indexes**: check index dimensions, metrics, and metadata before upserting or querying vectors.
4. **Usage & diagnostics**: review database metrics, command counts, and error logs when diagnosing latency or spikes.

## Safety

- Confirm with the user before running `FLUSHDB`/`FLUSHALL`, deleting Redis databases/keys in bulk, or purging QStash schedules/queues.
- Avoid printing REST tokens or signing keys in responses or logs.
