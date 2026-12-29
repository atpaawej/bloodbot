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

## Verification & Proof Rule (COMPULSORY — No Unproved Changes, Pushes, or PRs)

- **Compulsory rule:** Every time you ship a change, commit, **push to `main`**, **create or update a PR**, or claim work is done, **proving it works is compulsory**. A passing `blood check` or unit test is **never** proof.
- **Run the real binary & prove it interactively:** Follow `.agents/skills/verify/SKILL.md`:
  1. Run `bash tools/ci/verify.sh` (runs self-tested ADR-001/non-blocking guards, `check_skills.py`, `check_plugins.py`, `blood check`, native `blood test`, `blood build`, `bloodbot_e2e.py`, and `tools/ci/tui_devtools.py --binary build/bloodbot --scenario all`).
  2. For any UI, TUI, streaming, or tool-calling change, also drive the real built `build/bloodbot` binary with `tools/ci/tui_devtools.py` (CLI or `--mcp` mode: `tui_launch` / `tui_type` / `tui_key` / `tui_snapshot` / `tui_screenshot` / `tui_wire_log`) and inspect the actual rendered grid/screenshot before shipping.
- **All interactive tool calls stay non-blocking:** Never add direct `execute_tool_result(` calls inside `cli_turn_owned()` (enforced by `tools/ci/test_guards.py`). Every tool runs through the isolated `--exec-tool` worker loop under `ADR-001`.
- **PR proof required:** Fill in all headings of `.github/pull_request_template.md` (`### What changed`, `### How you proved it works`, `### ADR-001 & surface checklist`) with exact commands, verified counts, observed behavior, and screenshots/snapshots for UI changes.
- **Surfaces:** CLI / inline scrollback TUI (`build/bloodbot` binary).
- **Safe boundary:** run against a temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` and a local HTTP stand-in for `/chat/completions`, web, and MCP inside `tools/ci/bloodbot_e2e.py` / `tools/ci/tui_devtools.py` so real user files and paid APIs are untouched.
- **Process rule:** capture PIDs at spawn and stop only processes you started (never `pkill -f`).
- **Honest reporting:** record exact verified counts and any blocked/unverified items in [VERIFYING.md](VERIFYING.md). Never skip, hide, or fake a refused check.
