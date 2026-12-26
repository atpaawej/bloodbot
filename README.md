<p align="center">
  <img src="assets/bloodbot-logo.png" alt="bloodbot" width="420" />
</p>

<p align="center">
  <strong>A fast, lightweight personal agent that lives in your terminal.</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#what-you-can-do">Features</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#build-and-verify">Build</a>
</p>

`bloodbot` is a personal agent inspired by Hermes Agent and OpenClaw. It connects to the models and tools you already use, remembers your conversations across folders, and opens directly in your normal terminal scrollback.

## Why try bloodbot

- **Starts fast and stays light.** One small native binary. No heavy runtime to babysit, no background daemon eating RAM.
- **Feels at home in your terminal.** Keeps your scrollback intact, streams replies word by word, formats tables and links cleanly, and lets you type your next message while it is still working.
- **Follows you everywhere.** Conversations are not locked to a single repo. Pick up yesterday's thread from any folder, rename or archive old chats, and search everything you have talked about.
- **Works with the models you want.** Sign in with ChatGPT / Codex, paste an API key for OpenAI, Anthropic, Grok, OpenRouter, Gemini, DeepSeek, Groq, or Mistral, run local models with Ollama, or plug in any custom endpoint in seconds.
- **Connects to your real tools.** Add MCP servers with one command or inside the chat menu, sign in with browser OAuth when required, reuse your existing `SKILL.md` library, and let it read, edit, search, and run commands locally.

## Benchmarks

Measured head-to-head against Hermes Agent on Linux (lower is better):

| Metric | `bloodbot` | Hermes | Difference |
|---|---|---|---|
| **Install size on disk** | `1.81 MB` | `2,021.59 MB` | **1,117× smaller** |
| **CLI startup (`--help`, median wall)** | `2.45 ms` | `1,263.39 ms` | **515× faster** |
| **CLI startup (`--help`, median CPU)** | `<10 ms` | `1,250.00 ms` | `0 ms` vs `1,250 ms` |
| **CLI startup (`--help`, peak RSS)** | `2.48 MB` | `72.55 MB` | **29× less RAM** |

On its own, a 2-turn local read loop in `bloodbot` completes in **`24.76 ms`** (`1.62 ms` tool dispatch delta).

## Quick start

```bash
curl -fsSL https://raw.githubusercontent.com/atpaawej/bloodbot/main/install.sh | sh
```

*Prebuilt binaries target Linux `x86_64` and macOS `arm64` for `v0.0.1-alpha` (use WSL on Windows).*

```bash
bloodbot                        # start chatting
bloodbot "summarize my notes"   # ask one question and exit
bloodbot -c                     # continue your latest conversation
bloodbot -r                     # pick a past conversation to resume
```

Once inside, type `/` to browse commands and installed skills, press `Esc` once to close a menu or stop a reply, press `Esc` twice to clear your draft, and press `Ctrl+C` twice to exit.

## What you can do

### Use any model or endpoint
Run `/providers` to switch between **OpenAI** (ChatGPT / Codex sign-in or API key), **xAI · Grok**, **Anthropic**, **OpenRouter**, **Google Gemini**, **DeepSeek**, **Groq**, **Mistral**, and **Ollama**. Choose **+ Add custom provider** to point at your own endpoint, fetch its live model list, and save it for next time.

### Connect MCP servers
Run `/mcp` to add, connect, enable, disable, inspect, or remove HTTP and stdio MCP servers. If an HTTP server asks for auth and you leave the token blank, `bloodbot` starts browser OAuth automatically.

```bash
bloodbot mcp add <name> <url>
bloodbot mcp add <name> -- <command> [args...]
bloodbot mcp login <name>
```

### Keep your history organized
Run `/resume` (or `bloodbot -r`) to search and reopen any past conversation with its transcript restored. Rename inline (`Ctrl+R`), archive or unarchive (`Ctrl+E`), toggle archived chats (`Ctrl+S`), or delete (`Ctrl+D` twice).

```bash
bloodbot sessions list
bloodbot sessions rename <id> "<title>"
bloodbot sessions archive <id>
bloodbot sessions delete <id>
```

### Bring your skills
Drop any `SKILL.md` into your workspace (`.agents/skills`) or home folder (`~/.agents/skills`). It shows up immediately in the `/` menu as `/<skill-name>`.

## Commands

| Command | Alias | Action |
|---|---|---|
| `/help` | | Show all commands |
| `/models` | | Pick a model from your configured providers |
| `/providers` | | Switch providers, sign in, or add a custom endpoint |
| `/login` | | Sign in to a provider |
| `/logout` | | Remove a saved credential |
| `/new` | `/clear` | Start a fresh conversation |
| `/resume` | `/sessions` | Pick, rename, archive, delete, or resume a conversation |
| `/fork` | | Branch the current conversation |
| `/undo` | | Undo the last turn |
| `/redo` | | Restore the last undone turn |
| `/rename` | `/title` | Rename the current conversation |
| `/delete` | | Delete a saved conversation |
| `/mcp` | `/mcps` | Manage MCP servers |
| `/skills` | | List installed skills |
| `/memory` | | Search past conversations |
| `/status` | | Show active provider, model, session, and workspace |
| `/compact` | | Summarize history into a checkpoint |
| `/quit` | `/exit` | Exit `bloodbot` |

## Configuration

Set any of these environment variables before launching:

| Variable | Default | Purpose |
|---|---|---|
| `BLOODBOT_BASE_URL` | `https://openrouter.ai/api/v1` | Default API base URL (falls back to `OPENAI_BASE_URL`) |
| `BLOODBOT_API_KEY` | `""` | Default API key (falls back to `OPENAI_API_KEY`) |
| `BLOODBOT_MODEL` | `openai/gpt-4o-mini` | Default model |
| `BLOODBOT_WORKSPACE` | `.` | Working folder for file and shell tools |
| `BLOODBOT_STATE_DIR` | `~/.bloodbot` | Where sessions, skills, credentials, and custom providers live |
| `BLOODBOT_SESSION` | `default` | Initial session name |
| `BLOODBOT_NO_BROWSER` | `""` | Set to `1` to print sign-in URLs instead of opening a browser |

## Build and verify

Built in [Blood](https://github.com/anomalyco/blood) (`0.0.19+`) with Clang `16+`.

```bash
blood check
blood test --engine vm
blood test
blood build bloodbot.main -o build/bloodbot
bash tools/ci/verify.sh
```

For technical design details, see [ARCHITECTURE.md](ARCHITECTURE.md). For the latest verified test counts, see [VERIFYING.md](VERIFYING.md).

## License

MIT
