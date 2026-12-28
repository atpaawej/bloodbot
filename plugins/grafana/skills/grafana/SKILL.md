---
name: "grafana"
description: "Explore Grafana Cloud dashboards, run PromQL/LogQL queries, and inspect alerts via Grafana MCP"
---
# Grafana MCP

Use the `grafana` MCP server tools (`mcp__grafana__*`) to inspect Grafana Cloud dashboards, run PromQL/LogQL queries, and check alert rules.

## Authentication (OAuth)

This plugin uses Grafana Cloud's hosted HTTP MCP endpoint (`https://mcp.grafana.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login grafana`
- From the TUI: run `/mcp` and complete OAuth sign-in for `grafana`

## Common Workflows

1. **Dashboards**: find dashboards by folder, tag, or service name, and inspect panel queries to reuse existing metric definitions.
2. **PromQL**: query Prometheus metrics with explicit time ranges and step intervals to verify SLIs, error budgets, and resource usage.
3. **LogQL**: search Loki logs scoped by namespace/service labels and extract error patterns around incident timestamps.
4. **Alerts**: list firing alerts and inspect alert rule expressions and evaluation windows.

## Safety

- Always bound PromQL and LogQL time ranges to avoid expensive queries on high-cardinality data.
- Confirm with the user before editing dashboards, silencing alerts, or changing alert rule definitions.
- Redact tokens or sensitive fields surfaced in Loki logs before sharing.
