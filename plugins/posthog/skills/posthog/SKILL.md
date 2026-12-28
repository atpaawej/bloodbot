---
name: "posthog"
description: "Query PostHog analytics, insights, feature flags, and errors via PostHog MCP"
---
# PostHog MCP

Use the `posthog` MCP server tools (`mcp__posthog__*`) to inspect analytics events, insights, dashboards, feature flags, and error tracking.

## Authentication (OAuth)

This plugin uses PostHog's hosted HTTP MCP endpoint (`https://mcp.posthog.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login posthog`
- From the TUI: run `/mcp` and complete OAuth sign-in for `posthog`

## Common Workflows

1. **Analytics & Insights**: query trends, funnels, retention, or HogQL with explicit date ranges and event filters.
2. **Feature Flags**: list flags, inspect rollout percentages and targeting rules, and verify flag keys before changes.
3. **Error Tracking**: triage recent exceptions, affected users, and stack traces to correlate with recent deploys.
4. **Dashboards**: summarize key metrics with exact time windows and cohort definitions.

## Safety

- Confirm with the user before enabling, disabling, changing rollout percentage, or deleting production feature flags or experiments.
- Avoid exporting raw PII from event properties or person records unless explicitly requested.
