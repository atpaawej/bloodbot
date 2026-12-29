# TODO

## TUI / MCP UX

- [x] **Clean up MCP OAuth prompt on success:** `McpOAuthOutput` in `src/tui/ui_mcp.blood` renders the temporary OAuth header, authorization URL, and callback wait line inside the row-diffed live region (with `screen.prev_rows` padded for soft-wrapped physical rows under ADR-001) and commits `Authenticated <server>` on success.

- [x] **Keep composer non-blocking & responsive during tool execution:** Tool calls (`bash` in raw TTY mode) run asynchronously via `tool_bash_run_live` / `ProcC` + `poll()` (ADR-001 compliant, single terminal owner) so typing, queuing, spinner/elapsed updates, live output tail, and `Esc`/`Ctrl+C` kill stay live while tools execute.

- [x] **Full composer parity during streaming (slash menu, shortcuts, editing):** `src/net/stream_loop.blood` renders `stream_slash_items` during streaming with `Up`/`Down`/`CtrlP`/`CtrlN` navigation, `Tab` completion, `Enter` submit/pick, `Esc` dismiss, and keeps cursor/editing parity with the idle composer (ADR-001 compliant).

- [x] **Honest task-level elapsed timer (Claude Code UX):** Continuous task-level `std.time.Timer` from prompt submission through all API calls and tool loops, passed into `llm_complete_owned_with_timer` / `http_post_json_stream_owned_with_timer`, with a final `Worked for ...` summary line on completion and per-tool duration when `>= 200ms`.

- [x] **Live token counter & phase activity row:** `render_task_activity_line` shows elapsed time, live output token count (`↓ ... tokens`), and phase label (`thinking`) during streaming.

- [x] **Colored committed tool bullets, `ToolOutput.summary`, and Bash exit status:** `render_tool_done_block` renders green/crimson bullets with real `ok` (`!output.timed_out && status == "code(0)"` in `src/tools/bash.blood`) and `summary`, committing once to scrollback while running state stays in the live region.

- [x] **Parallel `LiveToolPreview` rows:** Streaming loop displays concurrent tool previews above the composer while chunks arrive.

- [x] **`/compact` tree summary without `erase_screen`:** `/compact` commits `render_compact_summary(count, live_caps)` directly through `cli_commit_out` (ADR-001 compliant; no `erase_screen`).

- [x] **`Up` to edit queued message while streaming:** Pressing `Up` with an empty draft pops the queued prompt back into the composer during streaming.

- [x] **Compact status footer:** `render_status_footer` renders model/hint metadata below the composer.

- [x] **`Ctrl+O` expand buffer/action:** `KeyEvent.CtrlO` (byte `15`) bubbles out of `cli_prompt_with_skills_and_plugins_state` as `PromptOutcome.Expand(draft)` and `src/app.blood` commits `last_expandable_title` + `last_expandable_body` inline via `cli_commit_out` (preserving the live draft, never using alt screen or `erase_screen`).

- [x] **Reasoning / effort options (Claude Code + OpenCode + Hermes UX):**
  - Canonical levels, config (`effort` / `effort_overrides`), `BLOODBOT_EFFORT`, `--effort <level>`, `provider/model#effort` shorthand, `/effort [level]` slash command (`max` session-only), `Ctrl+T` cycling (bubbled via `PromptOutcome.CycleEffort(draft)` while preserving draft), status/header display next to model name, `models.dev/api.json` TTL cache with family fallback, and wire mapping for OpenRouter, OpenAI Chat, Codex Responses, Anthropic, and Google Gemini.
  - _Deferred sub-detail:_ `←`/`→` effort slider inside `/models` picker is not yet wired.
