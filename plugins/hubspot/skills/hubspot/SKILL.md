---
name: "hubspot"
description: "Query and manage HubSpot CRM contacts, companies, deals, and tickets via HubSpot MCP"
---
# HubSpot MCP

Use the `hubspot` MCP server tools (`mcp__hubspot__*`) to search, inspect, and update HubSpot CRM contacts, companies, deals, tickets, and associations.

## Authentication (OAuth)

This plugin uses HubSpot's hosted HTTP MCP endpoint (`https://mcp.hubspot.com`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login hubspot`
- From the TUI: run `/mcp` and complete OAuth sign-in for `hubspot`

## Common Workflows

1. **Contacts & Companies**: search by email, domain, or name and inspect associated deals, tickets, and recent engagements.
2. **Deals & Pipeline**: list deals by pipeline/stage, verify amounts and close dates, and summarize bottlenecks or stale opportunities.
3. **Tickets**: inspect support tickets, status, priority, and linked contacts/companies for triage.
4. **CRM Hygiene**: check for existing records before creating new contacts, companies, or deals to avoid duplicates.

## Safety

- Confirm with the user before deleting CRM records, bulk-updating deal stages or properties, or logging customer-facing emails/communications.
- Avoid dumping unnecessary customer PII into logs or unrelated docs.
