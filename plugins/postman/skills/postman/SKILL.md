---
name: "postman"
description: "Manage Postman workspaces, collections, API specs, and environments via Postman MCP"
---
# Postman MCP

Use the `postman` MCP server tools (`mcp__postman__*`) to inspect and manage Postman workspaces, collections, API specifications, and environments.

## Authentication (OAuth)

This plugin uses Postman's hosted HTTP MCP endpoint (`https://mcp.postman.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login postman`
- From the TUI: run `/mcp` and complete OAuth sign-in for `postman`

## Common Workflows

1. **Collections**: list workspaces and collections, inspect request definitions, headers, payloads, and test scripts.
2. **API Specs**: read OpenAPI/API definitions to align client code, types, or docs with documented endpoints.
3. **Environments**: review environment variable names and base URLs across dev/staging/prod.
4. **Updating Specs & Requests**: keep request schemas, examples, and descriptions in sync with repo API changes.

## Safety

- Never output, commit, or copy secret environment variable values (API keys, bearer tokens, passwords).
- Confirm with the user before deleting collections, overwriting shared production specs, or updating production environment variables.
