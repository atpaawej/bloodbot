---
name: "vercel"
description: "Inspect and manage Vercel deployments, projects, logs, and domains via Vercel MCP"
---
# Vercel MCP

Use the `vercel` MCP server tools (`mcp__vercel__*`) for projects, deployments, build/runtime logs, and domains.

## Authentication (OAuth)

This plugin connects to Vercel's hosted HTTP MCP endpoint (`https://mcp.vercel.com`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login vercel`
- From the TUI: run `/mcp` and complete OAuth sign-in for `vercel`

## Common Workflows

1. **Project & deployment lookup**: list projects and recent deployments (preview vs production) with commit SHAs and statuses.
2. **Debug failures**: fetch build logs and runtime/function logs for the exact failing deployment ID.
3. **Domains & routing**: inspect domain assignments, SSL status, and redirects when debugging DNS or routing issues.
4. **Verify releases**: confirm deployment health checks and environment targets before reporting a deploy complete.

## Safety

- Confirm with the user before promoting to production, rolling back live deployments, deleting projects/domains, or changing production environment variables.
- Never print secret environment variable values in responses or logs.
