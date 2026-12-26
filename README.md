<p align="center">
  <img src="assets/bloodbot-logo.png" alt="bloodbot" width="420" />
</p>

<p align="center">
  <strong>A lightweight personal agent in <a href="https://github.com/anomalyco/blood">Blood</a>.</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#slash-commands">Commands</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="ARCHITECTURE.md">Architecture</a>
</p>

`bloodbot` is a personal agent inspired by Hermes Agent and OpenClaw, built for everyday tasks across directories without heavy runtime overhead. It runs in your normal terminal scrollback with typed effects, a small C11 streaming shim, and direct access to your skills, memory, files, shell, and MCP servers.

## Why bloodbot

- **Built for personal work across directories.** Sessions are global rather than tied to a repo. Resume any past conversation from anywhere, search your history with `/memory <query>`, and let skills follow you through `$HOME/.agents/skills`.
- **Small native binary.** Core logic is written in Blood (`0.0.19+`). HTTP streaming and terminal multiplexing live in a small C11 shim (`csrc/term.c` and `csrc/net.c`) compiled straight into the binary via `blood build` using `dlopen("libcurl.so.4")`.
- **Inline scrollback TUI.** Keeps your terminal history intact. One renderer owns the screen for the whole session, diffs rows before writing, emits 0 bytes when nothing changes, and renders finished blocks once while updating the live tail, rolling 3-line thought window, tool previews, and editable composer inside synchronized frames (`?2026h/?2026l`).
- **Real Markdown in the terminal.** Headings, nested blockquotes, inline-before-wrap links, hanging-indent lists, task lists, code fences, and width-budgeted cell-wrapped tables fit your viewport.
- **Fast keyboard ergonomics.** Queue follow-up prompts while a turn is running. Press `Esc` once to close a picker or interrupt an active stream. Press `Esc` twice on an idle composer to clear your draft. Press `Ctrl+C` twice when idle to exit.
- **One place for providers and custom endpoints.** `/providers` and `/login` group OpenAI under one row (`ChatGPT / Codex OAuth` or `OpenAI API key`) alongside `xAI · Grok`, `Anthropic`, `OpenRouter`, `Google Gemini`, `DeepSeek`, `Groq`, `Mistral`, and `Ollama`. `+ Add custom provider` walks through Base URL, optional masked API key, live `/models` discovery, and an editable hostname slug, then saves to `<state_dir>/providers.json`.
- **HTTP and stdio MCP with OAuth out of the box.** `/mcp` opens an inline manager with live statuses, `Reconnect / Restart`, `Disable` / `Enable`, `Authenticate`, `Set bearer token`, `Clear auth`, `View tools`, and `Remove`. Adding an HTTP server with an empty bearer token probes the endpoint and triggers OAuth 2.0 + PKCE automatically on `401 Needs auth`, with RFC 9728 protected-resource discovery, RFC 7591 dynamic client registration, and stateful `Mcp-Session-Id` reuse.
- **Progressive-disclosure skills & local tools.** Discovers `SKILL.md` files from `<workspace>/.agents/skills`, `$HOME/.agents/skills`, and `<state_dir>/skills` in priority order and exposes them as `/<skill-name>` commands. Built-in tools cover `read_file`, `write_file`, `edit_file`, `list_dir`, `search`, and `run_shell` (with timeout and output truncation).

## Quick start

```bash
bloodbot                        # start the inline TUI
bloodbot "summarize my notes"   # one-shot mode
bloodbot -c                     # continue the latest session
bloodbot -r [query]             # pick and resume a saved session
bloodbot --replay-limit 40      # cap replayed transcript messages
bloodbot --provider ollama --model qwen3:8b
bloodbot --no-color
bloodbot --help
```

### Non-interactive subcommands

```bash
bloodbot sessions list
bloodbot sessions rename <id> "<title>"
bloodbot sessions archive <id>
bloodbot sessions unarchive <id>
bloodbot sessions delete <id>

bloodbot mcp list
bloodbot mcp add <name> <url>
bloodbot mcp add <name> -- <command> [args...]
bloodbot mcp login <name>
bloodbot mcp enable <name>
bloodbot mcp disable <name>
bloodbot mcp remove <name>
```

## Slash commands

Type `/` to open the two-column autocomplete palette. Installed skills appear right alongside the built-in commands:

| Command | Alias | Arguments | Action |
|---|---|---|---|
| `/help` | | | Show commands |
| `/models` | | `[query]` | Pick a model from configured providers |
| `/providers` | | | Switch providers, sign in, or add a custom provider |
| `/login` | | `<provider>` | Sign in via API key or ChatGPT / Codex OAuth |
| `/logout` | | `<provider>` | Remove a saved credential |
| `/new` | `/clear` | `[title]` | Start a fresh session (saves current) |
| `/resume` | `/sessions` | `[query]` | Pick, rename, archive, delete, or resume a session |
| `/fork` | | `[title]` | Branch the current session into a new copy |
| `/undo` | | | Revert the last turn (non-destructive) |
| `/redo` | | | Restore the last undone turn |
| `/rename` | `/title` | `<text>` | Rename the current session |
| `/delete` | | `<id>` | Delete a saved session |
| `/mcp` | `/mcps` | | Manage MCP servers |
| `/skills` | | | List installed skills |
| `/memory` | | `<query>` | Search past sessions |
| `/status` | | | Show provider, model, session, and workspace |
| `/compact` | | `[focus]` | Summarize history into a checkpoint |
| `/quit` | `/exit` | | Exit `bloodbot` |

## Configuration

| Env var | Fallback | Default |
|---|---|---|
| `BLOODBOT_BASE_URL` | `OPENAI_BASE_URL` | `https://openrouter.ai/api/v1` |
| `BLOODBOT_API_KEY` | `OPENAI_API_KEY` | `""` |
| `BLOODBOT_MODEL` | — | `openai/gpt-4o-mini` |
| `BLOODBOT_WORKSPACE` | — | `.` |
| `BLOODBOT_STATE_DIR` | — | `$HOME/.bloodbot` (or `.bloodbot`) |
| `BLOODBOT_SESSION` | — | `default` |
| `BLOODBOT_MAX_STEPS` | — | `20` |
| `BLOODBOT_SHELL_TIMEOUT_MS` | — | `60000` |
| `BLOODBOT_MAX_OUTPUT_BYTES` | — | `32768` |
| `BLOODBOT_MCP_PORT` | — | `1455` |
| `BLOODBOT_MCP_CLIENT_ID` | — | dynamic registration |
| `BLOODBOT_NO_BROWSER` | — | `""` (`1` disables auto-opening browser) |

Saved credentials live at `<state_dir>/auth.json` with mode `0600`. Custom providers live at `<state_dir>/providers.json`.

## Architecture

`agent.blood` depends only on the `Llm`, `Ui`, `Store`, and `Tools` effects, keeping the core loop separate from the terminal UI. See [ARCHITECTURE.md](ARCHITECTURE.md) for the module map and `ADR-001` (single-owner inline TUI).

## Build and verify

Requires Blood `0.0.19+`, Clang `16+` (for native builds and host-effect tests), and `python3` (for the end-to-end verification harness).

```bash
blood check
blood test --engine vm            # pure unit tests (no Clang needed)
blood test                        # full native test suite
blood build bloodbot.main -o build/bloodbot
bash tools/ci/verify.sh           # check, tests, build, and 13 CLI/PTY E2E scenarios
```

Current verified baseline is recorded in [VERIFYING.md](VERIFYING.md): 202/202 native tests, 2/2 harness self-tests, and 13/13 CLI/PTY scenarios passing.

## License

MIT
