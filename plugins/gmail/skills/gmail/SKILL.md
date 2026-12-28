---
name: "gmail"
description: "Read, search, and draft Gmail messages with zero API keys using a persistent Playwright browser session"
---
# Gmail (Browser Session, Zero API Keys)

This plugin intentionally ships **no** `mcp.json` or OAuth client configuration. Instead, use the `playwright` plugin with a persistent browser profile so you can access Gmail using your normal signed-in session.

## Setup

1. Enable/install the `playwright` plugin.
2. Configure the `playwright` MCP server with a persistent `--user-data-dir` (see the `playwright` skill for the exact snippet), e.g.:
   `["npx", "-y", "@playwright/mcp@latest", "--user-data-dir", "~/.local/share/bloodbot/browser-profile"]`
3. Navigate to `https://mail.google.com/` using `browser_navigate` and sign in once interactively in the opened browser window.

## Common Workflows

1. **Search**: use `browser_snapshot`, focus the Gmail search box with `browser_click`/`browser_type`, and query with Gmail operators (`from:`, `to:`, `is:unread`, `newer_than:7d`, `has:attachment`).
2. **Read threads**: open a matching thread and call `browser_snapshot` to extract sender, subject, date, and body text.
3. **Draft replies**: click **Reply** or **Compose**, type the draft body with `browser_type`, and stop at the saved draft.

## Safety

- **Always ask the user for explicit confirmation before clicking Send, Archive, Delete, or Report Spam.**
- Show the recipient(s), subject, and body (or key summary) before sending any email.
- Never paste credentials, 2FA codes, or session cookies into outputs.
