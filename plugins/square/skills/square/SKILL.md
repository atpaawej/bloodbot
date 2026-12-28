---
name: "square"
description: "Work with Square catalog, orders, payments, and inventory via Square MCP"
---
# Square MCP

Use the `square` MCP server tools (`mcp__square__*`) to inspect and manage Square catalog items, orders, payments, customers, and inventory counts.

## Authentication (OAuth)

This plugin uses Square's hosted HTTP MCP endpoint (`https://mcp.squareup.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login square`
- From the TUI: run `/mcp` and complete OAuth sign-in for `square`

## Common Workflows

1. **Catalog**: search items, variations, categories, and pricing before creating or updating catalog entries.
2. **Orders & Payments**: inspect orders, line items, fulfillment statuses, and payment records with exact amounts and currencies.
3. **Inventory**: check stock counts across locations and prepare adjustments before applying them.
4. **Customers & Locations**: verify the target location ID and customer record before associating orders or invoices.

## Safety

- Confirm whether you are targeting **sandbox** or **production** before any write.
- Require explicit user confirmation (exact amount, currency, location ID, and order/payment ID) before issuing refunds, canceling orders, modifying live catalog pricing, or adjusting inventory counts.
- Never expose cardholder data or access tokens.
