---
name: "pagerduty"
description: "Manage PagerDuty incidents, on-call schedules, and escalations via PagerDuty MCP"
---
# PagerDuty MCP

Use the `pagerduty` MCP server tools (`mcp__pagerduty__*`) to inspect and triage incidents, check on-call schedules, and review escalation policies.

## Authentication (OAuth)

This plugin uses PagerDuty's hosted HTTP MCP endpoint (`https://mcp.pagerduty.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login pagerduty`
- From the TUI: run `/mcp` and complete OAuth sign-in for `pagerduty`

## Common Workflows

1. **Active Incidents**: list triggered or acknowledged incidents filtered by urgency, service, or team, and inspect timelines and notes.
2. **On-Call Lookup**: check who is currently on call for a schedule or escalation policy before paging or handing off work.
3. **Escalations & Services**: review service health, recent incident history, and escalation policy routing.
4. **Incident Updates**: draft clear status notes summarizing impact, current hypotheses, and next steps.

## Safety

- Confirm with the user before triggering new incidents, acknowledging/resolving live incidents, reassigning responders, or adding escalation overrides.
- Do not include customer PII or secrets in incident notes or status updates.
