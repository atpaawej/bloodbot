---
name: "stripe"
description: "Work with Stripe payments, customers, invoices, and subscriptions via Stripe MCP"
---
# Stripe MCP

Use the `stripe` MCP server tools (`mcp__stripe__*`) to inspect and manage Stripe customers, payments, invoices, products, prices, and subscriptions.

## Authentication (OAuth)

This plugin uses Stripe's hosted HTTP MCP endpoint (`https://mcp.stripe.com`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login stripe`
- From the TUI: run `/mcp` and complete OAuth sign-in for `stripe`

## Common Workflows

1. **Customers & Subscriptions**: look up customers, active subscriptions, renewal dates, and billing status before answering account questions.
2. **Payments & Invoices**: inspect payment intents, charges, invoice line items, and failure reasons with exact currency and amounts.
3. **Products & Prices**: review catalog definitions, billing intervals, and metadata before creating new products or prices.
4. **Disputes & Refunds**: gather charge history and evidence details before preparing any refund or dispute response.

## Safety

- Always verify whether the connected account is in **test mode** or **live mode** before performing any write.
- Require explicit user confirmation (with exact amount, currency, and customer ID) before creating charges, issuing refunds, finalizing/voiding invoices, or canceling/modifying live subscriptions.
- Never log or paste card details, secret keys, or webhook signing secrets.
