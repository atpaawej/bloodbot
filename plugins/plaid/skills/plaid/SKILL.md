---
name: "plaid"
description: "Diagnose Plaid integrations, API errors, and dashboard analytics via Plaid MCP"
---
# Plaid MCP

Use the `plaid` MCP server tools (`mcp__plaid__*`) for dashboard diagnostics, integration logs, and API analytics.

## Authentication (OAuth)

This plugin connects to Plaid's hosted HTTP MCP endpoint (`https://api.dashboard.plaid.com/mcp/`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login plaid`
- From the TUI: run `/mcp` and complete OAuth sign-in for `plaid`

## Common Workflows

1. **Error diagnostics**: inspect recent API error codes, request IDs, and failing endpoints across sandbox or production.
2. **Institution & Link health**: check Link conversion metrics, institution outages, and item health trends.
3. **Webhook & latency review**: look for webhook delivery failures, timeouts, or latency spikes affecting sync pipelines.
4. **Correlate fixes**: map dashboard diagnostics back to the exact Plaid product (Transactions, Auth, Identity, etc.) and request ID.

## Safety

- Treat financial account metadata and user identifiers as sensitive; do not copy secrets, access tokens, or PII into logs or commits.
- Confirm with the user before changing any production dashboard settings or webhook configurations.
