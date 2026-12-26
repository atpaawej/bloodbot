# bloodbot

Blood package (`package.blood` + `.blood` files) — lightweight Hermes-style personal coding agent with typed effects and zero external dependencies.

## Blood Commands

- Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
- Run `blood check` after every edit (auto-syncs disk).
- Run `blood test --engine vm` for pure unit tests (works without Clang).
- Run `blood test` and `blood build bloodbot.main -o build/bloodbot` when Clang 16+ is available.

## Architecture & Orchestration

- Read [ARCHITECTURE.md](ARCHITECTURE.md) before adding modules or changing effect boundaries.
- Keep `agent.blood` decoupled behind `Llm`, `Ui`, `Store`, and `Tools` so the planned desktop UI can attach cleanly.
- **ADR-001 (MANDATORY — human override only):** No agent may supersede or weaken the single-owner inline TUI architecture defined in [ARCHITECTURE.md](ARCHITECTURE.md) (`ADR-001`). Specifically: one terminal owner/state for the full session, no erasing/recreating the composer on Enter/tool calls/EOF, no `http.blood` composer or raw mode, no per-event fake `RendererState`, no `stream_handoff.json` temp handoff for live draft/queue, no `stty` flapping, and row-diffed live rendering with 0 bytes emitted for unchanged rows.
- Do **not** add permission/policy layers or messaging gateways (Telegram/Discord/etc.) unless explicitly requested.
- When delegating work to parallel agents, keep file ownership non-overlapping around `effects.blood`:
  - Core: `effects.blood`, `config.blood`, `store.blood`, `core_tests.blood`
  - Tools & Skills: `skills.blood`, `tools.blood`, `tools_tests.blood`
  - LLM transport: `llm.blood`, `llm_tests.blood`
  - Agent loop: `agent.blood`, `agent_tests.blood`
  - Providers & Auth: `providers.blood`, `providers_tests.blood`, `auth.blood`, `auth_tests.blood`
  - Slash commands & TUI: `commands.blood`, `commands_tests.blood`, `tui.blood`, `tui_tests.blood`
  - CLI entrypoint: `main.blood`
  - Verification harness: `tools/ci/*`, `VERIFYING.md`

## Verification Rule (MANDATORY — No Unproved Ships)

- **Hard rule:** Before shipping, committing, or claiming any change is done, it **must be proved to work** on every affected **surface** using a real pass. A passing `blood check` or unit test is **never** proof.
- Follow `.agents/skills/verify/SKILL.md` and run `bash tools/ci/verify.sh`.
- **Surfaces:** CLI / inline scrollback TUI (`build/bloodbot` binary).
- **Safe boundary:** run against a temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` and a local HTTP stand-in for `/chat/completions` inside `tools/ci/bloodbot_e2e.py` so real user files and paid APIs are untouched.
- **Process rule:** capture PIDs at spawn and stop only processes you started (never `pkill -f`).
- **Honest reporting:** record exact verified counts and any blocked/unverified items in [VERIFYING.md](VERIFYING.md). Never skip, hide, or fake a refused check.
