---
name: "railway"
description: "Inspect and manage Railway services, deployments, logs, and variables via Railway MCP"
---
# Railway MCP

Use the `railway` MCP server tools (`mcp__railway__*`) for services, deployments, logs, and environment variables.

## Authentication (OAuth)

This plugin connects to Railway's hosted HTTP MCP endpoint (`https://mcp.railway.com`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login railway`
- From the TUI: run `/mcp` and complete OAuth sign-in for `railway`

## Common Workflows

1. **Project & service overview**: list projects, environments, and services to confirm the exact target environment.
2. **Deployment & log triage**: inspect deployment statuses, build logs, and runtime logs for crashes or restart loops.
3. **Variables & config**: check which variable keys are configured across environments before redeploying.
4. **Release verification**: verify service health and networking/domains after triggering a deployment.

## Safety

- Confirm with the user before deleting projects/services/volumes, rolling back production, or changing production variables.
- Never print secret variable values, database passwords, or tokens in logs.
