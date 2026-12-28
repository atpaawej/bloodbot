---
name: "ramp"
description: "Analyze Ramp expenses, transactions, vendors, and spend policies via Ramp MCP"
---
# Ramp MCP

Use the `ramp` MCP server tools (`mcp__ramp__*`) to inspect Ramp expenses, card transactions, bills, vendors, departments, and spend policies.

## Authentication (OAuth)

This plugin uses Ramp's hosted HTTP MCP endpoint (`https://mcp.ramp.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login ramp`
- From the TUI: run `/mcp` and complete OAuth sign-in for `ramp`

## Common Workflows

1. **Transactions & Expenses**: query transactions and reimbursements by date range, vendor, department, or category with exact currency and amounts.
2. **Vendors & Spend Analysis**: compare vendor totals, recurring software spend, and contract renewals across periods.
3. **Bills & Approvals**: inspect bill statuses, due dates, coding fields, and approval state before taking action.
4. **Policy Checks**: review spend limits, missing receipts/memos, and policy flags for finance follow-up.

## Safety

- Require explicit user confirmation (exact vendor, amount, currency, and ID) before initiating/approving bill payments, locking/terminating cards, or modifying spend limits and policies.
- Treat financial records, bank details, and employee reimbursement data as confidential.
