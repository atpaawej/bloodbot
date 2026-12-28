---
name: "shopify"
description: "Work with Shopify store setup, catalog, orders, and Admin API via Shopify MCP"
---
# Shopify MCP

Use the `shopify` MCP server tools (`mcp__shopify__*`) to inspect and assist with Shopify store setup, product catalog, orders, and Admin API workflows.

## Authentication (OAuth)

This plugin uses Shopify's hosted HTTP MCP endpoint (`https://setup.shopify.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login shopify`
- From the TUI: run `/mcp` and complete OAuth sign-in for `shopify`

## Common Workflows

1. **Store Setup**: inspect store configuration, domains, locales, markets, and setup status before recommending changes.
2. **Catalog & Products**: review products, variants, prices, SKUs, collections, and inventory before creating or updating listings.
3. **Orders & Fulfillment**: inspect order details, payment/fulfillment status, and line items with exact currency and amounts.
4. **Admin API Queries**: keep GraphQL/Admin API queries scoped with explicit pagination limits and required fields.

## Safety

- Confirm whether you are connected to a **development/staging store** or a **live production store** before any write operation.
- Require explicit user confirmation (exact store, item/order ID, amount, and currency) before issuing refunds, canceling/fulfilling orders, changing live prices/inventory, or publishing store changes.
- Never expose Admin API access tokens, customer PII, or payment details.
