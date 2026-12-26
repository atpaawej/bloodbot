# bloodbot

Blood package (`package.blood` + `.blood` files) — lightweight Hermes-style personal coding agent with typed effects and zero external dependencies.

## Blood Commands

- Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
- Run `blood check` after every edit (auto-syncs disk).
- Run `blood test --engine vm` for pure unit tests (works without Clang).
- Run `blood test` and `blood build bloodbot.main -o ./bloodbot` when Clang 16+ is available.

## Architecture & Orchestration

- Read [ARCHITECTURE.md](ARCHITECTURE.md) before adding modules or changing effect boundaries.
- Keep `agent.blood` decoupled behind `Llm`, `Ui`, `Store`, and `Tools` so the planned desktop UI can attach cleanly.
- Do **not** add permission/policy layers or messaging gateways (Telegram/Discord/etc.) unless explicitly requested.
- When delegating work to parallel agents, keep file ownership non-overlapping around `effects.blood`:
  - Core: `effects.blood`, `config.blood`, `store.blood`, `core_tests.blood`
  - Tools & Skills: `skills.blood`, `tools.blood`, `tools_tests.blood`
  - LLM transport: `llm.blood`, `llm_tests.blood`
  - Agent loop: `agent.blood`, `agent_tests.blood`
  - CLI entrypoint: `main.blood`

## Verification

- Follow `.agents/skills/verify/SKILL.md` for verifying changes.
- A passing build or unit test is never **proof** — run a real pass on every affected **surface** before claiming done.
- **Surfaces:** CLI / REPL (`bloodbot` binary).
- **Safe boundary:** run against a temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` and a local HTTP stand-in for `/chat/completions` so real user files and paid APIs are untouched.
- **Process rule:** capture PIDs at spawn and stop only processes you started.
