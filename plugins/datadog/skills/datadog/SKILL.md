---
name: "datadog"
description: "Query Datadog metrics, logs, traces, and monitors via Datadog MCP"
---
# Datadog MCP

Use the `datadog` MCP server tools (`mcp__datadog__*`) to query metrics, search logs, inspect distributed traces, and check monitors.

## Authentication (OAuth)

This plugin uses Datadog's hosted HTTP MCP endpoint (`https://mcp.datadoghq.com/v1/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login datadog`
- From the TUI: run `/mcp` and complete OAuth sign-in for `datadog`

## Common Workflows

1. **Metrics & Anomalies**: query time-series metrics for latency, error rate, and saturation over a bounded time window.
2. **Log Search**: filter logs by service, environment, status, or trace ID to correlate failures with deployments.
3. **Traces & APM**: inspect slow or failing spans to pinpoint upstream dependencies and bottlenecks.
4. **Monitors & Alerts**: check firing or muted monitors and verify thresholds before suggesting changes.

## Safety

- Keep log and metric queries tightly scoped in time and filters to avoid excessive data scans.
- Confirm with the user before muting, modifying, or deleting monitors or alert rules.
- Never paste secrets or PII found in log lines into external issues or PR comments.
