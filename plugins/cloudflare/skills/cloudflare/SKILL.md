---
name: "cloudflare"
description: "Manage Cloudflare Workers, KV, R2, D1, and DNS via Cloudflare MCP"
---
# Cloudflare MCP

Use the `cloudflare` MCP server tools (`mcp__cloudflare__*`) for Workers, KV, R2, D1, DNS, and account diagnostics.

## Authentication (OAuth)

This plugin connects to Cloudflare's hosted HTTP MCP endpoint (`https://mcp.cloudflare.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login cloudflare`
- From the TUI: run `/mcp` and complete OAuth sign-in for `cloudflare`

## Common Workflows

1. **Account & zone lookup**: identify the target account, zone, and Worker service before making changes.
2. **Workers & logs**: inspect Worker deployments, bindings, tail/observability logs, and error rates.
3. **Storage (KV, R2, D1)**: inspect namespaces, buckets, and D1 schemas; run read-only D1 queries first when debugging.
4. **DNS & rules**: check DNS records, routes, and WAF/redirect settings before proposing edits.

## Safety

- Confirm with the user before deleting Workers, R2 buckets/objects, KV namespaces, D1 tables/rows, or modifying live DNS records.
- Never expose Cloudflare API tokens, secrets, or Worker secret bindings in logs.
