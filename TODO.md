# TODO

## TUI / MCP UX

- [ ] **Clean up MCP OAuth prompt on success:** When MCP OAuth completes, clear the temporary `OAuth` header, long authorization URL (`https://.../oauth/authorize?...`), and `Waiting for browser callback on http://127.0.0.1:1455/auth/callback ...` lines (render them inside the row-diffed live region while waiting under ADR-001 instead of committing them permanently to scrollback), and commit a single concise confirmation line (e.g., `Authenticated <server>`).

- [ ] **Keep composer non-blocking & responsive during tool execution:** Tool calls (e.g. `Bash(...)`) currently run synchronously inside `cli_turn_owned`, freezing the spinner/timer at `0.0s`, blocking typing/queuing, and ignoring `Esc`/`Ctrl+C` until the command returns. Run long-running tool subprocesses asynchronously via `poll()` (ADR-001 compliant, single terminal owner) so typing, queuing, spinner/elapsed updates, and interrupt stay live while tools execute.

- [ ] **Full composer parity during streaming (slash menu, shortcuts, editing):** Typing `/` while streaming does not open the slash-command autocomplete menu, and other idle composer behaviors differ during streaming. Unify the streaming composer input handling with the idle composer so `/` completion, navigation, and editing behave identically in both states (ADR-001 compliant).

- [x] **Honest task-level elapsed timer (Claude Code UX):** Continuous task-level `std.time.Timer` from prompt submission through all API calls and tool loops, passed into `llm_complete_owned_with_timer` / `http_post_json_stream_owned_with_timer`, with a final `Worked for ...` summary line on completion and per-tool duration when `>= 200ms`.

- [x] **Live token counter & phase activity row:** `render_task_activity_line` shows elapsed time, live output token count (`↓ ... tokens`), and phase label (`thinking`) during streaming.

- [x] **Colored committed tool bullets, `ToolOutput.summary`, and Bash exit status:** `render_tool_done_block` renders green/crimson bullets with real `ok` (`!output.timed_out && status == "code(0)"` in `src/tools/bash.blood`) and `summary`, committing once to scrollback while running state stays in the live region.

- [x] **Parallel `LiveToolPreview` rows:** Streaming loop displays concurrent tool previews above the composer while chunks arrive.

- [x] **`/compact` tree summary without `erase_screen`:** `/compact` commits `render_compact_summary(count, live_caps)` directly through `cli_commit_out` (ADR-001 compliant; no `erase_screen`).

- [x] **`Up` to edit queued message while streaming:** Pressing `Up` with an empty draft pops the queued prompt back into the composer during streaming.

- [x] **Compact status footer:** `render_status_footer` renders model/hint metadata below the composer.

- [ ] **`Ctrl+O` expand buffer/action:** `KeyEvent.CtrlO` (byte `15`) is parsed in `src/tui/keys.blood`, but the expandable summary buffer/action is not yet wired.

- [ ] **Reasoning / effort options (Claude Code + OpenCode + Hermes UX):**
  - Canonical levels: `auto` (default / omit field), `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` (model/provider-dependent).
  - Config & CLI: `effort` (plus optional per-model `effort_overrides` map) in `settings.json`, `BLOODBOT_EFFORT` env var, `--effort <level>` flag (and optional `provider/model#effort` shorthand).
  - Interactive UX: `/effort [level]` slash command (picker/slider with `Enter` to persist, `s` or session-only toggle like Claude Code; `max` session-only), **`Ctrl+T`** to cycle variants like OpenCode, and `←`/`→` inside `/models`.
  - Display: always show the active effort level next to the model name in the status/header line (avoiding OpenCode/Claude Code's status-bar gap). Keep `display.show_reasoning` separate from effort (`hide` hides traces only; `none` disables reasoning tokens).
  - Per-model capability discovery: fetch and cache **`https://models.dev/api.json`** (TTL cache alongside `<state_dir>/models-cache.json`, same source used by OpenCode and Hermes), fall back to OpenRouter `supported_parameters` / Anthropic `capabilities` + a small hardcoded family map, and let user `settings.json` overrides always win.
  - Provider wire mapping (gate on reasoning capability / omit cleanly on unsupported models and auxiliary calls like title generation):
    - **OpenRouter:** `reasoning: { effort: "<level>" }`
    - **OpenAI Chat / Codex Responses:** `reasoning_effort` / `reasoning.effort`
    - **Anthropic:** adaptive `thinking: { type: "adaptive" }` + `output_config: { effort }` on newer models; legacy `budget_tokens` fallback where needed
    - **Google Gemini:** `thinkingConfig` (`thinkingLevel` / `thinkingBudget`, `0` when `none`)
