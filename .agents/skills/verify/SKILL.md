---
name: verify
description: Verify a change with a real pass on every affected surface before claiming done, or deliberately tighten a repo's verification setup when a run reveals friction or a gap.
---

# Verify

A passing build or test is never **proof**. Prove a change works with a **real pass** on every affected **surface**, inside a **safe boundary**, and report exactly what you observed.

Use the canonical terms in [`GLOSSARY.md`](../../GLOSSARY.md): **surface**, **target**, **readiness signal**, **real pass**, **proof**, **permanent test**, **keep bar**, **safe boundary**, and **stand-in**.

## Verify a change

1. **Load local guidance.** Read the repo's verification instructions (`AGENTS.md`, `CLAUDE.md`, or its local verify skill). Done when you know the **target**, **readiness signal**, **safe boundary**, and every **surface** — or you know the repo lacks them (in which case invoke `verify-setup` or do the minimal safe setup first).
2. **Hold the safe boundary and manage lifecycle.** Protect real user data and irreversible or costly side effects (database branch, copied state, test account/recipient). Prefer real services on a safe **target** over mocks; use a **stand-in** only when a real call would harm real users, corrupt state, or incur real cost. Capture PIDs at spawn and stop only what you started (never kill by pattern like `pkill -f`). Keep the app running while the user is actively inspecting or iterating.
3. **Pick the real target.** Use the local dev server or built binary by default; use a preview deployment or staging URL when behavior depends on real hosting, auth redirects, webhooks, or edge middleware. Wait for the **readiness signal**.
4. **Run a real pass.** Exercise the exact flow you changed:
   - **UI:** inspect the rendered result, click through the controls, fill forms, and check layout, hierarchy, alignment, and ergonomics. Confirm the backend or persisted state updated — verify past toasts and optimistic updates. Fix layout, interaction, or state defects you observe before handing back.
   - **CLI / TUI / API:** run the built command or real request and inspect stdout, stderr, exit code, and real side effects (files written, rows changed, events emitted). For bloodbot TUI/tool changes, a real-PTY pass on `build/bloodbot` is required before claiming the change is done (never rely on `blood check` or unit tests alone).
5. **Account for every surface.** For each **surface** the product ships, either verify it with a **real pass** or state the concrete product reason it does not apply (skip bare `"N/A"` or `"deferred"`). Done when zero surfaces are unaccounted for.
6. **Keep permanent tests lean.** Record your **proof** without automatically adding a test. Commit a **permanent test** only when it clears the **keep bar**.
7. **Report proof honestly.** State the **target** used, what you ran or clicked, what you observed, visual before/after captures where relevant, permanent tests kept (or `none`), and anything left unchecked with the reason.

## Step 1: Easy Proving Workflow (`tools/ci/prove.sh` + `atpaawej/ptywright`)

Start every verification pass with the single deterministic proving command powered by `atpaawej/ptywright` inside a throwaway temp `HOME`, `BLOODBOT_WORKSPACE`, and `BLOODBOT_STATE_DIR` (zero clutter in `~/.bloodbot`):

- **Default sandboxed mock proof:** `bash tools/ci/prove.sh` — runs the core task flow, non-blocking responsiveness, and UI proofs against the built `build/bloodbot` binary using a local HTTP stand-in.
- **Capture primary visual proof screenshots:** `bash tools/ci/prove.sh --screenshots /tmp/bloodbot-proof` — saves real rendered `ptywright` terminal screenshots for inspection before shipping any UI/TUI change.
- **Live read-only proof:** `bash tools/ci/prove.sh --live` — runs the same throwaway sandbox using the user's real configured LLM read-only.

## Wire & Guard Checks (`tools/ci/bloodbot_e2e.py`, `tools/ci/tui_devtools.py`)

Keep `bloodbot_e2e.py` and `tui_devtools.py` for end-to-end protocol assertions, ADR-001/non-blocking guard checks, and low-level PTY wire-log inspection:

- **Full CI suite:** `bash tools/ci/verify.sh` — runs ADR-001/non-blocking guards, `check_skills.py`, `check_plugins.py`, `blood check`, native `blood test`, `blood build`, `bloodbot_e2e.py`, `tui_devtools.py --scenario all`, and `bash tools/ci/prove.sh --suite all --mode mock` (when `node` and `npx` are on `PATH`).
- **E2E protocol checks:** `python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot`
- **PTY wire-log / DevTools CLI:** `python3 tools/ci/tui_devtools.py --binary build/bloodbot --scenario all`
- **Interactive DevTools / MCP mode:** `python3 tools/ci/tui_devtools.py --mcp` — exposes interactive PTY session control and `tui_wire_log` / `tui_snapshot` for debugging live rendering, composer state, and non-blocking tool execution.

## Improve the setup (deliberate pass)

When a run exposes friction — flaky startup, missing seed data, an undocumented **surface**, an unnecessary **stand-in**, a trap that wasted time, or an escaped bug — surface it and tighten the setup in a separate, reviewable edit rather than silently mutating rules mid-task:

- Remove friction in the app or dev setup first; add prose only for traps the environment cannot express.
- Keep `AGENTS.md` and the local verify skill short — cache only what a cold agent would get wrong without it.
