---
name: "paypal"
description: "Manage PayPal orders, invoices, disputes, and transactions via PayPal MCP"
---
# PayPal MCP

Use the `paypal` MCP server tools (`mcp__paypal__*`) to inspect and manage PayPal orders, invoices, disputes, and transaction history.

## Authentication (OAuth)

This plugin uses PayPal's hosted HTTP MCP endpoint (`https://mcp.paypal.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login paypal`
- From the TUI: run `/mcp` and complete OAuth sign-in for `paypal`

## Common Workflows

1. **Orders & Transactions**: look up orders, capture statuses, and transaction details with explicit date ranges, currencies, and amounts.
2. **Invoices**: list, inspect, or draft invoices and verify recipient email, line items, taxes, and due dates before sending.
3. **Disputes**: review dispute status, buyer claims, and deadlines, and draft evidence responses for user review.
4. **Catalog & Tracking**: retrieve product info or attach shipment tracking updates where supported.

## Safety

- Confirm whether the session is connected to **sandbox** or **live** before any write operation.
- Require explicit user confirmation (exact amount, currency, and recipient/order ID) before capturing payments, issuing refunds, sending/canceling invoices, or accepting/escalating disputes.
- Never share sensitive payer data or account credentials in plain text.
