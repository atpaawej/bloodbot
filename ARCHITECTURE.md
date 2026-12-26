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

- **Non-laggy inline TUI:** Completed messages and tool outputs are committed once to terminal scrollback. Only the bottom active bar redraws in place, gated by `TuiFrameGate` so unchanged frames emit 0 bytes. No animations on typing or slash menus.
- **Zero external deps:** Pure Blood stdlib; `curl` handles HTTP/HTTPS until a native `http` layer replaces `OpenAiCurlLlm`.
- **Clean provider/auth boundaries:** Adding a new provider is one entry in `providers.blood`. Native Anthropic and OpenAI Responses/Codex transports plug directly behind `Llm` without changing `agent.blood` or `tui.blood`.
