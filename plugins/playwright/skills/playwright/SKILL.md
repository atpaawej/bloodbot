---
name: "playwright"
description: "Automate web browsers with Playwright MCP tools and persistent logged-in profiles"
---
# Playwright Browser Automation

Use the `playwright` MCP server tools (`mcp__playwright__*`) to interact with live web pages without screenshots or fragile pixel coordinates.

## Core Workflow

1. Navigate with `browser_navigate` to the target URL.
2. Inspect the page structure with `browser_snapshot` to get an accessibility tree and element refs.
3. Interact using refs from the latest snapshot:
   - `browser_click` to click buttons, links, or tabs.
   - `browser_type` to enter text into inputs (set submit only when intended).
   - `browser_select_option`, `browser_press_key`, or `browser_wait_for` as needed.
4. Re-run `browser_snapshot` after navigation or dynamic updates before referencing elements again.
5. Check `browser_console_messages` or `browser_network_requests` when debugging broken pages.

## Persistent Profile (Logged-In Web Apps, Zero API Keys)

By default, `@playwright/mcp` uses a temporary profile. To stay signed in to apps like Gmail, Slack, or internal dashboards without API keys, pass `--user-data-dir` to your Playwright MCP command in your user MCP config (`~/.config/bloodbot/mcp.json` or via `/mcp`):

```json
{
  "name": "playwright",
  "transport": "stdio",
  "url": "",
  "command": ["npx", "-y", "@playwright/mcp@latest", "--user-data-dir", "~/.local/share/bloodbot/browser-profile"],
  "headers": [],
  "disabled": false
}
```

Sign in once interactively in the opened browser window; subsequent sessions reuse cookies and local storage automatically.

## Safety

- Do not print or copy sensitive session cookies or credentials into logs.
- Ask for confirmation before submitting destructive forms, purchases, or external messages.
