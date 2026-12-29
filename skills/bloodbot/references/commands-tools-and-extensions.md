# Commands, Tools, and Extensions

## CLI Flags and Subcommands

### Global Flags (REPL or Single-Turn Prompt)

```sh
bloodbot [--config PATH] [--provider ID] [--model ID] [--session ID] [-c|--continue] [-r|--resume [QUERY]] [--replay-limit N] [--no-color] [--] [PROMPT...]
```

| Flag | Alias | Purpose |
|---|---|---|
| `--config PATH` | | Explicit user `settings.json` path |
| `--provider ID` | `-p` | Override active provider |
| `--model ID` | `-m` | Override active model |
| `--session ID` | `-s` | Use named session ID (default: fresh lazy draft for interactive launch) |
| `--continue` | `-c` | Continue the most recent saved session |
| `--resume [QUERY]` | `-r` | Open session picker or resume unique match for `QUERY` |
| `--replay-limit N` | | Number of historical messages to replay (`0` to `1000`, default `12`) |
| `--no-color` | | Disable ANSI colors |
| `--help` | `-h` | Show usage and slash command help |
| `--` | | End option parsing; remaining args form the prompt |

### Subcommands

- **`bloodbot config`**
  - `path [--local]` — print user or project `settings.json` path
  - `list [--global|--local] [--show-origin]` — list settings with optional origins
  - `get <key> [--global|--local]` — print a single setting value
  - `set <key> <value> [--global|--local]` — validate and write a setting
  - `unset <key> [--global|--local]` — remove a setting from the target file
- **`bloodbot plugins`** (alias: `bloodbot plugin`)
  - `catalog` — list bundled catalog plugins and install status
  - `list` — list discovered user and project plugins
  - `inspect <name>` — show plugin version, source, status, paths, and counts
  - `install <name>` — copy a bundled plugin into `<state_dir>/plugins/<name>`
  - `remove <name>` — remove an installed plugin from `<state_dir>/plugins/<name>`
  - `enable <name> [--local]` — enable plugin in user or project `settings.json`
  - `disable <name> [--local]` — disable plugin in user or project `settings.json`
- **`bloodbot sessions`**
  - `list [--all]` — list saved sessions (`--all` includes archived)
  - `rename <id> <title...>` — rename a session
  - `archive <id>` — archive a session
  - `unarchive <id>` — restore an archived session
  - `delete <id>` — delete session files
- **`bloodbot mcp`**
  - `list` — list configured MCP servers and status
  - `add <name> --url <url>` — add an HTTP MCP server and cache its tools
  - `add <name> -- <cmd...>` — add a stdio MCP server and cache its tools
  - `login <name>` — run OAuth 2.0/PKCE flow for an HTTP MCP server
  - `enable <name>` — enable an MCP server
  - `disable <name>` — disable an MCP server
  - `remove <name>` — remove an MCP server and its cached tools

## Self-Service Administration (Code-Mode Pattern)

Bloodbot intentionally keeps its tool schema small. Do **not** expect dedicated tool schemas for managing config, plugins, sessions, or MCP servers. Instead, invoke the CLI directly through `bash`:

```sh
bloodbot config list --show-origin
bloodbot config set web.search_backend tavily
bloodbot plugins catalog
bloodbot plugins list
bloodbot plugins inspect <name>
bloodbot plugins install <name>
bloodbot plugins enable <name>
bloodbot plugins disable <name>
bloodbot plugins remove <name>
bloodbot sessions list --all
bloodbot mcp list
```

## Built-In Slash Commands (20)

| Command | Alias(es) | Args | Summary |
|---|---|---|---|
| `/help` | | | Show commands |
| `/models` | | `[query]` | List models for active provider |
| `/providers` | | | List built-in providers |
| `/login` | | `<provider>` | Sign in (API key instructions or ChatGPT Codex OAuth) |
| `/logout` | | `<provider>` | Remove saved credential |
| `/new` | `/clear`, `/reset` | `[title]` | Start a fresh session (saves current) |
| `/resume` | `/sessions`, `/continue` | `[query]` | Pick and resume a saved session |
| `/fork` | | `[title]` | Branch current session into a new copy |
| `/undo` | `/rewind` | | Revert the last turn (non-destructive) |
| `/redo` | | | Restore the last undone turn |
| `/rename` | `/title` | `<text>` | Rename current session |
| `/delete` | | `<id>` | Delete a saved session |
| `/mcp` | `/mcps` | | Manage MCP servers |
| `/skills` | | | List installed skills |
| `/plugins` | `/plugin` | | List installed plugins |
| `/memory` | | `<query>` | Search past sessions |
| `/config` | | | Show effective settings and origins |
| `/status` | | | Show provider, model, session, workspace |
| `/compact` | `/summarize` | `[focus]` | Summarize history into checkpoint |
| `/quit` | `/exit` | | Exit Bloodbot |

Dynamic slash commands:
- `/<skill>` — loads any active skill by name into the turn.
- `/<plugin>:<command>` — runs a Markdown command exposed by an enabled plugin (unqualified `/<command>` also resolves if unambiguous).

## Built-In Tools (14 Core + 2 MCP Meta-Tools)

### Core Tools (14)
- **Web:** `web_search`, `web_fetch`
- **Files & Search:** `read`, `write`, `edit`, `ls`, `search`
- **Shell:** `bash`
- **Skills:** `skill_list`, `skill_load`, `skill_save`, `skill_patch`
- **Memory:** `memory`, `memory_search`

### MCP Meta-Tools (2)
- `mcp_search(query, limit?)` — search deferred (and cached) MCP tools by keyword and return matching qualified tool names, descriptions, and schemas.
- `mcp_call(name, arguments)` — invoke a qualified MCP tool (`mcp__<server>__<tool>`) with JSON arguments, including tools from deferred servers.

### MCP Server Configuration (`mcp.json`)

Each entry in `~/.bloodbot/mcp.json` (or a plugin's `mcp.json`) is an `McpServer`:

```json
{
  "name": "example",
  "transport": "http",
  "url": "https://mcp.example.com/mcp",
  "command": [],
  "headers": [],
  "disabled": false,
  "defer": false
}
```

- `name` — server identifier (alphanumeric, `-`, `_`; must not contain `__`).
- `transport` — `"http"` or `"stdio"`.
- `url` — HTTP endpoint (for `"http"` transport).
- `command` — command and args array (for `"stdio"` transport).
- `headers` — optional HTTP header strings.
- `disabled` — skip server when `true` (default: `false`).
- `defer` — keep the server's tool schemas out of the default prompt when `true` (default: `false`). Use `mcp_search` and `mcp_call` to discover and run deferred tools on demand.

Note: User servers in `~/.bloodbot/mcp.json` take precedence over plugin-provided MCP servers with the same `name`.

## Skills System

### Discovery Roots & Precedence (lowest to highest)
1. **Bundled skills:** `$BLOODBOT_BUNDLED_SKILLS_DIR`, `$XDG_DATA_HOME/bloodbot/skills`, or `$HOME/.local/share/bloodbot/skills`. Only `core: true` entries from `manifest.json` (or entries listed in `skills.json` `enabled`) are active by default.
2. **Enabled plugin skills:** `<plugin_dir>/skills/` for every enabled plugin.
3. **User state skills:** `<state_dir>/skills/` (default `~/.bloodbot/skills/`).
4. **User home agent skills:** `~/.agents/skills/`.
5. **Workspace agent skills:** `<workspace>/.agents/skills/`.

Later roots override earlier ones with the same skill name.

### `skills.json` Overlay
Located at `<state_dir>/skills.json`:

```json
{
  "enabled": ["optional-bundled-skill"],
  "disabled": ["noisy-skill"]
}
```

- `enabled` opts in non-core bundled skills.
- `disabled` suppresses a skill from any root (bundled, plugin, or user/workspace).

### Copy-on-Write `skill_patch`
- Calling `skill_patch` on a bundled skill never edits the bundled copy in place.
- Instead, Bloodbot copies `SKILL.md` into `<state_dir>/skills/<name>/SKILL.md` and applies the exact text replacement there.
- Future loads prefer the user copy over the bundled copy.

## Memory & Instruction Discovery

### Memory Caps
- `MEMORY.md` (`memory` target): default `2200` chars (`memory.max_chars_memory`, range `100`–`40000`).
- `USER.md` (`user` target): default `1375` chars (`memory.max_chars_user`, range `100`–`20000`).
- Use `memory` for durable user preferences and facts; use `memory_search` to search past session transcripts; use `skill_save` / `skill_patch` for reusable workflows.

### `AGENTS.md` / `CLAUDE.md` Discovery
Bloodbot automatically discovers instruction files and injects them into the system prompt in order:
1. Global: `<state_dir>/AGENTS.md`
2. Repo: walks upward from `workspace` to the enclosing `.git` root (up to 64 levels), ordered root -> workspace. In each directory it loads `AGENTS.md`, or falls back to `CLAUDE.md` if `AGENTS.md` is absent.
3. Enabled plugin instructions: `<plugin_dir>/instructions/*.md` for every enabled plugin.

Byte caps:
- Per file: `16384` bytes (`INSTRUCTION_FILE_MAX_BYTES`).
- Total combined: `32768` bytes (`INSTRUCTION_TOTAL_MAX_BYTES`).
