---
name: "bloodbot"
description: "Configure, operate, and extend Bloodbot: settings.json keys, providers and OAuth, CLI flags and subcommands, slash commands, built-in tools, MCP defer/search/call, plugins, skills, memory caps, web backends, and troubleshooting."
---
# Bloodbot Guide

Use this offline reference when configuring Bloodbot, diagnosing setup issues, or extending it with skills, plugins, or MCP servers. Read only the reference file needed for the task:

- **Settings, env vars, and state directory layout:** [references/config.md](references/config.md)
- **Built-in providers, ChatGPT/Codex OAuth, custom providers, and web backends:** [references/providers-and-auth.md](references/providers-and-auth.md)
- **CLI flags, subcommands, slash commands, tools, MCP, plugins, skills, memory, and instructions:** [references/commands-tools-and-extensions.md](references/commands-tools-and-extensions.md)

## Quick Workflow

1. **Inspect effective config first:** Run `bloodbot config list --show-origin` via `bash` to see active values, where each came from (`default < legacy < user < project < env < cli`), and any warnings.
2. **Never put secrets in `settings.json`:** Bloodbot rejects secret keys (`api_key`, `token`, `password`, etc.). Use `/login <provider>` (stored in `auth.json`, mode `0600`) or environment variables.
3. **Use CLI self-service for admin tasks:** Manage settings, plugins, sessions, and MCP servers by running `bloodbot config`, `bloodbot plugins`, `bloodbot sessions`, and `bloodbot mcp` via `bash` instead of looking for extra admin tool schemas.
4. **Keep changes minimal and verifiable:**
   - Global user settings: `bloodbot config set <key> <value>` (writes `~/.bloodbot/settings.json`).
   - Project overrides: `bloodbot config set <key> <value> --local` (writes `<workspace>/.bloodbot/settings.json`).
   - Reset a key to its inherited value: `bloodbot config unset <key> [--local]`.
   - Manage plugins: `bloodbot plugins catalog`, `list`, `inspect <name>`, `install <name>`, `enable <name>`, `disable <name>`, `remove <name>`.
5. **Control MCP context size:** For large MCP servers, set `"defer": true` in `mcp.json` and discover/invoke their tools on demand using `mcp_search(query, limit?)` and `mcp_call(name, arguments)`.

## Common Troubleshooting

- **Missing credentials:** Verify the provider's env var (or `~/.bloodbot/auth.json` entry) is set; run `/status` in the REPL or check `bloodbot config get provider`.
- **Setting rejected as secret:** Move keys like `api_key`, `token`, or `authorization` out of `settings.json` into environment variables or `auth.json`.
- **Unknown setting warning:** Check exact dotted key spelling in [references/config.md](references/config.md).
- **Plugin or skill not showing up:** Run `bloodbot plugins list` and check `skills.disabled` / `plugins.disabled` in `bloodbot config list --show-origin`.
- **OAuth callback timeout or headless shell:** Set `BLOODBOT_NO_BROWSER=1`, copy the printed authorization URL into a local browser, and check `BLOODBOT_CODEX_PORT` / `BLOODBOT_MCP_PORT` (default `1455`).
