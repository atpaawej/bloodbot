---
name: "sentry"
description: "Inspect Sentry errors, stack traces, issues, and releases via Sentry MCP"
---
# Sentry MCP

Use the `sentry` MCP server tools (`mcp__sentry__*`) to investigate application errors, stack traces, issues, and releases.

## Authentication (OAuth)

This plugin uses Sentry's hosted HTTP MCP endpoint (`https://mcp.sentry.dev/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login sentry`
- From the TUI: run `/mcp` and complete OAuth sign-in for `sentry`

## Common Workflows

1. **Issue Triage**: list unresolved issues filtered by project, environment, or severity, and inspect event counts and affected users.
2. **Stack Traces & Root Cause**: fetch full event details, stack frames, breadcrumbs, and tags before proposing a code fix.
3. **Releases & Regressions**: check which release introduced an issue and compare error trends across deployments.
4. **Status Updates**: update issue status or add triage notes once a fix is verified.

## Safety

- Confirm with the user before resolving, ignoring, or deleting issues in bulk.
- Avoid exposing PII or secrets from event payloads, headers, or breadcrumbs.
