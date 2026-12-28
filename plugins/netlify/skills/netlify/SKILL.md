---
name: "netlify"
description: "Manage Netlify sites, builds, deploys, and environment variables via Netlify MCP"
---
# Netlify MCP

Use the `netlify` MCP server tools (`mcp__netlify__*`) for sites, builds, deploys, and environment variables.

## Authentication (OAuth)

This plugin connects to Netlify's hosted HTTP MCP endpoint (`https://mcp.netlify.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login netlify`
- From the TUI: run `/mcp` and complete OAuth sign-in for `netlify`

## Common Workflows

1. **Site & deploy discovery**: list sites and recent deploys (deploy previews, branch deploys, production) before acting.
2. **Build debugging**: inspect build logs and deploy summaries to isolate bundler, plugin, or env-var errors.
3. **Deploy management**: trigger builds, check publish status, and verify preview URLs for PRs.
4. **Configuration checks**: review site env var keys, scopes (builds/functions/runtime), and redirects.

## Safety

- Confirm with the user before deleting sites, locking/rolling back production deploys, or modifying production environment variables.
- Never echo secret environment variable values in responses or logs.
