---
name: "terraform"
description: "Inspect HCP Terraform workspaces, runs, state, and modules via Terraform MCP"
---
# Terraform MCP

Use the `terraform` MCP server tools (`mcp__terraform__*`) for workspaces, runs, state, and module registries.

## Authentication (Bearer Token)

This plugin connects to HCP Terraform's hosted HTTP MCP endpoint (`https://mcp.terraform.io/mcp`) using a Bearer token configured in the `Authorization` header.

- Set `TFE_TOKEN` in your environment with a scoped HCP Terraform API token before connecting, or update the header in your user MCP config (`~/.config/bloodbot/mcp.json`).
- Prefer a read-only or workspace-scoped team token for day-to-day inspection.

## Common Workflows

1. **Workspace & run discovery**: list organizations, projects, workspaces, and recent run statuses.
2. **Plan & drift review**: inspect plan outputs, resource diffs, and policy check results before approving any apply.
3. **State & outputs**: inspect resource state metadata and workspace outputs without exposing sensitive values.
4. **Registry lookup**: search private/public Terraform modules and provider docs when authoring HCL changes.

## Safety

- Always review the full Terraform plan diff and confirm with the user before applying, discarding, destroying resources, or unlocking state.
- Never print `TFE_TOKEN`, sensitive Terraform outputs, or raw state secrets into logs.
