# Configuration Reference

## Precedence Order

Effective settings are merged in ascending precedence (later layers override earlier ones):

`default < legacy < user < project < env < cli`

1. `default` — built-in defaults in `src/config.blood`.
2. `legacy` — `~/.bloodbot/provider.json` (fallback `config.json`) for `provider`, `model`, `base_url`, and `~/.bloodbot/web.json` for `web.*`.
3. `user` — `~/.bloodbot/settings.json` (or `--config PATH`).
4. `project` — nearest `.bloodbot/settings.json` walking upward from `workspace` to the enclosing `.git` root.
5. `env` — environment variables (`BLOODBOT_BASE_URL` / `OPENAI_BASE_URL`, `BLOODBOT_MODEL`, `BLOODBOT_MAX_STEPS`, `BLOODBOT_SHELL_TIMEOUT_MS`, `BLOODBOT_MAX_OUTPUT_BYTES`, `NO_COLOR`).
6. `cli` — CLI flags (`--provider`/`-p`, `--model`/`-m`, `--no-color`, `--replay-limit`).

Inspect the resolved values and origin for every key with:

```sh
bloodbot config list --show-origin
```

## All 23 `settings.json` Keys

| Key | Type | Default | Valid Range / Constraints |
|---|---|---|---|
| `auxiliary_model` | string | `""` | Optional secondary model ID |
| `base_url` | string | `"https://openrouter.ai/api/v1"` | Empty or starts with `http://` / `https://` |
| `compaction.high_water` | u64 | `200` | `10` to `2000` |
| `compaction.low_water` | u64 | `160` | `1` to `2000`, must be `<= compaction.high_water` |
| `display.no_color` | bool | `false` | `true` or `false` |
| `display.replay_limit` | u64 | `12` | `0` to `1000` |
| `instructions` | string[] | `[]` | Array of strings (CSV via `config set`) |
| `max_output_bytes` | u64 | `32768` | `1024` to `1048576` |
| `max_steps` | u64 | `0` | `0` (unlimited) or `1` to `10000` |
| `memory.max_chars_memory` | u64 | `2200` | `100` to `40000` |
| `memory.max_chars_user` | u64 | `1375` | `100` to `20000` |
| `memory.reflect` | bool | `true` | `true` or `false` |
| `model` | string | `"openai/gpt-4o-mini"` | Provider model ID |
| `plugins.disabled` | string[] | `[]` | Array of plugin names (CSV via `config set`) |
| `plugins.enabled` | string[] | `[]` | Array of plugin names (CSV via `config set`) |
| `provider` | string | `""` | Built-in or custom provider ID |
| `shell_timeout_ms` | u64 | `60000` | `1000` to `3600000` |
| `skills.disabled` | string[] | `[]` | Array of skill names (CSV via `config set`) |
| `skills.enabled` | string[] | `[]` | Array of skill names (CSV via `config set`) |
| `stream.stall_timeout_sec` | u64 | `60` | `5` to `600` |
| `web.fetch_backend` | string | `""` | Web backend ID (e.g. `exa`, `tavily`, `firecrawl`, `tinyfish`) |
| `web.search_backend` | string | `""` | Web backend ID (e.g. `exa`, `tavily`, `firecrawl`, `tinyfish`, `brave`, `searxng`) |
| `web.searxng_url` | string | `""` | Empty or starts with `http://` / `https://` |

Notes:
- Nested keys are stored as JSON objects in `settings.json` (for example, `"display": { "no_color": true }`).
- Unknown keys produce warnings rather than hard failures.
- When passing list keys to `bloodbot config set`, use comma-separated values (e.g. `bloodbot config set skills.disabled foo,bar`).
- When calling `load_config()` before settings layering, `Config.max_steps` defaults to `20`; `default_settings().max_steps` is `0` (unlimited) and overrides it during settings resolution.

## Forbidden Secret Keys in `settings.json`

Bloodbot rejects any key whose full lowercase name or final dotted segment matches any of these 12 names:

- `api_key`
- `apikey`
- `token`
- `access_token`
- `refresh_token`
- `secret`
- `password`
- `authorization`
- `openai_api_key`
- `bloodbot_api_key`
- `anthropic_api_key`
- `client_secret`

Store credentials in `~/.bloodbot/auth.json` (written atomically with mode `0600`) via `/login`, or provide them through environment variables.

## Environment Variables

### Core
- `BLOODBOT_BASE_URL` — API base URL (fallback: `OPENAI_BASE_URL`).
- `BLOODBOT_API_KEY` — API key (fallback: `OPENAI_API_KEY`).
- `BLOODBOT_MODEL` — Model ID override.
- `BLOODBOT_WORKSPACE` — Workspace root directory (default: `.`).
- `BLOODBOT_STATE_DIR` — State directory (default: `$HOME/.bloodbot`, or `.bloodbot` if `HOME` is unset).
- `BLOODBOT_MAX_STEPS` — Max tool-call steps per turn (`0` = unlimited).
- `BLOODBOT_SHELL_TIMEOUT_MS` — Shell tool timeout in milliseconds.
- `BLOODBOT_MAX_OUTPUT_BYTES` — Max tool output bytes before truncation.
- `BLOODBOT_SESSION` — Active session ID (default: interactive launch starts a fresh lazy draft when unset; non-interactive fallback is `"default"`).
- `NO_COLOR` — If set (any value), forces `display.no_color = true`.

### Skills & Plugins
- `BLOODBOT_BUNDLED_SKILLS_DIR` — Override bundled skills directory (default: `$XDG_DATA_HOME/bloodbot/skills` or `$HOME/.local/share/bloodbot/skills`).
- `BLOODBOT_BUNDLED_PLUGINS_DIR` — Override bundled plugins directory (default: `$XDG_DATA_HOME/bloodbot/plugins` or `$HOME/.local/share/bloodbot/plugins`).
- `XDG_DATA_HOME` — Base data directory for bundled skills and plugins when explicit overrides are unset.

### OAuth & UI
- `BLOODBOT_NO_BROWSER` — Set to `1` to disable launching `xdg-open` during OAuth login.
- `BLOODBOT_CODEX_AUTH_URL` — Override ChatGPT/Codex OAuth authorization endpoint.
- `BLOODBOT_CODEX_TOKEN_URL` — Override ChatGPT/Codex OAuth token endpoint.
- `BLOODBOT_CODEX_PORT` — Local callback port for ChatGPT/Codex OAuth (default: `1455`).
- `BLOODBOT_MCP_AUTH_URL` — Override MCP OAuth authorization endpoint.
- `BLOODBOT_MCP_TOKEN_URL` — Override MCP OAuth token endpoint.
- `BLOODBOT_MCP_PORT` — Local callback port for MCP OAuth (default: `1455`).
- `BLOODBOT_MCP_CLIENT_ID` — Override MCP OAuth client ID (skips Dynamic Client Registration when set).

### Web Search & Fetch
- `BLOODBOT_WEB_BASE_URL` — Override web backend base URL.
- `EXA_API_KEY` — API key for Exa (`exa`).
- `TINYFISH_API_KEY` — API key for TinyFish (`tinyfish`).
- `TAVILY_API_KEY` — API key for Tavily (`tavily`).
- `FIRECRAWL_API_KEY` — API key for Firecrawl (`firecrawl`).
- `BRAVE_API_KEY` — API key for Brave Search (`brave`).
- `SEARXNG_URL` — Base URL for SearXNG (`searxng`).

## State Directory Layout (`~/.bloodbot`)

| Path | Purpose |
|---|---|
| `settings.json` | User-scope layered settings (no secrets allowed) |
| `auth.json` | Saved API keys and OAuth tokens (atomic write, mode `0600`) |
| `provider.json` | Legacy saved provider selection (`provider_id`, `model`, `base_url`) |
| `config.json` | Legacy fallback for saved provider selection |
| `providers.json` | Custom provider definitions (`CustomProviderSpec[]`) |
| `models-cache.json` | Cached live model lists per provider (`CachedModels[]`, 1-hour TTL) |
| `web.json` | Legacy web backend config (`search_backend`, `fetch_backend`, `searxng_url`) |
| `mcp.json` | Configured MCP servers (`McpServer[]`) |
| `mcp-cache.json` | Cached MCP tool schemas per server (`McpServerCache[]`) |
| `skills.json` | Skill enable/disable overlay (`{ "enabled": [], "disabled": [] }`) |
| `skills/<name>/SKILL.md` | User-installed or `skill_save`/`skill_patch` skills |
| `plugins/<name>/plugin.json` | User-installed plugins |
| `sessions/<id>.jsonl` | Conversation transcript logs |
| `MEMORY.md` | Persistent agent memory (default cap: `2200` chars) |
| `USER.md` | Persistent user profile notes (default cap: `1375` chars) |
| `AGENTS.md` | Global personal instructions loaded into the system prompt |
