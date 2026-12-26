# bloodbot

A lightweight, Hermes-style personal coding agent written in [Blood](https://github.com/anomalyco/blood) with typed effects and zero external dependencies.

- **Minimal & fast:** Pure Blood stdlib core, no permission/policy bloat, no messaging gateway bloat.
- **Inline scrollback TUI:** Claude Code-style normal scrollback (no alternate screen / fullscreen mode), commit-once transcript, dirty-frame-gated active bottom bar, calm spinner on waits, zero animation on typing or menus.
- **10 built-in providers:** `openrouter`, `openai`, `openai-codex` (ChatGPT/Codex OAuth), `anthropic`, `google`, `deepseek`, `groq`, `xai`, `mistral`, `ollama`.
- **Slash command system:** `/help`, `/models`, `/model`, `/providers`, `/provider`, `/login`, `/logout`, `/new`, `/session`, `/sessions`, `/skills`, `/skill`, `/memory`, `/status`, `/compact`, `/clear`, `/quit` with instant prefix autocomplete.
- **Effect-isolated core:** `agent.blood` only depends on `Llm`, `Ui`, `Store`, and `Tools` so a future desktop app can attach cleanly.
- **Hermes-style skills & memory:** Progressive-disclosure `SKILL.md` library + append-only JSONL session memory with `memory_search`.
- **Direct tool execution:** `read_file`, `write_file`, `edit_file`, `list_dir`, `search`, `run_shell` (with timeout + output truncation).

## Usage

```bash
bloodbot                        # interactive inline scrollback TUI
bloodbot "fix the failing test" # one-shot mode
bloodbot --provider ollama --model qwen2.5-coder:7b
bloodbot --session my-task
bloodbot --no-color
bloodbot --help
```

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for the module map, effect boundaries, and extension points (including the planned desktop UI).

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

Credentials saved via `auth.blood` live at `<state_dir>/auth.json` with mode `0600`.

## Development

Requires the Blood toolchain (`blood 0.0.19+`). Native binaries and host-effect tests require Clang 16+.

```bash
blood check
blood test --engine vm   # pure logic tests (no clang required)
blood test               # full test suite (requires clang)
blood build bloodbot.main -o ./bloodbot
```

## License

MIT
