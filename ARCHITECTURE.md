# Architecture

`bloodbot` keeps the agent core small, pure, and extensible by separating side effects into Blood services.

## Surfaces

- **CLI / Inline Scrollback TUI** (v0.1, current) — `bloodbot` interactive normal-scrollback REPL (no alt-screen) and `bloodbot "prompt"` one-shot mode.
- **Desktop App** (planned) — attaches a native UI layer (e.g. Blood `pkg/ui`) implementing the same `Ui` event service without modifying `agent.blood`.

No permission/policy layer and no messaging gateways are included by design.

## Module Map

```text
  main.blood (CLI flags, inline scrollback REPL, root `provide` wiring)
   ├── commands.blood     Slash command parser, aliases, prefix autocomplete
   ├── tui.blood          Commit-once scrollback + dirty-frame-gated active bar
   ├── providers.blood    10 built-in providers (models.dev-style metadata)
   ├── auth.blood         0600 auth.json store + ChatGPT/Codex OAuth 2.0/PKCE
   └── agent.blood        needs { Llm, Ui, Store, Tools }
        ├── llm.blood     OpenAI-compatible /chat/completions codec + curl layer
        ├── store.blood   Append-only JSONL session store + substring search
        ├── tools.blood   OpenAI tool schemas, truncation, exact edit, dispatcher
        └── skills.blood  SKILL.md frontmatter parser, index, Fs CRUD
  effects.blood           Shared domain types & Llm/Ui/Store services
  config.blood            Env config loader + pure default_config()
```

## Design Guarantees

- **Non-laggy inline TUI:** Completed messages and tool outputs are committed once to terminal scrollback. Only the bottom active region redraws in place, row-diffed so unchanged rows emit 0 bytes. No animations on typing or slash menus.
- **Zero external deps:** Pure Blood stdlib + small C11 shim (`csrc/term.c`, `csrc/net.c`) using `dlopen("libcurl.so.4")` at runtime.
- **Clean provider/auth boundaries:** Adding a new provider is one entry in `providers.blood`. Native Anthropic and OpenAI Responses/Codex transports plug directly behind `Llm` without changing `agent.blood` or `tui.blood`.

## ADR-001: Single-Owner Inline TUI (Immutable — Human Override Only)

**Status:** Accepted (permanent architectural law — **no agent may supersede or weaken this decision without explicit human approval**).

1. **One terminal owner, one live state:** Exactly one `TerminalController` / `ScreenState` lives from startup until exit. It owns raw mode, `prev_rows`, `draft_bytes`, `queued`, `KeyParser`, and the active stream handle.
2. **No erasing or recreating the composer:** `cli_prompt` must not erase the composer on `Enter`, and no turn transition, tool call, or stream EOF may unmount and recreate the composer.
3. **No secondary terminal owners:** `http.blood` must never draw its own composer, enter raw mode, or write directly to stdout/TTY. It emits typed stream/transport events only.
4. **No per-event fake renderer state:** `InlineTuiUi` (or any `Ui` adapter) must never instantiate ad-hoc or hardcoded `RendererState` structs per `ToolStart` / `ToolDone` event.
5. **No disk handoff for live input state:** `draft` and `queued` live strictly in memory inside the single controller — never serialized through temp handoff files (`stream_handoff.json`).
6. **No `stty` flapping:** Raw mode is entered once at interactive startup and restored once on exit (plus signal/panic cleanup).
7. **Row-diffed live region, append-only transcript:** Committed blocks enter normal scrollback once and are never redrawn. The live region is row-diffed so unchanged rows (and idle ticks) emit **0 bytes**. Only changed rows are written, wrapped in synchronized output (`?2026h/?25l … ?25h/?2026l`). No alternate-screen rendering (`?1049`, `?1047`, `?47`).
