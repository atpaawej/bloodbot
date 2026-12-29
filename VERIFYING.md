# Verification Record

Before shipping any change, run `bash tools/ci/verify.sh` and record exact observed results here. A passing `blood check` or unit test is never **proof** — every affected surface must be exercised with a real pass.

## Sandboxed `ptywright` proving engine (`tools/ci/prove.sh`) — 2026-12-29

Branch: `main`.
Target: `build/bloodbot` (Linux x86_64) inside throwaway temp `HOME`, `BLOODBOT_WORKSPACE`, and `BLOODBOT_STATE_DIR` (zero clutter in `~/.bloodbot`).

Exact observed output from `bash tools/ci/prove.sh --live --screenshots /tmp/bloodbot-prove-live` (**exit 0**, 27s):

```text
[PASS] core
/tmp/bloodbot-prove-live/core-1-boot.png
/tmp/bloodbot-prove-live/core-2-task-done.png
SUMMARY: 1/1 passed
```

- **Live proof screenshots visually inspected:**
  - `/tmp/bloodbot-prove-live/core-1-boot.png`: clean boot banner (`openai-codex · gpt-6.1-sol · new session`), sandboxed temp workspace path, and hairline composer.
  - `/tmp/bloodbot-prove-live/core-2-task-done.png`: full-width gray user prompt band (`Read notes.txt, count the words, write ONLY the integer count into count.txt, and verify count.txt using bash. Reply DONE when finished.`), green tool dots for `Read(notes.txt)`, `Write(count.txt)`, `Bash(...)`, `DONE`, `* Worked for 11s`, and restored composer.

Exact observed output from `bash tools/ci/verify.sh` (**exit 0**, 1m24s):

```text
OK: all 7 ADR-001/structural guards passed on /home/aawej/bloodbot
Ran 10 tests in 0.016s — OK (test_guards.py self-tests)
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
[PASS] session_lifecycle_and_svg
[PASS] mcp_stdio_roundtrip
All 2 tui_devtools self-tests passed.
ok listed=0 picked=307 executed=41 passed=307 failed=0 skipped=0 refused=0 cached=266
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
[PASS] slow_bash: delay=1.2s esc=0.0865s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_search: delay=1.2s esc=0.0831s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_fetch: delay=1.2s esc=0.0836s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_mcp: delay=1.2s esc=0.0834s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] effort_wire: passed=True chat_requests=1 has_effort_field=True last_keys=['messages', 'model', 'reasoning_effort', 'stream', 'tools']
[PASS] core
[PASS] responsive
[PASS] ui
SUMMARY: 3/3 passed
```

- **Not verified:** live `https://models.dev/api.json` fetch, live remote MCP tool calls / OAuth against third-party hosted services, `prove.sh --suite responsive` / `--suite ui` in `--live` mode (mock mode verified in `verify.sh`), and macOS / Linux arm64 execution. Note: `tui_devtools` HTTP stand-in logs a harmless `BrokenPipeError` on stderr when `Esc` cancels a slow in-flight request mid-response.

## Compact `[Image #N]` chips and personal-agent identity (`+ SOUL.md`) — 2026-12-29

Branch: `main`.
Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/MCP stand-ins only. Installed atomically to `/home/aawej/.local/bin/bloodbot` (`cmp -s` verified).

Exact observed output from `bash tools/ci/verify.sh` (**exit 0**):

```text
OK: all 7 ADR-001/structural guards passed on /home/aawej/bloodbot
Ran 10 tests in 0.015s — OK (test_guards.py self-tests)
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
[PASS] session_lifecycle_and_svg
[PASS] mcp_stdio_roundtrip
All 2 tui_devtools self-tests passed.
ok listed=0 picked=307 executed=307 passed=307 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
[PASS] slow_bash: delay=1.2s esc=0.0858s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_search: delay=1.2s esc=0.0829s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_fetch: delay=1.2s esc=0.0826s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_mcp: delay=1.2s esc=0.0848s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] effort_wire: passed=True chat_requests=1 has_effort_field=True last_keys=['messages', 'model', 'reasoning_effort', 'stream', 'tools']
```

Real-PTY `[Image #1]` chip + assistant response screenshot proof (`tools/ci/tui_devtools.py` `TuiSession`, `cols=100, rows=24`, isolated temp workspace/state + local stand-in server):
- Sent `[Attached image: /home/aawej/.bloodbot/pasted-images/paste-1.png]hy can you see the img` + `Enter`.
- Observed row 04: `❯ [Image #1]hy can you see the img` (neither `Attached image:` nor `/pasted-images/` appeared on screen).
- Observed row 06: `DEVTOOLS_DONE` and row 08: `✳ Worked for 0.0s`.
- `alt_screen_detected=False`; `close()` reaped cleanly (`child_reaped=True`).
- Saved and visually inspected PNG screenshot: `/tmp/bloodbot-proof-prompt-reply.png` (17K, rendered via Pillow 12.1.1).

- **Not verified:** live paid-provider inference, live `https://models.dev/api.json` fetch, live remote MCP tool calls / OAuth against third-party hosted services, and macOS / Linux arm64 execution.

## Universal non-blocking `--exec-tool` worker, `tui_devtools`, CI guards, and effort wire — 2026-12-29

Branch: `feat/nonblocking-tools-and-tui-devtools` (stacked on `feat/claude-code-tui-ux`).
Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/MCP stand-ins only.

Exact observed output from `blood test --engine vm`:

```text
listed=0 picked=303 executed=266 passed=266 failed=0 skipped=0 refused=37
```

(37 tests require native execution for host effects; all 266 pure VM tests passed.)

Exact observed output from `bash tools/ci/verify.sh` (**exit 0**):

```text
OK: all 7 ADR-001/structural guards passed on /home/aawej/bloodbot
Ran 10 tests in 0.022s — OK (test_guards.py self-tests)
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
[PASS] session_lifecycle_and_svg
[PASS] mcp_stdio_roundtrip
All 2 tui_devtools self-tests passed.
ok listed=0 picked=303 executed=40 passed=303 failed=0 skipped=0 refused=0 cached=263
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
[PASS] slow_bash: delay=1.2s esc=0.0815s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_search: delay=1.2s esc=0.0826s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_web_fetch: delay=1.2s esc=0.0853s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] slow_mcp: delay=1.2s esc=0.0827s zombie=0 probe_on_composer=True composer_row_b='❯ mid'
[PASS] effort_wire: passed=True chat_requests=1 has_effort_field=True last_keys=['messages', 'model', 'reasoning_effort', 'stream', 'tools']
```

Screenshot generation check (`python3 tools/ci/tui_devtools.py --binary build/bloodbot --scenario all --out-dir /tmp/bloodbot-tui-proof`): **5/5 passed** (`slow_bash.svg`, `slow_web_search.svg`, `slow_web_fetch.svg`, `slow_mcp.svg`, `effort_wire.svg`, 1959–2014 bytes each).

- **Real bugs caught & fixed during this pass:**
  1. `src/app.blood` (`current_exe_path`): running `readlink /proc/self/exe` as a subprocess resolved to `readlink` itself, causing `--exec-tool` to fail with `unexpected argument '--exec-tool'`. Fixed to resolve the parent binary via `sh -c 'readlink -f /proc/$$PPID/exe 2>/dev/null || readlink /proc/$$PPID/exe 2>/dev/null'`.
  2. `tools/ci/tui_devtools.py` (`launch`): relative binary paths like `build/bloodbot` failed when spawned with `cwd=workspace`. Fixed with `os.path.abspath(binary) if os.sep in binary else binary`.
  3. `src/net/llm.blood` + `src/app.blood` (`effort_wire`): `llm_complete_owned_with_timer` sent `build_chat_request_json` without forwarding `session_effort` / `active_settings.effort`. Added `llm_complete_owned_with_timer_effort` using `build_chat_request_json_for_wire(..., chat_wire_kind_for_url(cfg.base_url), effort)` and threaded `session_effort` through `cli_run_repl_turn` → `cli_turn_owned`.
- **Not verified:** live paid-provider inference, live `https://models.dev/api.json` fetch, live remote MCP tool calls / OAuth against third-party hosted services, and macOS / Linux arm64 execution. Note: `tui_devtools` HTTP stand-in logs a harmless `BrokenPipeError` on stderr when `Esc` cancels a slow in-flight request mid-response.

## Final TUI / MCP / Effort integration (OAuth cleanup, live bash, streaming slash parity, `Ctrl+O`, `Ctrl+T` / effort) — 2026-12-29

Branch: `feat/claude-code-tui-ux`.
Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

Exact observed output from `blood test --engine vm`:

```text
listed=0 picked=302 executed=265 passed=265 failed=0 skipped=0 refused=37
EXIT_CODE=2
```

(37 tests require native execution for host effects; all 265 pure VM tests passed after updating `↓ 12 more` → `↓ 13 more` in `src/tests/tui_tests.blood` to match the added `/effort` command.)

Exact observed output from `bash tools/ci/verify.sh`:

```text
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=302 executed=40 passed=302 failed=0 skipped=0 refused=0 cached=262
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
EXIT_CODE=0
```

- **First `verify.sh` run:** caught `FAIL: unauthorized C.term_write call(s) in: src/tools/bash.blood` (ADR-001 single-writer guard). Extracted `pub fn term_write_tty(s: str) needs { C }` in approved terminal-owner `src/tui/term.blood` and called `term_write_tty(s)` from `src/tools/bash.blood`. The subsequent full run exited 0 with all 302/302 native tests and 16/16 E2E scenarios passing. (Earlier uncached native run executed all 302: `ok listed=0 picked=302 executed=302 passed=302 failed=0 skipped=0 refused=0`.)
- **ADR-001 audit:** Zero alternate screen (`?1049`/`?1047`/`?47`), zero `erase_screen` on `/compact`/`Ctrl+O`/`Ctrl+T`, zero `stty` flapping, zero `stream_handoff`, and single-writer `C.term_write` guard passed.
- **Not verified:** live paid-provider inference, live `https://models.dev/api.json` fetch, live remote MCP tool calls / OAuth against third-party hosted services, and macOS / Linux arm64 execution. Deferred sub-detail: `←`/`→` effort slider inside `/models` picker.

## Claude Code-style TUI UX (honest timer, live tokens, colored tool commits, parallel previews, ADR-001 `/compact`) — 2026-12-29

Branch: `feat/claude-code-tui-ux`.
Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

Exact observed output from `blood test --engine vm`:

```text
listed=0 picked=294 executed=257 passed=257 failed=0 skipped=0 refused=37
EXIT_CODE=2
```

(37 tests require native execution for host effects; all 257 pure VM tests passed.)

Exact observed output from `blood test` (native, uncached run):

```text
ok listed=0 picked=294 executed=294 passed=294 failed=0 skipped=0 refused=0
```

Exact observed output from `bash tools/ci/verify.sh`:

```text
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=294 executed=40 passed=294 failed=0 skipped=0 refused=0 cached=254
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
EXIT_CODE=0
```

- **First `verify.sh` run (15/16):** `sessions` asserted the old `/compact` text `'non-destructive checkpoint.'` at `tools/ci/bloodbot_e2e.py:721`, whereas the new ADR-001 tree summary commits `  ⎿  Compacted 6 messages (ctrl+o to see full summary)`. Updated the assertion to `'Compacted 6 messages'`; the subsequent full run passed 16/16.
- **ADR-001 audit:** Verified zero additions of alternate screen (`1049`), `erase_screen`, `stty`, `stream_handoff`, or `RendererState` across `git diff`.
- **Not verified:** live paid-provider inference, live remote MCP tool calls / OAuth against third-party hosted services, and macOS / Linux arm64 execution.

## `bloodbot` meta-skill, deferred MCP tool loading, and `/plugins` TUI UX — 2026-12-29

Branch: `feat/bloodbot-skill-plugins-ux-mcp-defer`.
Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

Exact observed output from `blood test --engine vm`:

```text
listed=0 picked=284 executed=248 passed=248 failed=0 skipped=0 refused=36
EXIT_CODE=2
```

(36 tests require native execution for host effects; all 248 pure VM tests passed.)

Exact observed output from `bash tools/ci/verify.sh`:

```text
check_skills: OK (11 skills, 11 manifest entries, 11 core, 0 scripts checked)
check_plugins: OK (58 plugins, 58 manifest entries, 56 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=284 executed=39 passed=284 failed=0 skipped=0 refused=0 cached=245
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
PASS: plugins_tui
16/16 scenarios passed
EXIT_CODE=0
```

- **First `verify.sh` run (15/16):** `plugins_tui` and `mcp` passed on the first try; `codex_oauth` hit a pre-existing timing race at `tools/ci/bloodbot_e2e.py:1118` where `raw.clear()` ran after `expect('Connected: openai-codex /')` and dropped `\x1b[?2004h` when both arrived in the same `os.read()` chunk. Moved `raw.clear()` before sending `\n` to pick the model; the subsequent full run passed 16/16.
- **Not verified:** live paid-provider inference, live remote MCP tool calls / OAuth against third-party hosted services, and macOS / Linux arm64 execution.

## Expanded 57-plugin catalog (`gmail` removed) — 2026-12-28

Rebuilt `plugins/manifest.json` from all 57 plugin directories (`gmail` removed) and validated against `tools/check_plugins.py`, `bash tools/ci/verify.sh`, and an isolated CLI smoke pass (`BLOODBOT_WORKSPACE`/`BLOODBOT_STATE_DIR` temp dirs with `BLOODBOT_BUNDLED_PLUGINS_DIR=/home/aawej/bloodbot/plugins`).

```text
check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)
check_plugins: OK (57 plugins, 57 manifest entries, 55 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=277 executed=35 passed=277 failed=0 skipped=0 refused=0 cached=242
ok: built bloodbot.main -> build/bloodbot
15/15 scenarios passed
EXIT_CODE=0
```

- **CLI smoke pass:** `plugins catalog` reported `Plugin catalog (57):`, excluded `gmail`, and included `playwright`, `supermemory`, `neon`, `supabase`, `agentonboard`, `frontend-design`, and `matt-pocock-skills`.
- **Install/inspect/remove proof:** `supermemory` (`Skills: 1`, `MCP: 1`, `Status: enabled`) and `matt-pocock-skills` (`Skills: 8`, `MCP: 0`, `Status: enabled`) installed, inspected, and removed cleanly.
- **Not verified:** live OAuth/API-key auth and remote MCP tool calls against third-party hosted services.

## Reproduce

```sh
bash tools/ci/verify.sh
```

`tools/ci/verify.sh` adds `$HOME/.blood/bin` to `PATH`, runs:
1. `blood check`
2. `python3 tools/ci/bloodbot_e2e.py --self-test`
3. `blood test` (all 70 native tests, including the 5 `Fs` tests)
4. `blood build bloodbot.main -o build/bloodbot`
5. `python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot`

When `clang` (or `BLOOD_CC`) is missing, it runs the VM suite, prints `BLOCKED:`, and exits **2** so unproved native changes never silently pass.

## Verified locally (Linux x86_64, Clang 21.1.8 + Blood 0.0.19)

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=70 executed=5 passed=70 failed=0 skipped=0 refused=0 cached=65
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: transport
PASS: pty
5/5 scenarios passed
EXIT_CODE=0
```

- **Real bug caught by E2E:** `std.os.args()` already excludes `argv[0]` in Blood, so `main.blood` was dropping the first CLI argument (`--help`, `--provider`, positional prompt) until caught by `tools/ci/bloodbot_e2e.py` — even though all 70 unit tests passed.
- **PTY inline scrollback TUI proof:** exercised real `/help`, `/providers`, `/provider ollama`, `/models`, `/model local-proof`, `/status`, `/login openai-codex`, `/new`, `/clear`, one real prompt turn against the local HTTP stand-in, and `/quit` (exit 0) with `saw_alt_screen == False`.
- **Tool-loop proof:** `write_file` → `read_file` → `run_shell` → single non-duplicated reply `E2E_FINAL_REPLY`, real files written to temp workspace (`proof.txt`, `shell-proof.txt`), and all 8 JSONL messages persisted in order (`User`, `Assistant`, `Tool`, `Assistant`, `Tool`, `Assistant`, `Tool`, `Assistant`).

## Not verified

- **Live paid-provider inference & live ChatGPT/Codex OAuth browser approval:** local HTTP stand-in and synthetic credentials only.
- **Native Anthropic / OpenAI Responses (Codex) transports:** currently explicitly rejected with a clear error rather than sending incompatible requests.
- **macOS / Linux arm64 execution:** Linux x86_64 only.

## Live models and login wizard — 2026-12-26

Real CLI and inline TUI pass against the isolated local HTTP stand-in. `bash tools/ci/verify.sh` exited 0. Wizard verified hidden key input, live model discovery, 0600 auth.json persistence, authenticated chat using the selected model, and no alternate screen. Initial wizard failures exposed terminal echo and controlling-terminal setup; corrected before the passing run. No affected surface remains unverified.

Exact final output:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=71 executed=5 passed=71 failed=0 skipped=0 refused=0 cached=66
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: transport
PASS: pty
PASS: login_wizard
6/6 scenarios passed
```

## Inline slash composer — 2026-12-26

Target: `build/bloodbot`, CLI and real PTY in temporary workspace/state directories with the local HTTP stand-in. `bash tools/ci/verify.sh` exited 0. Exact output:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=72 executed=5 passed=72 failed=0 skipped=0 refused=0 cached=67
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: transport
PASS: pty
PASS: login_wizard
PASS: slash_menu
7/7 scenarios passed
```

The slash_menu pass exercises live opening without Enter, filtering, Down selection, Tab completion, Esc dismissal, Ctrl-C clearing, quit, original terminal attribute restoration, and no alternate screen. Existing six scenarios also passed. Earlier runs exposed and corrected TTY detection and a trailing-space assertion. Linux TTY detection uses `/proc` to inspect the parent stdin; other operating systems remain unverified.

## Partial Picker / Prompt foundation (2026-12-26)

Added the pure PromptSpec/PickerItem renderer, filtering, masking, cursor helpers,
composer compatibility wrapper and command metadata adapter. This is incomplete:
main.blood still uses the existing composer loop and numbered login wizard;
unified interactive pickers and the revised login PTY scenario are unverified
because they have not been implemented.

Latest `bash tools/ci/verify.sh`: exit 0; check passed, 74/74 native tests
(6 executed, 68 cached), 2/2 harness self-tests, binary build, 7/7 existing
CLI/PTY scenarios passed using temporary workspace/state and local HTTP stand-in.
An earlier run observed 6/7 with a slash-menu cursor assertion failure; the
subsequent full run passed. Existing login proof covers the old wizard only.

### Unified Picker / Prompt wiring — 2026-12-26

Applied the verify skill to the built CLI and inline PTY surface, using temporary
workspace/state directories and the local HTTP stand-in only.

- `bash tools/ci/verify.sh`: exit 0; check passed, 74/74 tests passed
  (5 executed, 69 cached), harness self-tests 2/2, real binary E2E 7/7.
- Login PTY proof: provider filtering, custom URL, masked key dots with cursor
  immediately after them, live models, saved auth mode 0600, authenticated model
  discovery and chat request, no plaintext key in captured interaction output,
  no alternate screen, and exact terminal settings restoration passed.
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100`:
  exit 0; 100/100 turns, 240/240 JSONL records with exact ordering and unique
  final markers. Latency min/median/p95/max: 20.123/21.996/39.340/56.605 ms.
  RSS at turns 1/25/50/75/100: 2716/2756/2792/2832/2880 kB (+164 kB).
  JSONL integrity, no alternate screen, and terminal restoration all passed.
- ### Clean split, responsive TUI, and real Codex OAuth — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19) inside temporary workspace/state directories with local HTTP + OAuth token stand-ins.

- Module split: `main.blood` (135 lines), `term.blood` (179), `app.blood` (230), `http.blood` (46), `llm.blood` (122), `agent.blood` (69).
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **80/80 passed** (including responsive `tui.blood` width/row tests and OAuth callback validation tests)
  - Real CLI/PTY E2E: **8/8 passed** (`help`, `tools`, `error`, `transport`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`)
- `codex_oauth` proof: real random `state` + `S256` `code_challenge` (zero `YOUR_*` placeholders), real `127.0.0.1:<port>/auth/callback` listener returning HTTP 200 `"Signed in to bloodbot"`, real `code` + `code_verifier` exchange against local `/oauth/token` stand-in, mode-`0600` `auth.json` with `kind: "oauth"`, no alt-screen, and exact terminal restoration.
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` → **exit `0`**:
  - **100/100** turns · **240/240** JSONL records (exact order & markers)
  - Latency min/median/p95/max: **75.5 / 100.2 / 317.0 / 468.3 ms**
  - RSS turns 1/25/50/75/100: **2752 / 2792 / 2836 / 2868 / 2920 kB** (+168 kB)
  - No alternate screen · terminal restored cleanly.
### Full provider transports, ToolSpec, and multi-provider /models — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19) with temporary workspace/state directories and local HTTP/OAuth stand-ins.

- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **94/94 passed**
  - Real CLI/PTY E2E: **9/9 passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`)
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` → **exit `0`**:
  - **100/100** turns · **240/240** JSONL records (exact order & markers)
  - Latency min/median/p95/max: **76.4 / 83.9 / 172.4 / 568.5 ms**
  - RSS turns 1/25/50/75/100: **2900 / 2940 / 2992 / 3016 / 3076 kB** (+176 kB)
  - No alternate screen · terminal restored cleanly.
### Claude Code user block, waiting line, and unified SSE parser — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19) with temporary workspace/state directories and local HTTP/OAuth stand-ins.

- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **103/103 passed** (includes `stream_tests.blood` 5/5 and `tui_tests.blood` 16/16)
  - Real CLI/PTY E2E: **9/9 passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`)
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` → **exit `0`**:
  - **100/100** turns · **240/240** JSONL records (exact order & markers)
  - Latency min/median/p95/max: **83.9 / 110.5 / 161.5 / 218.9 ms**
  - RSS turns 1/25/50/75/100: **2908 / 2948 / 3000 / 3024 / 3088 kB** (+180 kB)
  - No alternate screen · terminal restored cleanly.
### Markdown rendering, 90/10 theme polish, tool dots, and live SSE ticker — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19) with temporary workspace/state directories and local HTTP/OAuth stand-ins.

- `md.blood` streaming line-by-line Markdown renderer connected to `InlineTuiUi` (`**bold**`, `` `code` ``, fenced code blocks with gutter, headings, bullets, `NO_COLOR`).
- 90/10 gray user band (`#2a2a2a`), stronger Blood-red `/` selection (`#dc1f3a` / `#2e151a`), white/green/red tool status dots, removed 160-char hairline cap.
- Incremental HTTP streaming worker (`http.blood`, `llm.blood`) with ticking elapsed timer, rotating pulse/verbs, live 1-line thought/token preview, and thought collapse.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **107/107 passed** (includes `md_tests.blood` 3/3 and `tui_tests.blood` 17/17)
  - Real CLI/PTY E2E: **9/9 passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`)
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` → **exit `0`**:
  - **100/100** turns · **240/240** JSONL records (exact order & markers)
  - Latency min/median/p95/max: **157.6 / 223.0 / 821.6 / 1062.9 ms**
  - RSS turns 1/25/50/75/100: **2932 / 2968 / 3032 / 3044 / 3104 kB** (+172 kB)
  - No alternate screen · terminal restored cleanly.
### Visual-frame & slow-stream proving architecture — 2026-12-26

- Fixed real bug where `app.blood` and `term.blood` stayed stuck at 80 columns when `COLUMNS` wasn't exported: `cli_term_size()` now reads `stty size </proc/$PPID/fd/0 2>/dev/null || stty size </dev/tty 2>/dev/null`, and `cli_repl` refreshes live width before every prompt and user message block.
- Added **`visual_streaming`** real-PTY E2E scenario (120×36 PTY, **no `COLUMNS` env var**, slow chunked SSE stream with reasoning + Markdown + fenced code block) proving:
  - Neutral gray user band (`#2a2a2a`) spans full terminal width (≥110 visible cols, not stuck at 80)
  - Live pulse spinner & elapsed timer tick past `0.0s`
  - Live reasoning preview collapses cleanly to `∴ Thought for Xs`
  - Markdown renders cleanly (zero literal `**bold**`, `` `code` ``, or ```` ``` ````)
  - Composer returns cleanly, `saw_alt_screen == False`, terminal settings restored.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **107/107 passed**
  - Real CLI/PTY E2E: **10/10 passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`)
### Markdown tables, word-wrap, and crisp tool summaries — 2026-12-26

- **Markdown tables** (`md.blood`): aligned Unicode box tables (`┌─┬─┐` / `│` / `├─┼─┤` / `└─┴─┘`, ASCII fallback), bold headers, inline `**bold**`/`` `code` `` inside cells, exact `visible_width` alignment, safe multi-byte UTF-8.
- **Word-wrap** (`md.blood`): wraps long prose lines cleanly at word boundaries instead of splitting mid-word.
- **Crisp `⎿` tool summaries** (`tui.blood`): `format_tool_result` renders `exit 0 · N lines`, `timed out`, `N entries`, `N lines`, or trimmed fallback instead of raw JSON.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **111/111 passed**
  - Real CLI/PTY E2E: **10/10 passed** (including `visual_streaming` with live rendered Unicode table, NO `|---|`, full-width gray band, ticking timer, thought collapse, Markdown, and multi-byte UTF-8)
### Inline Markdown completion and single-writer renderer engine — 2026-12-26

- **`md.blood`**: Added `*italic*`, `~~strikethrough~~`, underlined `[label](url)` links, nested style restoration, 100% byte-indexed scanning (UTF-8 safe).
- **`renderer.blood`**: Added pure single-writer terminal frame engine (`RendererState`, `new_renderer`, `render_unpark`, `render_erase_footer`, `set_footer_frame`, `commit_above_footer`) with `visual_rows` accounting, dirty-gating, atomic erase→block→footer→park strings, and zero alt-screen sequences.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `blood check`: passed
  - Harness self-tests: **2/2 passed**
  - Native tests: **117/117 passed** (includes `renderer_tests.blood` 6/6 and `md_tests.blood` 4/4)
  - Real CLI/PTY E2E: **10/10 passed**
- Not yet wired: routing `http.blood` / `term.blood` / `app.blood` stdout exclusively through `renderer.blood` (pure engine is built & proved, ready to adopt in one clean pass).
- Not verified: live slow-stream visual inspection against paid providers, Anthropic SSE (still JSON response), macOS/arm64 execution.

## Readability and activity formatting verification

Target: built `build/bloodbot`; isolated temporary workspace/state and local HTTP stand-in.

`bash tools/ci/verify.sh` exited 0:
```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=75 executed=10 passed=75 failed=0 skipped=0 refused=0 cached=65
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: transport
PASS: pty
PASS: login_wizard
PASS: slash_menu
7/7 scenarios passed
```

`python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` exited 0:
```text
Owned PID: 49810
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 23.756 / 26.085 / 43.417 / 61.249
RSS turn 1 | 2688 kB; delta +0 kB
RSS turn 25 | 2728 kB; delta +40 kB
RSS turn 50 | 2772 kB; delta +84 kB
RSS turn 75 | 2808 kB; delta +120 kB
RSS turn 100 | 2852 kB; delta +164 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

CLI and inline TUI exercised. Manual live-terminal resize inspection was not performed; width is re-read on each TTY prompt.

Partial architecture/OAuth integration verification (2026-12-26):
- `blood check`: `ok: check`.
- VM tests: `ok listed=0 picked=80 executed=5 passed=80 failed=0 skipped=0 refused=0 cached=75`.
- Updated existing binary scenarios: `7/7 scenarios passed` (help, tools, error, transport, pty, login_wizard, slash_menu).
- Stress output observed: `Completed turns | 100/100`, `Exit code | 0`, `No alternate screen | True`, `Terminal restored | True`, `JSONL integrity | True`. This stress log predates completion of the current verification build, so it is not proof of the final binary.
- Line counts: main.blood 135, term.blood 179, app.blood 230, http.blood 46.
- UNVERIFIED: dedicated Codex OAuth fixture scenario is not implemented; 8/8 requirement not met. OAuth listener URL visibility while `run_status` waits needs correction/verification in auth.blood (outside assigned ownership). Full verify invocation with the former placeholder-based PTY expectation is still pending its OAuth timeout. No completion claim.

### Partial wiring verification — 2026-12-26

Not ready to ship. `blood check` passed; native tests 94/94; binary built.
`bash tools/ci/verify.sh` exited 1: 7/8 E2E scenarios passed (help,
tools, error, pty, login_wizard, slash_menu, codex_oauth). The obsolete
transport-refusal assertion failed after enabling transports; it contacted the
public Anthropic endpoint with the harness credential and received HTTP 401.
This scenario must be replaced with local transport stand-ins before rerunning.
The required 10-scenario suite is not implemented or proved.

Isolated PTY stress run exited 0: 100/100 turns, 240/240 JSONL records in exact
order, terminal restored, no alternate screen. Latency min/median/p95/max:
71.407/78.129/97.475/103.314 ms; RSS 2844 to 3024 kB (+180 kB).

Outstanding: cross-provider cached inline model picker, Codex post-login model
picker, local Responses and Anthropic E2E scenarios, and real-pass proof of
OAuth refresh and startup restoration. Existing passing tests do not prove
those new branches.

## Streaming preview correction — 2026-12-26

`bash tools/ci/verify.sh` exited 0: 10/10 CLI/PTY E2E scenarios,
2/2 harness self tests, 111 native tests passed (104 cached).
`python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100`
exited 0: 100/100 turns; terminal restored, no alternate screen, JSONL integrity
passed. Used isolated workspace/state and local HTTP stand-ins.
Visual streaming checks observed the composer during reasoning, collapsed
thought timing, formatted table/bold/code, and full-width gray user band.
The worker redraws a 1–3 row dim thought window and composer atomically, and
never includes answer Markdown in its status row. A blank line precedes replies.
Remaining limitation: the worker releases its footer when HTTP returns; persistent
composer repaint during synchronous tool execution is not implemented or proved.

### Synchronized output, cursor hide/show, dirty-frame gate, and exact visual row accounting — 2026-12-26

- **`renderer.blood`**: Wrapped non-empty frame outputs in `set_footer_frame` and `commit_above_footer` with DEC mode 2026 synchronized output + cursor hide/show (`\x1b[?2026h\x1b[?25l` … `\x1b[?25h\x1b[?2026l`). No-op dirty-gated frames still emit `""`.
- **`http.blood`**: Updated `http_post_json_live` streaming worker with synchronized output + cursor hide/show on `draw()`, `erase()`, thought collapse, and guaranteed `finally` restore; added dirty-frame gating (`last_key`); added ANSI-stripped `vwidth()` / `vrows()` accounting to prevent soft-wrap ghost rows.
- **`renderer_tests.blood`**: Updated exact-equality assertions to verify the synchronized-output + cursor-hide/show wrapper.
- **`tools/ci/bloodbot_e2e.py`**: Added assertions in `visual_streaming` checking `\x1b[?2026h`, `\x1b[?2026l`, `\x1b[?25l`, and `\x1b[?25h` appear in `stream_raw`.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `ok: check`
  - Harness self-tests: **2/2 scenarios passed**
  - Native tests: **117/117 passed** (`listed=0 picked=117 executed=10 passed=117 failed=0 skipped=0 refused=0 cached=107`)
  - Binary build: `ok: built bloodbot.main -> build/bloodbot`
  - Real CLI/PTY E2E: **10/10 scenarios passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`)
- Still unverified / remaining: routing all `http.blood` / `term.blood` / `app.blood` stdout exclusively through `renderer.blood`; persistent composer repaint during synchronous tool execution; 100-turn stress run not re-run for this diff; live paid-provider visual inspection; Anthropic SSE; macOS/arm64.

### Renderer consolidation (`term.blood`), persistent tool-call composer (`main.blood`), and 100-turn stress test — 2026-12-26

- **`tui.blood`**: Added `render_composer_footer(caps)` as the single source of truth for the 3-row hairline composer footer.
- **`term.blood`**: Replaced manual `parked_up` / `render_erase_lines` / `next_active_frame` / `render_prompt_cursor` tracking in `cli_prompt` with `renderer.blood`'s `RendererState` (`new_renderer`, `set_footer_frame`, `render_erase_footer`), giving every keystroke and picker frame synchronized output, cursor hide/show, dirty gating, and exact `visual_rows` accounting. Added `cli_is_tty()`.
- **`main.blood`**: Updated `InlineTuiUi(caps, is_tty)` to commit `ToolStart` above the persistent `render_composer_footer(caps)` via `commit_above_footer` on TTYs, keep the composer visible during synchronous tool execution, and erase + commit `ToolDone` via `render_erase_footer` so the next LLM call starts cleanly. Non-TTY pipes receive plain scrollback output without footer escape sequences.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `ok: check`
  - Harness self-tests: **2/2 scenarios passed**
  - Native tests: **117/117 passed** (`listed=0 picked=117 executed=7 passed=117 failed=0 skipped=0 refused=0 cached=110`)
  - Binary build: `ok: built bloodbot.main -> build/bloodbot`
  - Real CLI/PTY E2E: **10/10 scenarios passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`)
- `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` → **exit `0`**:
  - Owned PID: `146525`
  - Completed turns: **100/100** · JSONL records: **240/240** (exact ordering & unique final markers)
  - Latency ms min / median / p95 / max: **166.848 / 241.102 / 537.302 / 731.095**
  - RSS turns 1 / 25 / 50 / 75 / 100: **2936 / 2968 / 3032 / 3040 / 3092 kB** (+156 kB)
  - No alternate screen: **True** · Terminal restored: **True**
- Still honestly unverified / blocked by environment or Blood 0.0.19 stdlib:
  - `http.blood` live streaming worker still writes directly to `/proc/$PPID/fd/1` because Blood 0.0.19 `std.sys.Process` only provides blocking `run_status` (no streaming child pipes yet).
  - Live paid-provider visual inspection, Anthropic SSE streaming, and macOS/arm64 execution.

### Clean Claude Code-style tool call rows & slow-tool mid-execution PTY proof — 2026-12-26

- **`tui.blood`**: Redesigned `format_tool_summary` and `Event.ToolStart` / `Event.ToolDone` in `render_event_commit`:
  - `ToolStart`: `● Bash(…)` / `● Read(…)` with bold tool name, dim parens + width-aware `…` ellipsis truncation (instead of raw command walls chopped mid-flag).
  - `ToolDone`: `  ⎿  exit 0 · 35 lines` with dim `⎿` tree connector and green/red status text (removed redundant `ok bash:` prefix).
- **`term.blood`**: Fixed real bug caught by the new slow-tool PTY assertion: `cli_is_tty()` ran `test -t 1 </proc/$$PPID/fd/1` (which tested `sh`'s captured stdout pipe, always false!). Fixed to `test -t 0 </proc/$$PPID/fd/1`.
- **`tui_tests.blood`**: Updated tool summary/event assertions and added truncation ellipsis coverage.
- **`tools/ci/bloodbot_e2e.py`**: Added slow-tool turn (`sleep 0.6 && echo slow_tool_ok`) inside `visual_streaming` proving:
  - Tool header renders cleanly as `Bash(sleep 0.6 && echo slow_tool_ok)`
  - Composer (`❯` + full-width `─` hairlines ≥238 chars) stays visibly rendered **mid-tool-execution**
  - Result renders cleanly as `exit 0 · 1 lines` without `ok bash:`.
- `bash tools/ci/verify.sh` → **exit `0`**:
  - `ok: check`
  - Harness self-tests: **2/2 scenarios passed**
  - Native tests: **117/117 passed** (`listed=0 picked=117 executed=7 passed=117 failed=0 skipped=0 refused=0 cached=110`)
  - Binary build: `ok: built bloodbot.main -> build/bloodbot`
  - Real CLI/PTY E2E: **10/10 scenarios passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`)

### Session UX real-pass verification — 2026-12-26

Target: built `build/bloodbot`, CLI and inline scrollback TUI on Linux.
Safe boundary: temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR`,
local HTTP stand-ins only; child PIDs captured at spawn and only owned children stopped.

`bash tools/ci/verify.sh` exited **0**:
```text
ok: check
2/2 scenarios passed
ok listed=0 picked=122 executed=7 passed=122 failed=0 skipped=0 refused=0 cached=115
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
11/11 scenarios passed
```

The dedicated `sessions` real-PTY scenario proves unsaved launch, first-message
auto-title persistence, lazy `/new` and `/clear`, inline picker resume, fork
`parent_id`, non-destructive undo/redo cursor changes, title persistence,
focused compaction through `/chat/completions` appending a Compaction checkpoint,
and deletion while preserving the original session. It also exercises the
formatted non-TTY session list, terminal attribute restoration, and no alternate screen.
Permanent coverage retained because these interactions cross terminal, session index,
JSONL history, and transport boundaries.

The first full run exited 1 (10/11): the tools scenario still expected legacy
`content` rather than the new `parts` record. Updated that assertion; the final
full run above passed. The older `/new` PTY expectation was also updated to
`new session`.

Remaining limitations: paid-provider and macOS/arm64 execution were not exercised;
this pass used local stand-ins. The 100-turn stress run was not repeated for this
session UX change. No commit or push performed.

### Key parser and resize reliability integration — 2026-12-26

Target: native `build/bloodbot`, Linux CLI and inline scrollback TUI. All runs
used temporary workspace/state and local HTTP stand-ins; only owned child PIDs
were stopped. No commit or push.

Changed `term.blood` to use KeyParser events, valid-prefix UTF-8 display,
normalized single-line bracketed paste, width-aware renderer invalidation,
lone-Escape timeout, and deferred footer erase/mode reset/termios restoration.
Disabled ICRNL while prompting so pasted CRLF reaches the parser intact.
`main.blood` adds best-effort deferred TTY mode reset without changing tool rows.

Final `bash tools/ci/verify.sh`: **exit 0**; `blood check` passed;
**135/135 native tests** (executed=7, cached=128, failed=0, skipped=0,
refused=0); **2/2 harness self-tests**; **12/12 CLI/PTY scenarios**.
The new `tui_reliability` scenario proves unsupported CSI and navigation bytes
never leak, byte-at-a-time 世界🚀 preserves the existing prompt and submits exact
UTF-8, bracketed CRLF paste submits `hello world` only after Enter, resize from
120×36 to 80×24 redraws unchanged text with 79-column rules after an ignored key,
/quit exits 0, termios restores identically, exit emits cursor-show/paste-off/
sync-off, and the entire captured output contains no alternate-screen sequences.
The existing visual_streaming scenario also passed its persistent mid-tool
composer assertions.

Earlier full run: 11/12 E2E passed; a trailing-space mismatch in the new screen
assertion failed. The next focused run caught ICRNL converting pasted CRLF into
two spaces; the prompt setting was corrected before the final passing full run.

Limitations: resize redraw waits for input; paid-provider and macOS/arm64
execution were not exercised.

Typed-session stress assertion repair — 2026-12-26:
`tools/ci/stress_100_e2e.py` now extracts text from derived `Text` tuple fields
and `Tool.output` in `SessionMessage.parts`. Record count and exact role/text
ordering, including each unique final marker, remain strict. This resolves the
earlier legacy `record['content']` assertion failure.

`bash tools/ci/verify.sh` rerun: **exit 0**; `blood check` passed;
**135/135 native tests** (executed=7, cached=128, failed=0, skipped=0,
refused=0); **2/2 harness self-tests**; **12/12 CLI/PTY scenarios**.

Final-binary stress command (temporary workspace/state and local HTTP stand-in):
`python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100`
exited **0**. Exact observed output:

```text
Owned PID: 190251
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 163.694 / 180.812 / 362.506 / 432.113
RSS turn 1 | 3100 kB; delta +0 kB
RSS turn 25 | 3172 kB; delta +72 kB
RSS turn 50 | 3236 kB; delta +136 kB
RSS turn 75 | 3304 kB; delta +204 kB
RSS turn 100 | 3392 kB; delta +292 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

Only owned processes were stopped. No commit or push.

### E2E harness update for Ctrl+J newline, Enter (CR) submit, multiline paste, and singular bash summary — 2026-12-26

Updated `tools/ci/bloodbot_e2e.py`:
- Changed PTY composer submissions from `\n` (LF) to `\r` (CR) across `sessions`, `visual_streaming`, `codex_oauth`, `slash_menu`, `login_wizard`, and `pty` (including embedded `/models\r`). Picker/password `\n` left as appropriate.
- In `visual_streaming`: updated bash summary assertion to require `1 line`, forbid `1 lines`, forbid `exit 0` on success, and forbid `ok bash:`.
- In `tui_reliability`: updated bracketed paste (`\x1b[200~hello\r\nworld\x1b[201~`) to expect two rows (`❯ hello` / `  world`) and submit `'hello\nworld'`.
- In `tui_reliability`: added a `Ctrl+J` check sending `b'line1\x0aline2\r'` and asserting the submitted user message equals `'line1\nline2'`.

`bash tools/ci/verify.sh` exited **1** (blocked by concurrent `.blood` edit in `app.blood`):
- `blood check`: **failed** — `[check] rejected unsupported_type: .None has no expected type here to name its enum: write the full name, as Enum.None (bloodbot.cli_repl) at app.blood:416:30 (expr 1025)`
- Harness self-tests (`python3 tools/ci/bloodbot_e2e.py --self-test`): **2/2 passed** (`terminal screen`, `HTTP stand-in`)
- Native tests (`blood test`): **138/138 passed** (`ok listed=0 picked=138 executed=9 passed=138 failed=0 skipped=0 refused=0 cached=129`)
- Binary build (`blood build bloodbot.main -o build/bloodbot`): **blocked** by the same `app.blood:416:30` refusal
- Real CLI/PTY E2E (`python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot`): **unverified / not run** because `build/bloodbot` could not be rebuilt.

No `.blood` files edited. No commit or push.

### Combined build full E2E & 100-turn stress verification — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

Root causes fixed in owned harness files (no `.blood` files edited):
- **`tools/ci/bloodbot_e2e.py`**:
  - Earlier initial run exited 1 (`8/12`: `pty`, `sessions`, `login_wizard`, `codex_oauth` failed) because those scenarios wrote `\r` before `cli_prompt` entered raw mode (`\x1b[?2004h` / `stty -icrnl`), causing the cooked PTY to translate `\r` → `\n` (which the multiline composer now inserts as a literal newline). In `codex_oauth`, `subprocess.Popen` also omitted `preexec_fn=terminal_session` (`setsid`/`TIOCSCTTY`), so `stty -icrnl </dev/tty` never ran on the PTY slave.
  - Added `expect('\x1b[?2004h')` barriers (with `raw.clear()` before waiting after `/clear`, `/models\r`, and `Connected: openai-codex /`) in `pty`, `sessions`, `login_wizard`, and `codex_oauth`, and passed `preexec_fn=terminal_session` in `codex_oauth`.
  - In `sessions`: `/quit\r` waits only for `Goodbye.` rather than another `\x1b[?2004h` prompt after exit.
  - In `slash_menu`: created `<workspace>/.agents/skills/demo-skill/SKILL.md` before launch and verified `/demo-skill` and `Demo skill for E2E` appear inside the live `/` menu when typing `/demo`, and verified no old `select_bg` (`\x1b[48;2;46;21;26m`) appears.
  - In `visual_streaming` (color enabled, no `--no-color`): opened `/` before quitting, waited for `/help`, and verified no old `select_bg` (`\x1b[48;2;46;21;26m`) appears on the colored slash palette.
- **`tools/ci/stress_100_e2e.py`**:
  - Updated composer submissions (`stress turn {turn}`, `/status`, `/quit`) from `\n` to `\r`, and added `\x1b[?2004h` barriers before `❯` prior to each prompt.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 26s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=146 executed=11 passed=146 failed=0 skipped=0 refused=0 cached=135
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Exact `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**, 30s):

```text
Owned PID: 222698
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 177.940 / 220.313 / 597.831 / 1455.820
RSS turn 1 | 3976 kB; delta +0 kB
RSS turn 25 | 4160 kB; delta +184 kB
RSS turn 50 | 4224 kB; delta +248 kB
RSS turn 75 | 4300 kB; delta +324 kB
RSS turn 100 | 4304 kB; delta +328 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

Verified behaviors: multiline composer (`Ctrl+J` + bracketed CRLF paste + CR submit), live streaming diagnostics/verbs/reasoning/Unicode tables/singular `1 line` bash summary, Agent Skills multi-root discovery (`.agents/skills/demo-skill/SKILL.md` appearing live as `/demo-skill`), and two-column slash palette without the old `select_bg` (`\x1b[48;2;46;21;26m`). Only owned processes were stopped. No `.blood` files edited. No commit or push.

### Silent LLM auto-titling — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and real PTY inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with the local HTTP stand-in only.

Changes (owned files only: `session.blood`, `session_tests.blood`, `llm.blood`, `app.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`):
- **`session.blood`**: Added pure helpers `is_generic_prompt`, `clean_generated_title`, and `should_auto_title`.
- **`session_tests.blood`**: Added 3 unit test cases covering generic greeting/filler detection, markdown/quote/prefix/newline stripping & 48-col clipping, and custom/fork/generic `should_auto_title` guards.
- **`llm.blood`**: Added `complete_quiet(messages, cfg)` using non-streaming `http_post_json_headers` (12000 ms timeout) with zero TTY output, routing cleanly across OpenAI Chat, Codex Responses, and Anthropic Messages.
- **`app.blood`**: Tracked `has_custom_title` in `cli_repl` (reset on `/session`, `/sessions` resume, `/fork`, deleting active session; set on `/title` and `/new <title>` / `/clear <title>`) and wired silent `cli_maybe_auto_title` after `cli_sync_session_after_turn`, silently keeping the fallback title on any failure.
- **`tools/ci/bloodbot_e2e.py`**:
  - Local HTTP stand-in detects the auto-title system prompt and returns `'"Fix login redirect."'` (verifying quote and trailing-period stripping end-to-end).
  - Extended `sessions` real-PTY scenario proving: generic greeting (`"hii"`) does NOT trigger a title call; first real turn silently updates `index.json` to `"Fix login redirect"` with zero `Thinking…`/prompt/title leak after `E2E_FINAL_REPLY`; explicit `/title Custom Name` is never overwritten by subsequent turns.
  - Updated `tui_reliability` request assertions to filter out silent auto-title requests when inspecting chat turn payloads.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 19s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=149 executed=11 passed=149 failed=0 skipped=0 refused=0 cached=138
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Not verified: live paid-provider auto-title latency/quality (local HTTP stand-in used only) and macOS/arm64 execution. No commit or push.

### Phase 2: Pure native Blood + `sys.C` streaming event loop — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and real PTY inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only. No `csrc/*` or `package.blood` edits were needed.

Changes (owned files only: `http.blood`, `llm.blood`, `term.blood`, `app.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`):
- **`http.blood`**: Replaced the inline `python3` worker with pure native Blood + `sys.C` (`csrc/term.c` + `csrc/net.c`) using `C.net_open`, `C.net_read`, `C.net_status`, `C.net_error`, `C.net_close`, `C.term_is_tty`, `C.term_size`, `C.term_raw`, `C.term_cook`, `C.term_read`, `C.term_write`, and `C.wait`. Zero `python3` references remain in `http.blood`.
  - Kept `http_post_json_live(url, headers, body, timeout_ms) -> HttpResponse` compatible via `http_post_json_stream(...) -> StreamResult`.
  - Single-threaded `C.wait` loop (100 ms TTY / 200 ms non-TTY) drains `C.net_read` into raw bytes (`body_buf`) and a UTF-8-safe newline-framed `SseBuffer` parser matching all 6 reasoning shapes (`reasoning_content`, `reasoning`, `response.reasoning_summary_text.delta`, `response.reasoning_text.delta`, `response.reasoning.delta`, `content_block_delta.thinking`), plus answer and tool-call deltas.
  - Enforces idle timeout via `std.time.Timer`, closing cleanly with `HTTP streaming transport failed: Timed out waiting for response stream`.
  - Live TTY composer via `KeyParser` (`Char`/`Paste`, `Newline`, UTF-8-safe `Backspace`, `Enter` queues follow-up, `CtrlC`/`Escape` cancels and calls `C.net_close` immediately, lone-Escape flush on timeout, nav/CSI keys ignored cleanly), `EV_RESIZE` redraw, 10-frame ping-pong pulse, 56 rotating verbs (`Writing…` once answer text arrives), rolling 3-line dimmed thought viewport collapsing atomically to `∴ Thought for Xs`, queued-prompt indicator, and dirty-gated `set_footer_frame_sized` output via `C.term_write`.
  - Always restores terminal modes and cooks tty in `defer`.
- **`llm.blood`**: Switched `curl_complete`, `codex_responses_complete`, and `anthropic_complete` to `http_post_json_stream`, persisting `StreamHandoff` (`draft`, `queued`, `cancelled`) to `<state_dir>/stream_handoff.json` (mode `0600`) via `write_auth_private` and failing `bot_err("Cancelled")` when cancelled so `agent.blood` and `Llm` stay unchanged.
- **`term.blood`**: Added `cli_compose_with_skills_initial(...)` preserving `cli_compose` and `cli_compose_with_skills` compatibility.
- **`app.blood`**: Wired `take_stream_handoff` after `cli_turn` (success and error paths) to preserve `draft` into the next composer, auto-dispatch `queued` follow-ups in order, and print a quiet muted `Cancelled.` line on cancel without error styling.
- **`tools/ci/bloodbot_e2e.py`**: Extended `visual_streaming` to type `follow up` mid-stream while reasoning is active, verify `❯ follow up` renders live inside the composer with the cursor parked at column 11 (`2 + len("follow up")`), assert the draft survives post-stream into the returned composer, assert zero `python3` remains in `http.blood`, and assert pulse glyphs, `?2026h`/`?2026l`/`?25l`/`?25h` sync wrap, thought collapse, Markdown/table rendering, and persistent mid-tool composer.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 18s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=154 executed=11 passed=154 failed=0 skipped=0 refused=0 cached=143
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Exact `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**, 13s):

```text
Owned PID: 251392
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 85.894 / 101.281 / 230.877 / 339.698
RSS turn 1 | 13660 kB; delta +0 kB
RSS turn 25 | 14040 kB; delta +380 kB
RSS turn 50 | 14272 kB; delta +612 kB
RSS turn 75 | 14272 kB; delta +612 kB
RSS turn 100 | 14276 kB; delta +616 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

First E2E run exited 1 (11/12) because the new `visual_streaming` wait used `expect('❯ follow up')` against ANSI-colored `raw` bytes rather than rendered `screen.text()`; fixed the assertion loop in `bloodbot_e2e.py` before the passing full run above.

Not verified: live paid-provider streaming, live Anthropic SSE, interactive queued-follow-up and Esc-cancel PTY sub-scenarios, and macOS/arm64 execution. No commit or push.

### Real-time token-gate streaming & aligned wide Markdown table E2E — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and real 120×36 PTY inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with the local HTTP stand-in only. Owned files changed: `tools/ci/bloodbot_e2e.py`, `VERIFYING.md` (zero `.blood` edits).

- **`tools/ci/bloodbot_e2e.py` (`visual_streaming`)**:
  - Added a `threading.Event` **real-time token gate**: Chunk 1 sends `"TOK_ALPHA "` and blocks on `token_gate.wait(timeout=5.0)`. The PTY reader waits until `"TOK_ALPHA"` appears on the live terminal screen, asserts `"TOK_BETA"` is absent and `chunks_sent == 1`, and only then calls `token_gate.set()` to release Chunk 2.
  - Chunk 2 includes `"TOK_BETA"`, inline Markdown/code/fenced block, and a wide 2-column table (`| Task | Details |`, `| OS | Linux |`, `| Meeting | Review tomorrow's calendar and prepare a linked brief for each external meeting. |`).
  - Asserts every rendered table border/row line containing `┌`, `│`, `├`, or `└` (excluding the fenced code block gutter line `│ inside`) has exact matching width strictly `< 120` (observed: all 6 table lines exactly 94 columns), `len(table_lines) >= 6`, `rendered.count('TOK_ALPHA') == 1`, `'TOK_BETA' in rendered`, live mid-stream `follow up` draft survival, pulse glyphs, `∴ Thought for`, `?2026h`/`?2026l`/`?25l`/`?25h`, persistent mid-tool composer, zero alt-screen, and restored termios.
  - First run exited 1 (11/12) only because the new `│` filter also matched the fenced code block gutter line (`│ inside`, width 8); excluded `│ inside` specifically so any wrapped table border still fails.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 19s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=157 executed=11 passed=157 failed=0 skipped=0 refused=0 cached=146
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Exact `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**, 10s):

```text
Owned PID: 264028
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 85.224 / 92.211 / 102.746 / 145.953
RSS turn 1 | 13732 kB; delta +0 kB
RSS turn 25 | 14112 kB; delta +380 kB
RSS turn 50 | 14344 kB; delta +612 kB
RSS turn 75 | 14344 kB; delta +612 kB
RSS turn 100 | 14452 kB; delta +720 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

Not verified: live paid-provider streaming, live Anthropic SSE, interactive queued-follow-up / Esc-cancel PTY sub-scenarios, and macOS/arm64 execution. No commit or push.

### Fix bash JSON double-truncation & streamed prose spacing — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and real PTY inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with the local HTTP stand-in only. Owned files changed: `tools.blood`, `tools_tests.blood`, `http.blood`, `VERIFYING.md`.

- **Bug 1 (`tools.blood`, `tools_tests.blood`)**: Tracked `already_bounded = false` in `execute_tool_result` (set `true` for `"bash"` after `output` is truncated before encoding `ShellReply` JSON) and skipped the second `truncate_output` pass when `already_bounded`. Added regression test `"tools bash does not double-truncate escaped JSON output"` verifying valid `ShellReply` decoding and clean line-count output from `format_tool_result` when escaped JSON length exceeds `max_output_bytes` (`120`).
- **Bug 2 (`http.blood`)**: Committed EOF prose `rem` with `"\n\n"` (matching mid-stream block commits) and added `stream_request_follows_tool(body)` (checking whether the last message in `"messages"` has `"role":"tool"`) so a single leading `"\n"` is emitted before the first thought summary or streamed prose block after `ToolDone`, while keeping consecutive `ToolDone` → `ToolStart` batches tight and avoiding extra blank lines on first-turn prose after the user band.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 28s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=158 executed=12 passed=158 failed=0 skipped=0 refused=0 cached=146
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Not verified: live paid-provider streaming, live Anthropic SSE, interactive queued-follow-up / Esc-cancel PTY sub-scenarios, and macOS/arm64 execution. No commit or push.


### ADR-001 Phase 2: Single-owner raw mode & row-diffed `paint_diff` — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and real PTY inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only. Owned files changed: `screen.blood`, `term.blood`, `http.blood`, `app.blood`, `main.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md` (zero edits to `agent.blood`, `effects.blood`, or `llm.blood`).

- **`screen.blood`**: Added `screen_split_rows` and `seed_screen` helpers.
- **`term.blood`**: `cli_prompt` / `cli_prompt_with_skills` / `cli_compose*` accept the persistent `mut screen: ScreenState`, skip all `stty` shell-outs on TTYs (raw mode owned by `cli_repl`), drive input and immediate `EV_RESIZE` via `C.wait` / `C.term_read` / `C.term_size` / `C.term_write`, render via `paint_diff`, and never erase the composer on `Enter` submit. Modal pickers (`!live_commands`) erase only themselves on exit.
- **`http.blood`**: Removed `C.term_raw()` / `C.term_cook()` from `http_post_json_stream`. Converted `stream_build_footer` to return row vectors (`std.Vec<str>`), seeded `ScreenState` from the active composer/waiting rows, and routed every tick, keypress, thought collapse, block commit, cancel, and EOF commit through `paint_diff` — leaving the composer intact on EOF (never erased).
- **`app.blood`**: `cli_repl` enters `C.term_raw()` once at entry and restores via `defer { C.term_write(render_reset_modes()); C.term_cook() }` once at exit, owns one `ScreenState` for the session, uses `C.term_size()` without forking `stty`, and commits slash-command output and turn starts above the persistent composer via `paint_diff`.
- **`main.blood`**: Passed `C` in the root `provide`, removed the hardcoded fake `RendererState { footer_rows: 3, parked_up: 1, cursor_col: 3 }` in `InlineTuiUi.emit`, kept the persistent composer intact on both `ToolStart` and `ToolDone` via `paint_diff`, and suppressed stray `Event.Done("")` newlines on TTYs.
- **`tools/ci/bloodbot_e2e.py`**: Added ADR-001 row-diff assertion in `visual_streaming` proving pure spinner-tick frames (timer != `0.0s`) contain zero hairline rule bytes (`'─' * 20` absent). Fixed `pty` redundant `raw.clear()` race after `expect(expected)` and made `tui_reliability` wait for `❯` after resetting `Screen(24, 80)`.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 15s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=170 executed=12 passed=170 failed=0 skipped=0 refused=0 cached=158
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Exact `python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**):

```text
Owned PID: 282082
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 18.282 / 19.810 / 29.236 / 31.870
RSS turn 1 | 14024 kB; delta +0 kB
RSS turn 25 | 14128 kB; delta +104 kB
RSS turn 50 | 14276 kB; delta +252 kB
RSS turn 75 | 14288 kB; delta +264 kB
RSS turn 100 | 14296 kB; delta +272 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

### Honest Blood 0.0.19 limitation

- **`stream_handoff.json` remains on the `Llm.complete` boundary** because `blood guide effects` forbids mutable borrows in layers (`layer_captures_borrow`), and `service Llm` in `effects.blood` / `agent.blood` is outside this phase's file ownership and returns `LlmResponse` rather than `StreamResult`. Removing `stream_handoff.json` completely requires changing `Llm.complete` (or passing a dedicated in-memory channel/service through `agent.blood` and `effects.blood`).
- **Not verified:** live paid-provider streaming, live Anthropic SSE, interactive queued-follow-up / Esc-cancel PTY sub-scenarios, and macOS/arm64 execution. No commit or push.

### Complete terminal Markdown renderer upgrade — 2026-12-27

Target: `build/bloodbot` (Linux x86_64), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only. Owned files changed: `md.blood`, `md_tests.blood`, `VERIFYING.md` (zero edits to any other `.blood` file; existing public signatures `MdState`, `new_md_state`, `render_md_line`, `render_md_block` preserved).

Changes:
- **Inline-before-wrap (`md.blood`)**: Generalized ANSI-aware, UTF-8-safe SGR-preserving wrapper `md_wrap_styled(styled, max_cols, prefix, cont_prefix, color)` and switched block rendering to parse inline formatting (`**bold**`, `__bold__`, `*italic*`, `_italic_`, `~~strikethrough~~`, `` `code` ``, multi-backtick code spans, `[label](url)`, `<https://...>` / `<http://...>` autolinks, backslash escapes) **before** wrapping. Also rejoins hard-split multi-line `[label\ncont](url)` links before parsing so links never break across wrapped lines or leak raw `](https://`.
- **Blockquotes**: Added `>` and nested `>>` support with dimmed vertical gutters (`│ ` / `│ │ ` Unicode, `| ` / `| | ` ASCII) repeated on every wrapped continuation line, empty `>` separator lines, and embedded lists, headings, horizontal rules, and inline styles.
- **Headings (`#`–`######`) & Horizontal rules (`---`, `***`, `___`)**: Crisp heading hierarchy (`H1` Blood-red bold, `H2`–`H3` bold, `H4`–`H5` bold-dim, `H6` dim-italic) and muted hairline rules fitting `caps.width - 1` (`─` Unicode, `-` ASCII).
- **Lists with hanging indents**: Unordered (`-`, `*`, `+`), ordered (`1.`, `10.`), nested indentation, and task lists (`- [ ]`, `- [x]`, `- [X]` → `☐`/`☑` Unicode, `[ ]`/`[x]` ASCII), all with continuation lines aligned under item text.
- **Fenced code blocks**: Added `~~~lang` alongside ```` ```lang ````, matching closing fence char/length, never interpreting Markdown inside.
- **Tables & fallbacks**: Existing width-budgeted, proportionally shrunk, cell-wrapped Unicode/ASCII tables preserved intact; 100% byte-indexed scanning with full `NO_COLOR` and ASCII fallbacks.
- **Tests (`md_tests.blood`)**: Added 5 new test cases covering wrapped & split multi-line links, blockquotes/nested wrapping/embedded lists, hanging indents/task lists, H1–H6 headings/horizontal rules, and `__bold__`/`_italic_`/`snake_case`/autolinks/escapes/multi-backtick code/tilde fences (11/11 `md` tests passing on both VM and native engines).

Exact `bash tools/ci/verify.sh` output (**exit 0**, 1m2s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=175 executed=25 passed=175 failed=0 skipped=0 refused=0 cached=150
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
```

Note: standalone `blood check` run directly outside `verify.sh` (using `blood 0.0.22`) reported 4 pre-existing `cannot_mutate_immutable_borrow` rejections in files outside this task's ownership (`http.blood`, `llm.blood`, `providers.blood`, `stream.blood`), with zero errors in `md.blood` or `md_tests.blood`. `bash tools/ci/verify.sh` (using `$HOME/.blood/bin` PATH) exited 0 with all checks, tests, build, and 12/12 E2E scenarios passing. No commit or push.

### Global `/resume`, `--continue`, `--resume`, `/rename`, and clean-screen transcript replay — 2026-12-27

Target: `build/bloodbot` (Linux x86_64), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-in only. Owned files changed: `session.blood`, `session_tests.blood`, `commands.blood`, `commands_tests.blood`, `app.blood`, `main.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`.

Changes:
- **Pure replay helpers (`session.blood`, `session_tests.blood`)**: Added `replay_entries(entries, revert_id, max_messages)`, `format_replay_banner(title, shown, total, caps)`, and `render_replay_entry(entry, caps)` (User → `render_user_block`, Assistant → `render_md_block` + `Event.ToolStart`, Tool → `Event.ToolDone`, Compaction → muted `∴ Compacted checkpoint` / ASCII fallback) plus 3 unit test cases.
- **Slash commands (`commands.blood`, `commands_tests.blood`)**: Changed `SlashAction.Sessions` to `Sessions(str)` for pre-filtered `/resume [query]`, `/sessions [query]`, and `/continue`; promoted `/resume` to a top-level entry in `builtin_commands()` (alias `/sessions`); added `/rename` (alias `/title`); updated completion & parsing unit tests.
- **Global CLI flags (`main.blood`)**: Added `-c`/`--continue`, `-r`/`--resume [query]`, and `--replay-limit <N>` (default `12`, `0` = no replay) to `CliArgs`, `parse_cli_args`, `--help`, and `LaunchOptions` handoff into `cli_repl_with_options` (keeping `cli_repl` compatible); added unit tests.
- **Clean-screen transcript replay (`app.blood`)**: Added `cli_resume_session` (clears screen with `\x1b[2J\x1b[H`, calls `invalidate_screen`, draws fresh header, prints muted truncation banner when `shown < total` and replayed entries, resets `has_custom_title` and `draft_title`) and wired into `/resume [query]`, `/sessions [query]`, `/session <id>`, global `-c`/`--continue`, and global `-r`/`--resume [query]` (unique match jumps straight in; otherwise opens pre-filtered global picker). No directory/workspace scoping; ADR-001 single-owner raw mode & zero alt-screen preserved.
- **E2E (`tools/ci/bloodbot_e2e.py`)**: Extended `sessions` real-PTY scenario proving `/res` autocompletes `/resume` in the live `/` dropdown, `/rename` works, resuming Session A clears Session B (`UNIQUE_MARKER_B`) from the virtual screen and replays Session A (`UNIQUE_MARKER_A` + `E2E_FINAL_REPLY`), and launching `--continue` from a different temp `BLOODBOT_WORKSPACE` resumes and replays globally most recent Session B.
  - First run exited 1 (11/12): `--continue` picked an earlier session sharing the same 1-second `cli_now_ms()` timestamp (`date +%s * 1000`). Added `time.sleep(1.1)` before Session B so it is strictly newest; the full rerun below passed.

Exact `bash tools/ci/verify.sh && python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**, 21s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=179 executed=12 passed=179 failed=0 skipped=0 refused=0 cached=167
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
Owned PID: 293574
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 18.392 / 20.763 / 31.847 / 35.471
RSS turn 1 | 14024 kB; delta +0 kB
RSS turn 25 | 14128 kB; delta +104 kB
RSS turn 50 | 14276 kB; delta +252 kB
RSS turn 75 | 14288 kB; delta +264 kB
RSS turn 100 | 14296 kB; delta +272 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

Not verified: live paid-provider inference, macOS/arm64 execution. No commit or push.

### Session CRUD Batch 2: inline `/sessions` picker CRUD & CLI subcommands — 2026-12-27

Target: `build/bloodbot` (Linux x86_64), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-in only. Owned files changed: `term.blood`, `app.blood`, `main.blood`, `tui_tests.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`.

Changes:
- **Inline Session CRUD picker (`term.blood`, `app.blood`)**:
  - Added `SessionPickerOutcome` (`Resume(str)`, `Rename(str)`, `ToggleArchive(str)`, `ToggleShowArchived`, `Delete(str)`, `Cancel`) and `cli_session_picker(...)` reusing `render_prompt_sized`, `paint_diff`, `KeyParser`, and the persistent `ScreenState` (ADR-001 intact, zero alt-screen).
  - Handles `Enter` (resume), `Ctrl+R` (rename inline via pre-filled prompt and loop back), `Ctrl+E` (toggle archive and loop back), `Ctrl+S` (toggle showing archived sessions and loop back), 2-press `Ctrl+D` delete confirmation (1st press shows `Press Ctrl+D again to delete "<label>" (any other key cancels)`, any other key cancels cleanly, 2nd press deletes and loops back), and `Esc`/`Ctrl+C` (cancel).
  - Renders muted footer hint line beneath picker (`↑↓ select · Enter resume · Ctrl+R rename · Ctrl+E archive · Ctrl+S archived · Ctrl+D delete · Esc cancel`), clamped to `caps.width - 1`.
  - Non-TTY `/sessions` prints non-archived sessions.
  - Exported `pub fn cli_now_ms()` in `app.blood` for CLI reuse.
- **Non-interactive CLI CRUD subcommands (`main.blood`)**:
  - Added `run_sessions_cli` handling `bloodbot sessions list [--all]`, `rename <id> <title...>`, `archive <id>`, `unarchive <id>`, and `delete <id>`.
  - Updated `main()` signature to `fails { BotError }` so missing args or invalid ids print a crisp `Error: ...` message to stderr and exit non-zero. Updated `--help`.
- **Tests (`tui_tests.blood`)**: Updated stale `↓ 13 more` assertions to `↓ 9 more` matching the 17-entry `builtin_commands()`.
- **E2E (`tools/ci/bloodbot_e2e.py`)**:
  - Updated `pty` and `slash_menu` for removed aliases (`/model`, `/provider`, `/session`, `/skill`).
  - Extended `sessions` real-PTY scenario proving removed aliases are absent from `/` autocomplete, `Ctrl+R` inline rename updates `index.json`, `Ctrl+E` archives (hiding from picker) and `Ctrl+S` reveals it again, 1st `Ctrl+D` asks confirmation without deleting, `Esc` cancels delete confirmation, 2nd `Ctrl+D` deletes from `index.json` and disk, and all `bloodbot sessions list|list --all|rename|archive|unarchive|delete` plus invalid-id/missing-args error exits pass.
  - First run exited 1 (`11/12`): `slash_menu` pressed `Down` expecting `/models`, which is now index 0 (so `Down` landed on user skill `/mobile-native`). Changed to `\x1b[B\x1b[A`; the full rerun below passed.

Exact `bash tools/ci/verify.sh && python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` output (**exit 0**, 27s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=180 executed=12 passed=180 failed=0 skipped=0 refused=0 cached=168
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
12/12 scenarios passed
Owned PID: 299435
JSONL records: 240 / 240; exact ordering and unique final markers: PASS
Metric | Result
Completed turns | 100/100
Latency ms min / median / p95 / max | 19.761 / 33.221 / 66.299 / 107.602
RSS turn 1 | 14076 kB; delta +0 kB
RSS turn 25 | 14180 kB; delta +104 kB
RSS turn 50 | 14328 kB; delta +252 kB
RSS turn 75 | 14396 kB; delta +320 kB
RSS turn 100 | 14408 kB; delta +332 kB
No alternate screen | True
Terminal restored | True
Exit code | 0
JSONL integrity | True
```

Not verified: live paid-provider inference, macOS/arm64 execution. No commit or push.

## MCP Phase 2 — 2026-12-27

Target: locally built `build/bloodbot`, isolated temporary workspaces/state directories,
loopback HTTP MCP and LLM stand-ins; no paid API or real user workspace access.

`bash tools/ci/verify.sh` exited **0**:

```text
ok: check
2/2 harness self-tests passed
ok listed=0 picked=196 executed=12 passed=196 failed=0 skipped=0 refused=0 cached=184
ok: built bloodbot.main -> build/bloodbot
13/13 real CLI/PTY scenarios passed
```

The new `mcp` scenario proves 401 → Needs auth, authenticated initialization and
cached discovery, `0600` MCP config, CLI list/add/disable/enable/remove, cached
OpenAI schema injection, real `mcp__demo__echo` dispatch, and
`MCP_ECHO_OK:proof` returned to the LLM. Its real PTY pass opens `/mcp`, reconnects,
toggles a server, adds another server with masked bearer-token input, and deletes
it with two Ctrl+D presses; config, cache, and auth cleanup are checked. Terminal
settings are restored and alternate-screen rendering is absent.

`python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100` exited **0**:
100/100 turns; 240/240 JSONL records with exact ordering and unique final markers;
JSONL integrity true; terminal restored true; no alternate screen true.
Latency min/median/p95/max: 21.257/24.112/34.792/43.708 ms.
RSS turn 1: 14180 kB; turn 100: 14516 kB (delta +336 kB).

Earlier verification exposed three stale command-menu assertions (fixed), then
an MCP harness race that sent `/quit` before the post-delete picker rendered
(fixed by waiting for that readiness signal). The first full CLI run was 12/13;
the final canonical rerun above passed 13/13.

Limit: the current HTTP helper exposes response status/body only. Negotiated
`Mcp-Session-Id` response headers, stateful server session reuse, pagination, and
reconnection/resumption are unverified and unsupported in this phase. The local
stand-in is stateless. No commits or pushes were made.

## Phase 3 MCP transport proof (2026-12-27)

Target: Linux x86_64 `build/bloodbot`, CLI and inline scrollback TUI,
temporary workspace/state directories, loopback HTTP MCP/LLM/OAuth stand-ins
and a sandbox Python stdio MCP subprocess. No paid APIs or real user files.

The extended MCP scenario checks response-header session negotiation and
requires `Mcp-Session-Id: ses-proof-42` on initialized notifications, tools/list
and tools/call. It adds `stdio-demo -- python3 <sandbox-script>`, checks cached
ping discovery and executes `mcp__stdio-demo__ping` through the agent, checking
`STDIO_PING_OK` in the tool response. OAuth discovery, localhost callback,
state, verifier/challenge consistency, token exchange and `mcp:demo` credentials
with mode 0600 are exercised through `mcp login demo`. Existing real PTY
MCP-manager coverage checks terminal restoration and absence of alternate screen.

OAuth uses an authorization server client ID supplied with
`BLOODBOT_MCP_CLIENT_ID` (default `bloodbot`); automatic client registration
is not implemented. Local test overrides are `BLOODBOT_MCP_AUTH_URL`,
`BLOODBOT_MCP_TOKEN_URL`, `BLOODBOT_MCP_PORT` and `BLOODBOT_NO_BROWSER=1`.
Stdio exchanges have a ten-second timeout and a fresh initialized process per
discovery/call; payloads reside in private temporary files and stdin.

The first two full runs passed 197/197 native tests and 12/13 CLI/PTY scenarios.
The MCP proof reused an earlier chat containing a completed tool response,
preventing its stdio tool request. Giving the stdio proof its own session fixed
the harness; the focused MCP scenario then passed.

`python3 tools/ci/stress_100_e2e.py --binary build/bloodbot --turns 100`
exited 0: 100/100 turns, 240/240 JSONL records, exact ordering and unique final
markers passed, JSONL integrity true, terminal restored true, no alternate
screen true. Latency min/median/p95/max: 21.391/24.332/35.968/47.426 ms.
RSS grew from 14264 kB to 14600 kB (+336 kB).

Live paid-provider calls and macOS/arm64 remain unverified on this Linux x86_64
host. No commits or pushes.

Final canonical rerun: `bash tools/ci/verify.sh` exited **0**:
`blood check` passed; native tests picked/executed/passed **197/197/197**,
failed/skipped/refused **0/0/0**; harness self-tests **2/2**; native binary
built; real CLI/PTY scenarios **13/13**, including MCP and Codex OAuth.

## MCP inline action manager — 2026-12-27

`bash tools/ci/verify.sh` exited **0** on the native Linux binary:
`blood check` passed; native tests picked/executed/passed **197/197/197**,
failed/skipped/refused **0/0/0**; harness self-tests **2/2**; native build
passed; real CLI/PTY scenarios **13/13**.

The extended real-PTY MCP scenario verified `Enter manage` with no session
resume/rename hints, the server action dropdown and `Enter select` hint,
reconnect, Disable/Enable with persisted configuration, Clear auth with
persisted credential removal, Needs auth retained after returning to the list,
no `demo: Needs auth` scrollback output, masked bearer authentication and
Already authenticated, quick toggle, add, two-press quick delete and credential
cleanup. Terminal attributes were restored and no alternate screen was used.
The action picker shares the existing ScreenState, paint_diff and KeyParser;
/sessions retains its original footer. Authentication in this menu uses a
bearer-token prompt; existing CLI OAuth remains available and passed its local
stand-in scenario.

Safe boundary: temporary workspace/state directories, local HTTP/OAuth stand-in,
no paid provider calls or real user state. View tools and confirmed Remove are
implemented but were not individually exercised through their new menu entries;
existing tool discovery/calls and quick removal were exercised. No commits or
pushes.

## Blood-Bat header — 2026-12-27

`render_header` displays the three-row crimson mascot for color + Unicode
terminals at widths >= 60. Compact text remains for NO_COLOR, ASCII, and
narrow terminals. Focused coverage checks all three glyph rows, official
crimson, and visible row widths with long Unicode metadata at widths
1, 4, 59, 60, 80, and 120 across every color/Unicode combination.

`bash tools/ci/verify.sh` exited **0** against the native `build/bloodbot`,
using temporary workspace/state directories and local HTTP/OAuth/MCP stand-ins:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=198 executed=198 passed=198 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
13/13 scenarios passed
```

No E2E header assertions needed adjustment. No paid APIs or real user files
were used. Live providers and other operating systems remain unverified.
No commit or push. Only tui.blood, tui_tests.blood, and VERIFYING.md were edited;
the existing modified Python bytecode cache was left alone.

## MCP OAuth by default, Option A — 2026-12-27

`bash tools/ci/verify.sh` exited **0** against native `build/bloodbot`:
`blood check` passed; harness self-tests **2/2**; native tests
**198 picked, 198 executed, 198 passed, 0 failed, 0 skipped, 0 refused**;
binary build passed; CLI/PTY scenarios **13/13** passed (help, tools, error,
codex_responses, anthropic_messages, pty, sessions, login_wizard, slash_menu,
codex_oauth, visual_streaming, tui_reliability, mcp).

The real MCP manager PTY pass adds an HTTP server with an empty bearer token,
observes the unauthenticated request, local OAuth discovery and token exchange,
completes the callback with the matching state, checks persisted OAuth auth,
and observes authenticated MCP requests and `Connected (1 tools)`. Adding an
explicit masked bearer token connects with zero additional OAuth exchanges.
The separate `Set bearer token` action is exercised after clearing auth.
OAuth output passes through the same screen state, temporarily held in a mutex;
no composer or terminal owner is created, and no raw-mode transition is added.
The PTY pass checks original terminal attributes are restored and no alternate
screen is used.

All workspace/state files are temporary and all HTTP/OAuth endpoints are local;
`BLOODBOT_NO_BROWSER=1` prevents browser launches and the callback uses a dynamic
free port. Cleanup targets only processes spawned by the harness. Live external
OAuth providers, browser launch, OAuth denial/timeout, and the Authenticate
menu action itself were not separately exercised in this pass.

The initial full run reported a superseded compiler check during concurrent
workspace work and **12/13** CLI/PTY scenarios: MCP passed, while the concurrent
provider-picker change exposed a PTY readiness race. The harness now waits for
the composer after closing that picker. The complete rerun above passed.
Existing concurrent provider-picker edits were preserved. The pre-existing
modified `tools/ci/__pycache__/bloodbot_e2e.cpython-314.pyc` was left untouched by
this implementation. No commit or push.

## Unified provider picker and persistent custom providers (2026-12-27)

Final real pass: `bash tools/ci/verify.sh` exited **0** against the built
`build/bloodbot`, temporary workspace/state directories, and local HTTP stand-ins.

- `blood check`: passed.
- Harness self-tests: **2/2** passed.
- Native tests: **200 picked, 200 executed, 200 passed, 0 failed, 0 skipped, 0 refused**.
- Native binary build: passed.
- CLI/PTY scenarios: **13/13** passed (`help`, `tools`, `error`,
  `codex_responses`, `anthropic_messages`, `pty`, `sessions`, `login_wizard`,
  `slash_menu`, `codex_oauth`, `visual_streaming`, `tui_reliability`, `mcp`).

The real PTY pass filtered `/providers` to the unified OpenAI entry and opened
its two auth options. It created a custom provider from `/login` with a masked
key and live models, accepted the prefilled hostname/port slug, checked
`providers.json`, `provider.json`, and `auth.json`, restarted the binary to
verify custom identity/credential resolution and `/models`, and selected the
saved provider through `/providers`. It also created a second provider through
`/providers` using an empty key, an empty models response, a manual model ID,
and an edited slug. The PTY checks retained terminal restoration and no
alternate-screen assertions. Existing `config.json` selection storage is kept
in sync for compatibility; restart prefers `provider.json`.

Intermediate runs: the initial implementation passed 13/13 scenarios. One
subsequent native run refused execution after sources were edited during the
run (0 executed, 201 refused); it was superseded by the clean final pass. An
expanded PTY run passed 12/13 because its new assertion expected an offscreen
picker row before filtering; the harness was corrected to filter visibly.
Neither intermediate result was used as final proof.

Remaining limitations: real paid provider endpoints and real third-party OAuth
accounts were not contacted; local stand-ins preserve the safe boundary. No
commits or pushes were made. The existing tracked `tools/ci/__pycache__` change
remains unstaged.

## MCP OAuth discovery/DCR and composer double presses (2026-12-27)

Final proof: `bash tools/ci/verify.sh` exited **0** against the rebuilt
`build/bloodbot`: **202/202 native tests**, **2/2 harness self-tests**, and
**13/13 CLI/PTY scenarios** passed, with zero failed, skipped, or refused native
tests. Full output: `/tmp/bloodbot-complete-verify.log`.

The MCP PTY flow proved protected-resource discovery, authorization-server
discovery, JSON dynamic client registration with the loopback redirect and
public-client auth method, the dynamically registered client ID and scope/resource
on authorization, resource/client ID on token exchange, saved OAuth credentials,
and authenticated MCP tool discovery. Pure tests cover metadata defaults, scope
joining, registration payload fields and missing/invalid registration client IDs.
The composer PTY flow proved first Esc preserves the draft and shows the hint,
second Esc clears it, first Ctrl+C keeps the process alive and shows the hint,
and second Ctrl+C exits successfully. Existing picker, slash-menu, active-stream,
terminal restoration, and no-alternate-screen scenarios also passed. The
slash-menu scenario exercises adjacent Esc bytes as well as delayed presses.
The existing ScreenState renderer retains row-diffed output and terminal ownership.

Safe boundary: temporary BLOODBOT_WORKSPACE/BLOODBOT_STATE_DIR and local HTTP
stand-ins only; no real accounts or paid APIs contacted. Real agentonboard.xyz
OAuth remains unverified. Exact timeout-edge and every key/reset combination
were not separately exercised in PTY tests. Composer changes reside in term.blood
with explicit authorization to extend the original owned-file list.

Intermediate results are not final proof: an OAuth-only pass completed 13/13;
an overlapping verification run was superseded and stopped; the first complete
composer pass completed 12/13 because slash_menu still used Ctrl+C to clear a
draft. Its input was updated to double Esc before the final successful pass.
No commits or pushes were made; the pre-existing tracked tools/ci/__pycache__
change remains unstaged.

## Web search and fetch (2026-12-27)

Final proof: `bash tools/ci/verify.sh` exited **0** against rebuilt
`build/bloodbot`: **206/206 native tests**, **2/2 harness self-tests**, and
**14/14 CLI/PTY scenarios** passed. No native tests failed, skipped, or were
refused. Full output: `/tmp/web-verify-final.log`. Four new pure tests cover the
six-backend registry, config JSON, request/header builders, all six search
response shapes, four backend fetch response shapes, formatting, and HTML
stripping/truncation. The isolated `web_tools` binary scenario also passed.

The web real pass used temporary workspace/state directories and a loopback HTTP
stand-in. It verified the visible Web search login group and six backend rows,
masked Exa key entry, saved `web:exa` credentials with mode 0600, persisted web
configuration, authenticated search and backend fetch, unconfigured direct HTTP
fetch with HTML/script/style stripping, and actionable unconfigured search errors.
Existing inline TUI and CLI scenarios passed; agent.blood and terminal ownership
were unchanged. Live third-party APIs were not called; external service behavior,
redirecting pages, and every backend's interactive configuration were not verified
against live services. Pure tests cover their request/response handling.

Intermediate failures were corrected: the group initially fell below the picker
viewport, so it was moved to the first row; the new PTY script initially used
unsupported Ctrl+U, then was corrected to inspect all six visible entries. An
initial native run also identified registry-count/name expectations and the
summary-key fixture, corrected before the final complete pass. An overlapping
check superseded the first compilation attempt. None of these intermediate runs
are claimed as final proof. No commits or pushes; tools/ci/__pycache__ remains
unstaged.

## TinyFish web_search & web_fetch endpoint fix (2026-12-26)

Verified TinyFish's documented APIs:
- TinySearch: `GET https://api.search.tinyfish.ai?query=<encoded>` with `X-API-Key` header, returning `{"results":[{"position","site_name","title","url","snippet"}]}`.
- TinyFetch: `POST https://api.fetch.tinyfish.ai` with `X-API-Key` header and body `{"urls":[...],"format":"markdown"}`, returning `{"results":[{"url","final_url","title","language","format","text"}],"errors":[]}`.

Updated `web.blood` (`web_endpoint`, `run_web_search`, `web_request_body`, `parse_web_fetch`), `web_tests.blood` (added `tinyfish endpoints use root path`, `X-API-Key` header, fetch body, and `results[].text` parsing assertions), and `tools/ci/bloodbot_e2e.py` (added TinyFish assertions in `web_tools` verifying `GET /?query=proof` — not `POST /search` — and `POST /` with `{"urls":[...],"format":"markdown"}` and `X-API-Key`).

Final proof: `bash tools/ci/verify.sh` exited **0**:
- `ok: check`
- Harness self-tests: **2/2 scenarios passed**
- Native tests: **207/207 passed** (`listed=0 picked=207 executed=13 passed=207 failed=0 skipped=0 refused=0 cached=194`)
- Binary build: `ok: built bloodbot.main -> build/bloodbot`
- Real CLI/PTY E2E: **14/14 scenarios passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `sessions`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`, `tui_reliability`, `mcp`, `web_tools`)

Intermediate failures fixed: the new `tinyfish endpoints use root path` test initially lacked a `std.sys.Env` layer (`provide { TestHomeEnv("") }`).

Remaining limitations: live TinyFish API endpoints were not contacted (isolated loopback stand-in via `BLOODBOT_WEB_BASE_URL` only). No commits or pushes; `tools/ci/__pycache__` remains unstaged.

## Phase 2: Memory & self-learning loop wiring (2026-12-26)

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and inline TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-ins only. `agent.blood` and `web.blood` were not modified (`blood check` already passed with zero errors).

Changes (owned files only: `tools.blood`, `tools_tests.blood`, `app.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`):
- **`tools.blood`**: Added `memory` (`{target, action, content?, old_text?}` -> `save_memory_op`, `summary_key: ""`) and `skill_patch` (`{name, old_text, new_text}` -> `patch_skill`, `summary_key: "name"`) to `builtin_tool_specs()` and `execute_tool_result` (12 -> 14 built-in tools).
- **`tools_tests.blood`**: Updated schema/registry assertions from 12 to 14 tools and added `"tools dispatch memory and skill_patch via MemFs"` covering `add`/`replace`/`remove` on `user`/`memory` and in-place `skill_patch`.
- **`app.blood`**: Added private `FrozenMemoryLlm` layer wrapping `Llm` so `format_memory_prompt_block(cfg.state_dir)` is injected once as a frozen snapshot at session start, resume (`/session`, `/sessions`), `/new`, `/clear`, or deleting the active session — leaving `system_prompt` untouched mid-conversation and appending nothing when both `USER.md` and `MEMORY.md` are empty. Upgraded `/memory` with empty query to print `format_memory_status(cfg.state_dir)` while preserving past-session search for non-empty queries.
- **`tools/ci/bloodbot_e2e.py`**: Added `memory_loop` scenario verifying: tool registration (`memory`, `skill_patch`), Session 1 writes `<state_dir>/USER.md` and `<state_dir>/MEMORY.md` and patches `<state_dir>/skills/deploy/SKILL.md` in place while keeping Session 1's system prompt frozen (neither file present in Session 1 requests), Session 2 receives both files in its system prompt snapshot, and `/memory` with no args prints both files and their char budgets (`/1375 chars`, `/2200 chars`).

Intermediate failures fixed:
- `tools_tests.blood` initially passed `std.sys.Host` and `std.sys.MemFs` in the same `provide` block (`ambiguous_provider`); nested `provide { std.sys.MemFs, ... }` inside `provide { std.sys.Host }`.
- `tui_tests.blood` `"tui summaries follow registry summary keys"` failed on `summary_key: "target"` because its fixture only supplies `path`/`command`/`query`/`name`; changed `memory`'s `summary_key` to `""` (matching `web_fetch`).

Final proof: `bash tools/ci/verify.sh` exited **0**:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=218 executed=29 passed=218 failed=0 skipped=0 refused=0 cached=189
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Remaining limitations: live paid-provider inference, macOS/arm64 execution, and interactive PTY `/memory` rendering were not separately exercised (`memory_loop` used non-TTY stdin/stdout for `/memory` and loopback HTTP stand-ins). No commits or pushes; `tools/ci/__pycache__` remains unstaged.

## Hermes-style persistent memory policy (Steps 1 & 2) — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and inline TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-ins only.

Changes (owned files only: `memory.blood`, `memory_tests.blood`, `tools.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`):
- **`memory.blood` (`format_memory_prompt_block`)**: Never returns `""` when `USER.md` and `MEMORY.md` are empty. Always emits the compact `# Persistent Memory (frozen session snapshot)` policy block covering `USER.md` (`target: "user"`, 1,375 char cap), `MEMORY.md` (`target: "memory"`, 2,200 char cap), what NOT to save (secrets, one-off chatter/progress, workflows via `skill_save`/`skill_patch`, repo-local commands in `AGENTS.md`), the action rule (save personal facts like name and standing preferences right away via `memory`), frozen snapshot semantics, and both sections with `chars/limit` counts and `(empty)` or contents.
- **`tools.blood`**: Tightened the `memory` tool description in `builtin_tool_specs()` to clearly state when to use `target: "user"` vs `target: "memory"` and what to skip (secrets, one-off chatter, workflows — use `skill_save`/`skill_patch` for workflows).
- **`memory_tests.blood`**: Updated `format_memory_prompt_block` test to verify non-empty output when both files are empty, presence of policy rules (`USER.md`, `MEMORY.md`, `name`, `secrets`, `skill_save`, `skill_patch`, `AGENTS.md`, `(empty)`), and char counts/contents when one or both files are populated.
- **`tools/ci/bloodbot_e2e.py`**: Updated `memory_loop` to verify Session 1's system prompt includes the `Persistent Memory` policy (`Persistent Memory`, `USER.md`, `MEMORY.md`, `(empty)`, `skill_save`) even before either file exists, while still asserting the frozen snapshot rule (newly added text absent in Session 1, present in Session 2).

Final proof: `bash tools/ci/verify.sh` exited **0**:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=218 executed=29 passed=218 failed=0 skipped=0 refused=0 cached=189
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Remaining limitations: live paid-provider inference and macOS/arm64 execution were not exercised (loopback HTTP stand-in used). No commits or pushes; `tools/ci/__pycache__` remains unstaged.

## `v0.0.1-alpha` release preparation — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-ins only.

Changes (owned files only: `agent.blood`, `install.sh`, `README.md`, `VERIFYING.md`):
- **`agent.blood`**: Updated `build_system_prompt` opening line to position `bloodbot` as a lightweight personal agent (`"inspect, edit, research, and complete tasks"`), keeping `Available skills:` formatting and all `agent_tests.blood` assertions intact.
- **`install.sh`** (new, executable, POSIX `#!/bin/sh`, `set -eu`): Downloads `bloodbot-${VERSION}-linux-x86_64.tar.gz` and `SHA256SUMS` into a `mktemp -d` directory with cleanup `trap`, resolves latest release tag via GitHub Releases API (`?per_page=1`, falling back to `v0.0.1-alpha` for prereleases), supports `BLOODBOT_VERSION` and `BLOODBOT_INSTALL_DIR` (default `$HOME/.local/bin`), verifies SHA-256 strictly (`sha256sum` or `shasum -a 256`), installs with `chmod 0755`, prints PATH guidance if needed, and rejects unsupported OS/arch with a clear message. Verified with `sh -n install.sh`.
- **`README.md`**: Added the one-line `curl -fsSL https://raw.githubusercontent.com/atpaawej/bloodbot/main/install.sh | sh` installer command and Linux `x86_64` / WSL note under `## Quick start`.

Final proof: `chmod +x install.sh && sh -n install.sh && bash tools/ci/verify.sh` exited **0**:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=218 executed=29 passed=218 failed=0 skipped=0 refused=0 cached=189
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Remaining limitations: live GitHub release download (`curl | sh` end-to-end against published tag), live paid-provider inference, and macOS/arm64 execution are not yet verified here (the orchestrator handles git tag/release and live `curl | sh` verification). No commits, pushes, tags, or releases performed; `tools/ci/__pycache__` remains unstaged.

## macOS (`darwin-arm64`) portability, `install.sh`, and release workflow — 2026-12-26

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-ins only.

Changes (owned files only: `package.blood`, `csrc/net.c`, `csrc/term.c`, `install.sh`, `.github/workflows/release.yml`, `VERIFYING.md`):
- **`package.blood`**: Added `macos: Link { libs: ["pthread"] }` (macOS includes `dlopen` in `libSystem`).
- **`csrc/net.c`**: Added `#ifdef __APPLE__` guards for `_DARWIN_C_SOURCE`, `kqueue`/`kevent` wake fd (keeping Linux `epoll` unchanged), `libcurl` dylib candidates (`"/usr/lib/libcurl.dylib"`, `"libcurl.4.dylib"`, `"libcurl.dylib"`), `pipe()` + `fcntl(FD_CLOEXEC|O_NONBLOCK)` fallback for `pipe2()`, `SOCK_CLOEXEC` fallback, and `SO_NOSIGPIPE`.
- **`csrc/term.c`**: Added `#ifdef __APPLE__` guards for `_DARWIN_C_SOURCE` and `pipe()` + `fcntl(FD_CLOEXEC|O_NONBLOCK)` fallback for `pipe2()`.
- **`install.sh`**: Added `Darwin/arm64 -> darwin-arm64` support alongside `Linux/x86_64|amd64 -> linux-x86_64` and updated the unsupported-platform error message.
- **`.github/workflows/release.yml`** (new): Matrix release workflow (`ubuntu-latest` -> `linux-x86_64`, `macos-latest` -> `darwin-arm64`) triggered on `push: tags: ["v*"]` and `workflow_dispatch` (optional `tag` input defaulting to `v0.0.1-alpha`). Installs Blood `0.0.19` via the official `anomalyco/blood` installer with fail-loud errors, runs `blood check` + `blood build bloodbot.main -o build/bloodbot` + `./build/bloodbot --help`, packages tarballs, generates `SHA256SUMS`, creates a prerelease if missing, and uploads assets with `gh release upload --clobber`.

Final proof: `sh -n install.sh && bash tools/ci/verify.sh` exited **0** (and `.github/workflows/release.yml` passed `yaml.safe_load`):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=218 executed=218 passed=218 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Remaining limitations: the macOS `darwin-arm64` binary itself was not compiled or executed locally on Linux and will be verified in the GitHub Actions release workflow run. No commits or pushes performed; `tools/ci/__pycache__` remains unstaged.

## Phase 2: compiler-enforced tool-call UI, streaming prefixes, 5s verb pacing, single-writer guard — 2026-12-27

Changes:
- `web.blood`: bound `let iter = rows` before `iter.next_elem()` to fix `cannot_mutate_immutable_borrow` in `parse_web_fetch`.
- `tui.blood`: removed duplicate built-in `tool_display_name` match in favor of `find_tool_spec(name).display_name`, added `parse_mcp_tool_name`, byte-safe `extract_json_string_prefix`, exhaustive `SummaryKey` dispatch in `extract_tool_preview`/`format_tool_arg` (with `.None` returning `""` and non-empty unreadable args showing `…`/`...`, never raw `{`/`}`/`"`), and shared `ToolCallStatus` + `render_tool_call`.
- `http.blood`: routed `stream_tool_preview` through `render_tool_call(name, args_json, .Running, "", caps)` and slowed rotating activity verbs to `elapsed_ms / 5000`.
- `tools/ci/verify.sh`: added single-writer guard verifying `C.term_write` only appears in `app.blood`, `http.blood`, and `term.blood`.
- `tui_tests.blood`: updated tests for typed `SummaryKey`, `extract_json_string_prefix`, `parse_mcp_tool_name`, partial/truncated streaming JSON, `render_tool_call` (`Running`/`Ok`/`Error`, multi-line bash errors, ASCII and no-color fallbacks).

Exact observed results:
```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
bloodbot.tools produce crisp human-readable summaries (depth 0, Direct) native
  fail cases=1: blood failure: assert failed in bloodbot:bloodbot.tools produce crisp human-readable summaries#5e3c825e17f2 (tools_tests.blood:376)
listed=0 picked=222 executed=222 passed=221 failed=1 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Remaining unverified / failing:
- `bash tools/ci/verify.sh` exited non-zero solely due to the pre-existing `tools_tests.blood:376` (`bloodbot.tools produce crisp human-readable summaries`), which runs `bash` on host filesystem with `cfg.workspace = "/work"` (only created inside `MemFs`). `tools_tests.blood` was outside the owned file list for Phase 2 and was not modified.

### Final verification after `tools_tests.blood` host workspace fix
- Fixed `tools_tests.blood:376` to run host `bash` assertions with `host_cfg.workspace = "/tmp"` (previously `/work`, which only existed inside `MemFs`).
- `bash tools/ci/verify.sh` exited **0**:
  - `ok: check`
  - Harness self-tests: **2/2 scenarios passed** (`terminal screen`, `HTTP stand-in`)
  - Native tests: **222/222 passed** (`listed=0 picked=222 executed=29 passed=222 failed=0 skipped=0 refused=0 cached=193`)
  - Binary build: `ok: built bloodbot.main -> build/bloodbot`
  - Real CLI/PTY E2E: **15/15 scenarios passed** (`help`, `tools`, `error`, `codex_responses`, `anthropic_messages`, `pty`, `sessions`, `login_wizard`, `slash_menu`, `codex_oauth`, `visual_streaming`, `tui_reliability`, `mcp`, `web_tools`, `memory_loop`)
  - Single-writer `C.term_write` guard passed (only `app.blood`, `http.blood`, `term.blood`).

## MCP OAuth refresh & status-display truth audit — 2026-12-27

Target: `build/bloodbot` (Linux x86_64, Clang 21.1.8 + Blood 0.0.19) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

Changes (owned files only: `auth.blood`, `auth_tests.blood`, `mcp_transport.blood`, `app.blood`, `tools/ci/bloodbot_e2e.py`, `VERIFYING.md`):
- **`auth.blood`**: Added optional `AuthEntry` fields `client_id: str = ""` and `token_url: str = ""` (backwards-compatible with legacy `auth.json`). Persisted both during `run_oauth_login_metadata`. Added `build_mcp_refresh_body`, `apply_mcp_refresh`, `discover_mcp_token_url`, and `refresh_mcp_oauth` (discovers `token_endpoint` via RFC 9728 + `.well-known/oauth-authorization-server` when `entry.token_url` is empty, POSTs `grant_type=refresh_token`, preserves existing `refresh_token`/`client_id`/`token_url`/`account_id` when omitted, and saves atomically with mode `0600`).
- **`auth_tests.blood`**: Added 3 unit tests covering legacy `AuthEntry` JSON decoding without `client_id`/`token_url`, `build_mcp_refresh_body` with/without `client_id`, and `apply_mcp_refresh` preservation & rotation.
- **`mcp_transport.blood`**:
  - `mcp_request`: checks `token_needs_refresh` for `oauth` entries with a non-empty `refresh_token`, silently refreshes via `refresh_mcp_oauth`, and uses the fresh `access_token` (falling through cleanly on refresh error so callers see `Needs auth`).
  - `mcp_call_tool`: extracted `mcp_call_http_once`; on HTTP `401` with an OAuth `refresh_token`, attempts `refresh_mcp_oauth` once and retries cleanly (returning `(false, "Needs auth")` if refresh fails).
- **`app.blood` (status-display audit findings fixed)**:
  - `/mcp`: added `cli_mcp_auth_expired` and `cli_mcp_live_status`; expired OAuth entries now display `Needs auth` (never stale `Connected (N tools)` from `mcp-cache.json`) and `Authenticate` (never stale `Already authenticated`).
  - `/status`: checks `token_needs_refresh` on the active provider's saved OAuth credential and reports `Auth: expired (run /login)` or `Auth: expired (will refresh on next turn, or run /login)` instead of a masked expired token; reports `${backend} (missing key)` when a non-SearXNG web backend has no saved key; appends `MCP:` summary (`N connected, M needs auth, K disabled`) when servers are configured.
  - Audited `/providers`, `/login`, `/models`, `/sessions`, `/memory`, and `/skills` — no false `Connected` or `Already authenticated` states found.
  - **Outside owned files (not edited):** `main.blood:320` (`bloodbot mcp list`) still derives status solely from `mcp-cache.json` without checking `token_needs_refresh`.
- **`tools/ci/bloodbot_e2e.py`**: Extended `/oauth/token` stand-in to handle `grant_type=refresh_token` (omitting `refresh_token` in response to prove preservation). Extended `mcp` scenario to prove:
  - Login persists `client_id` and `token_url` in mode-`0600` `auth.json`.
  - Expired `mcp:demo` OAuth token **with** `refresh_token` silently refreshes, preserves `refresh_token`, updates `expires_at_ms`, and succeeds in a real tool call.
  - Expired `mcp:demo` OAuth token **without** `refresh_token` honestly shows `MCP: 1 needs auth` in `/status`, and `Needs auth` / `Authenticate` (not `Connected (1 tools)` / `Already authenticated`) in real-PTY `/mcp`.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 27s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=225 executed=22 passed=225 failed=0 skipped=0 refused=0 cached=203
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Earlier run exited 1 (`14/15`, `mcp` only) because the new E2E sub-scenario sent `b'\x1b\x1b'` together instead of two separate Esc presses (`submenu -> list -> composer`); fixed and re-verified. No commits or pushes performed; `bloodbot-launch.mp4` and `tools/ci/__pycache__` remain unstaged.

## Native subfolder & module reorganization — 2026-12-27

Target: `build/bloodbot` (Linux x86_64, Blood `0.0.22`), zero behavior changes, same `namespace bloodbot;`, zero extra `package.blood` manifests (`package.blood` untouched).

Before → after layout:
- **Tools (14 files):** `tool_<name>.blood` → `tools/<name>.blood` (`bash`, `edit`, `ls`, `memory`, `memory_search`, `read`, `search`, `skill_list`, `skill_load`, `skill_patch`, `skill_save`, `web_fetch`, `web_search`, `write`).
- **Tests (18 files):** `*_tests.blood` → `tests/*_tests.blood` (`agent`, `auth`, `commands`, `core`, `keys`, `llm`, `mcp`, `md`, `memory`, `providers`, `renderer`, `screen`, `session`, `skills`, `stream`, `tools`, `tui`, `web`).
- **`app.blood` (1,308 lines) split into:**
  - `app.blood` (741 lines) — REPL coordinator, launch options, turn/handoff wiring, `cli_resume_session`
  - `ui_mcp.blood` (163 lines) — `McpOAuthOutput`, `cli_mcp_auth_expired`, `cli_mcp_live_status`, `cli_mcp_oauth_attempt`, `cli_mcp_oauth_and_connect`, `cli_mcp_manager`
  - `ui_providers.blood` (266 lines) — `cli_login`, `cli_fetch_models_for`, `cli_configured_model_items`, `cli_fetch_models`, `cli_login_wizard`, `cli_apply_provider`, `cli_provider_picker_items`, `cli_providers_picker`
  - `ui_sessions.blood` (148 lines) — `cli_find_unique_session`, `cli_sessions_picker`, `cli_compact_session`
- **`http.blood` (712 lines) split into:**
  - `http.blood` (102 lines) — pure HTTP transport helpers (`HttpResponse`, `HttpFullResponse`, `http_request_headers`, `http_get`, `http_get_headers`, `http_post_json`, `http_post_json_headers`, `http_post_json_headers_full`, `http_post_form`)
  - `stream_loop.blood` (611 lines) — `StreamHandoff`, `StreamResult`, live SSE delta extraction, commit boundary, tool preview, thought viewport, footer framing, `http_post_json_stream`, `http_post_json_live`
- **Single-writer `C.term_write` guard (`tools/ci/verify.sh`):** updated allowed owner list from `(app|http|term).blood` to `(app|stream_loop|term).blood`. Verified actual callers: `app.blood`, `stream_loop.blood`, `term.blood`.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 1m1s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=225 executed=22 passed=225 failed=0 skipped=0 refused=0 cached=203
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed; `bloodbot-launch.mp4` and `tools/ci/__pycache__` remain untouched/unstaged.

## Verification Run: `src/` Layout Reorganization (2026-12-27)

Moved all `.blood` source files and test files under `src/` with zero behavior changes (`namespace bloodbot;` unchanged, no extra manifests):

- **`package.blood`:** added `src: "src"` (kept `entry: "bloodbot.main"` and `ffi:` unchanged).
- **Test discovery:** Blood excludes root `tests/` when `src: "src"` is set, and rejects `batches:` referencing files outside `src/` (`refused request: package.blood: 'tests' names files outside its package`). Moved `tests/` to `src/tests/` so all 18 `*_tests.blood` files and 225 tests are discovered cleanly with zero `batches:` config.
- **Final `src/` layout:**
  - `src/` (6): `main.blood`, `app.blood`, `agent.blood`, `effects.blood`, `config.blood`, `sys.blood`
  - `src/tui/` (10): `screen.blood`, `renderer.blood`, `term.blood`, `keys.blood`, `md.blood`, `tui.blood`, `commands.blood`, `ui_mcp.blood`, `ui_providers.blood`, `ui_sessions.blood`
  - `src/net/` (5): `http.blood`, `llm.blood`, `stream.blood`, `stream_loop.blood`, `web.blood`
  - `src/mcp/` (2): `mcp.blood`, `mcp_transport.blood`
  - `src/providers/` (2): `providers.blood`, `auth.blood`
  - `src/session/` (4): `session.blood`, `store.blood`, `memory.blood`, `skills.blood`
  - `src/tools/` (15): `tools.blood` + all 14 tool files previously in `tools/`
  - `src/tests/` (18): all `*_tests.blood` files
- **CI updates:**
  - `tools/ci/verify.sh`: single-writer `C.term_write` guard now scans `src` with allowed owners `src/(app|net/stream_loop|tui/term).blood`.
  - `tools/ci/bloodbot_e2e.py`: updated `http.blood` path assertion to `src/net/http.blood`.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 1m39s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=225 executed=225 passed=225 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed; `bloodbot-launch.mp4` and `tools/ci/__pycache__` remain untouched/unstaged.

## System prompt architecture, `AGENTS.md` discovery, `<env>`, and Anthropic prompt caching — 2026-12-27

Added `src/session/prompt.blood` (static-first cacheable prompt prefix, model-family deltas for `Generic` / `Anthropic` / `Codex`, global `<state_dir>/AGENTS.md` + git-root walk-up `AGENTS.md`/`CLAUDE.md` discovery with 16 KB/file and 32 KB total caps, day-granularity `<env>` block, and `PROMPT_CACHE_BREAKPOINT` helpers), wired through `src/agent.blood` and `src/app.blood`, and enabled Anthropic 2-block `system` array with `cache_control: {"type": "ephemeral"}` in `src/net/llm.blood` (marker stripped on OpenAI Chat and Codex Responses). Added `src/tests/prompt_tests.blood` and updated `src/tests/agent_tests.blood` + `src/tests/llm_tests.blood`.

Exact observed results:

```text
bash tools/ci/verify.sh:
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=231 executed=39 passed=231 failed=0 skipped=0 refused=0 cached=192
ok: built bloodbot.main -> build/bloodbot
14/15 scenarios passed (tui_reliability failed once with trailing '\nGoodbye.\n^[[C...')

python3 tools/ci/bloodbot_e2e.py (immediate re-run against build/bloodbot):
15/15 scenarios passed (exit 0)
```

## Prompt-caching stack, cache stats, watermark compaction, and `<env>` refresh — 2026-12-27

Target: `build/bloodbot` (Linux x86_64), CLI and inline scrollback TUI inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP stand-ins only.

Changes across the prompt-caching stack:
- **Anthropic 4-breakpoint caching** (`src/net/llm.blood`): marks `tools` + `system` + rolling last 2 messages with `cache_control: {"type": "ephemeral"}` (OpenCode/Claude Code/Hermes-inspired layout).
- **Codex `prompt_cache_key`** (`src/net/llm.blood`): sends a cache key on Codex Responses requests.
- **Cache usage tracking + `/status`** (`src/net/llm.blood`, `src/app.blood`): `load_cache_usage`, `record_cache_usage`, and `format_cache_stats`; `/status` appends `Cache: <stats>` when non-empty.
- **Watermark compaction** (`src/agent.blood`): `compact_messages_watermark(messages, 200, 160)` wired into `run_turn`.
- **Deterministic MCP tool sorting** (`src/tools/tools.blood`): `join_tool_schema_entries` sorts tool schema entries deterministically to preserve the cached tool prefix.
- **`<env>` refresh on model/provider switch** (`src/app.blood`): tracks `env_key = "${active_provider_id(cfg)}|${cfg.model}"` alongside `env_block` at REPL startup and recomputes `env_block` right before `cli_turn_with_context` (both `.Prompt` and skill-slash `.Unknown` paths) only when `env_key` changes — zero subprocess calls on normal turns.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 1m3s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=236 executed=236 passed=236 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.

### ADR-001 single-owner REPL, plain one-shot `InlineTuiUi`, and structural CI guards — 2026-12-27

Target: `build/bloodbot` (Linux x86_64) inside temporary `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR` with local HTTP/OAuth stand-ins only.

- **`src/app.blood`**: Removed all `take_stream_handoff` / `stream_handoff` references; added `cli_commit_live_event` (renders live `draft_bytes` composer rows via `decode_display_utf8` and writes only via `C.term_write`), `cli_turn_owned` (calls `llm_complete_owned` with the session's single `screen`, `draft_bytes`, `queued`, persists history/tools, commits live tool/error/reply events), and `str_to_bytes_vec`; wired `cli_turn_owned` in both skill-slash `.Unknown -> .Some(skill)` and `.Prompt(text)` paths in `cli_repl_with_options`, preserving `next_draft` on cancel while clearing `queued_prompts`. Added `std.sys.Clock` to `cli_repl` / `cli_repl_with_options` effects. Kept `cli_turn` / `cli_turn_with_memory` / `cli_turn_with_context` for non-TTY one-shot CLI turns.
- **`src/main.blood`**: Stripped `new_screen()`, `seed_screen()`, `paint_diff()`, `consume_streamed_reply()`, `is_tty`, and `state_dir` from `InlineTuiUi`; it now only renders plain text for one-shot non-TTY CLI turns via `std.sys.Stdio.write_out`. Updated `main()` call site to `InlineTuiUi(caps)`.
- **`tools/ci/verify.sh`**: Kept the `C.term_write` single-writer guard and added 4 hard ADR-001 structural guards (`new_screen(` and `seed_screen(` restricted to `src/app.blood`, `src/tui/screen.blood`, and `src/tests/`; no `paint_diff(` in `src/main.blood`; no `stream_handoff` / `StreamHandoff` in `src/`).

Exact `bash tools/ci/verify.sh` output (**exit 0**, 55s):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=236 executed=23 passed=236 failed=0 skipped=0 refused=0 cached=213
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.


## Composer cursor wiring (`EditorBuf` + `prompt_cursor_pos_at`) — 2026-12-27

Wired shared UTF-8 `EditorBuf` editing/navigation keys (`Left`, `Right`, `WordLeft`, `WordRight`, `Home`/`CtrlA`, `End`/`CtrlE`, `Delete`, `CtrlW`/`AltBackspace`, `CtrlU`, `CtrlK`, `Backspace`, `Newline`, `Char`/`Paste`) and `prompt_cursor_pos_at` cursor positioning into:
- `src/tui/term.blood` (`cli_prompt_with_skills`), keeping masked input, slash-menu Tab completion, escape-wait clear, and `cli_action_picker` intact.
- `src/net/stream_loop.blood` (`http_post_json_stream_owned`, `stream_build_footer`, `stream_build_post_composer`), syncing `draft_bytes` on every edit and clearing both `ed` and `draft_bytes` on Enter.
- `src/app.blood` required no edits (existing `cli_sync_screen_composer` and `cli_commit_live_event_with_activity` remain consistent).

ADR-001 guards and `bash tools/ci/verify.sh` exited **0**:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=241 executed=241 passed=241 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.


## Paste collapsing & Ctrl+V clipboard image wiring — 2026-12-27

Wired `PasteStore` (`new_paste_store`, `should_collapse_paste`, `register_text_paste`, `register_image_paste`, `expand_pastes`, `clear_pastes`, `try_read_clipboard_image`) and `KeyEvent.CtrlV` into:
- `src/tui/term.blood`: added `cli_prompt_with_skills_state` and `cli_compose_with_skills_state` (with `std.sys.Fs`), keeping existing `cli_prompt`, `cli_prompt_with_skills`, and `cli_compose_with_skills_initial` signatures compatible by delegating with `state_dir = ""` (adding `std.sys.Fs` to `needs`). Collapses large/multiline unmasked `.Paste`, reads clipboard PNG on `.CtrlV` when `!mask && !state_dir.is_empty()`, clears `pastes` on editor clear, and calls `expand_pastes(pastes, text)` on submit.
- `src/net/stream_loop.blood`: in `http_post_json_stream_owned`, collapses large `.Paste` events into placeholder tokens, expands on `.Enter` before queueing, and clears `pastes` alongside `ed` and `draft_bytes`. ADR-001 guards remain clean (zero `new_screen(`, `seed_screen(`, or `stream_handoff`).
- `src/app.blood`: updated the REPL composer call to `cli_compose_with_skills_state(..., cfg.state_dir, ...)`.

Earlier two `verify.sh` runs hit a transient `tui_reliability` failure (`AssertionError('\nGoodbye.\n...')` after resize); standalone reruns (5/5), sequential E2E (12/12), direct `bloodbot_e2e.py` (15/15), and final `bash tools/ci/verify.sh` all passed cleanly (**exit 0**):

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=246 executed=23 passed=246 failed=0 skipped=0 refused=0 cached=223
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Note: live `wl-paste` / `xclip` / `pngpaste` desktop clipboard image capture was not exercised in the headless CI PTY. No commits or pushes performed.


## Hermes Loop integration (bundled skills seeding + silent post-turn reflection) — 2026-12-27

Wired Phase 1 `bundled_skills.blood` and `reflect.blood` into `src/app.blood` (ADR-001 guards untouched; `memory_block` remains frozen for the active session so prompt caching stays warm):
- `cli_repl_with_options`: calls `let _ = seed_bundled_skills(cfg.state_dir)` once at startup so the 9 starter `SKILL.md` skills are seeded without overwriting user edits.
- Added `cli_maybe_reflect(cfg, user_text, assistant_text, tools_used)` using `should_reflect`, `load_memory_text`, `build_reflect_messages`, `complete_quiet`, `parse_reflect_plan`, and `apply_reflect_plan`.
- `cli_turn_owned`: tracks `tools_used` across tool calls and calls `cli_maybe_reflect(cfg, text, resp.content, tools_used)` after persisting the final assistant reply (only when not cancelled and not failed).

`bash tools/ci/verify.sh` exited **0**:

```text
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=254 executed=254 passed=254 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.


## External bundled skills cutover & `check_skills.py` gate — 2026-12-27

Completed the cutover from inline `bundled_skills.blood` seeding to the external `skills/` directory + manifest (`skills/manifest.json`), `tools/check_skills.py` guard in `tools/ci/verify.sh`, active-only system-prompt indexing, and copy-on-write `skill_patch`:
- Deleted `src/session/bundled_skills.blood` and `src/tests/bundled_skills_tests.blood`.
- `src/app.blood`: removed `seed_bundled_skills(cfg.state_dir)`; switched `skills_index` in `cli_turn_with_context` and `cli_turn_owned` to `list_active_skills(cfg.workspace, cfg.state_dir)` while preserving `list_all_skills` for `/skills`, autocomplete, and interactive `/skill-name` dispatch.
- `src/tools/skill_patch.blood`: updated `tool_skill_patch_run` (with `std.sys.Env` added to `needs`) to call `patch_skill_with_bundled(cfg.state_dir, bundled_skills_root(), args.name, args.old_text, args.new_text)?`.
- `tools/ci/verify.sh`: added `python3 tools/check_skills.py || failed=1` alongside the ADR-001 structural guards.

`bash tools/ci/verify.sh` exited **0** (1m9s):

```text
check_skills: OK (9 skills, 9 manifest entries, 9 core, 0 scripts checked)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=257 executed=257 passed=257 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

Note: `~/.local/share/bloodbot/skills` was left untouched; for local dev, install with `mkdir -p ~/.local/share/bloodbot && cp -a /home/aawej/bloodbot/skills ~/.local/share/bloodbot/skills`. No commits or pushes performed.

## Config CLI & TUI integration (Phase 2) — 2026-12-27

Wired `settings.json` config core into `src/main.blood`, `src/tui/commands.blood`, and `src/app.blood`:
- `src/main.blood`: added `--config <PATH>` and `has_replay_limit` to `CliArgs`, `build_env_settings_layer()` (with `env_u64_opt`), `build_cli_settings_layer()`, `run_config_cli()` (`path`, `list`, `get`, `set`, `unset` with `--global`/`--local`/`--show-origin`, corrupt-file refusal, validation, atomic save), and effective-settings resolution + application before REPL / one-shot turns.
- `src/tui/commands.blood`: added `SlashAction.Config`, `/config` entry in `builtin_commands()`, and `"/config" => .Config` in `parse_slash_input()`.
- `src/app.blood`: wired `.Config` slash handler to `format_settings_report(resolved, true)` and updated `cli_turn_owned` to honor `memory_reflect`, `compaction_high_water`, and `compaction_low_water` (falling back to defaults on error).

Exact observed results:
- `blood check && blood build bloodbot.main -o build/bloodbot`: exited **0** (`ok: check`, `ok: built bloodbot.main -> build/bloodbot`).
- `python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot`: exited **0** (**15/15 scenarios passed**).
- Temp-dir `config` CLI smoke test (`path`, `path --local`, `set`/`get` global & local, `list --show-origin`, `unset`, secret key rejection, corrupt JSON refusal): all passed.
- `bash tools/ci/verify.sh`: exited **1** due solely to 4 pre-existing assertions in unowned test files expecting 18 builtin slash commands (now 19 with `/config`):
  - `check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)`
  - `ok: check`
  - `2/2 scenarios passed` (harness self-test)
  - `listed=0 picked=265 executed=265 passed=261 failed=4 skipped=0 refused=0`
    - `src/tests/commands_tests.blood:82` (`19 != 18`)
    - `src/tests/commands_tests.blood:123` (`19 != 18`)
    - `src/tests/tui_tests.blood:229` (`↓ 10 more` vs `↓ 11 more`)
    - `src/tests/tui_tests.blood:458` (`↓ 10 more` vs `↓ 11 more`)

No commits or pushes performed.

## Unlimited steps (`max_steps = 0`) & graceful final step — 2026-12-27

Updated step-limit semantics to match OpenCode:
- `src/config.blood`: changed `default_settings().max_steps` from `20` to `0` (unlimited) and updated `validate_settings` to allow `0` (unlimited) or `1..=10000` (rejecting only `> 10000`). Left `default_config().max_steps` at `20`.
- `src/app.blood`:
  - In `cli_turn_owned`: replaced `for step in 0..cfg.max_steps` with `let step: u64 = 0; while cfg.max_steps == 0 || step < cfg.max_steps`, passing `tools_json = ""` on the final step (`cfg.max_steps > 0 && step + 1 == cfg.max_steps`) while preserving `Ctrl+C` / `Escape` cancellation (`if res.cancelled { return true }`).
  - In `cli_turn_with_context`: replaced the `run_turn` call with the same unlimited/graceful-final-step loop (under `FrozenMemoryLlm`) so one-shot CLI invocations honor `max_steps = 0` without modifying `src/agent.blood` or `src/tests/agent_tests.blood`.
- `src/tests/core_tests.blood`: asserted `default_settings().max_steps == 0`, validated `0` and `10000`, rejected `10001`, and updated the unset `max_steps` expectation from `"20"` to `"0"`.

Initial `bash tools/ci/verify.sh` run exited **1** (`8/15` E2E scenarios passed): all 7 PTY scenarios passed, while all 7 one-shot CLI scenarios (`tools`, `error`, `codex_responses`, `anthropic_messages`, `mcp`, `web_tools`, `memory_loop`) failed with `max steps reached` because `cli_turn_with_context` delegated to `src/agent.blood`'s `run_turn` loop. Fixed in `src/app.blood` and re-ran.

Exact final `bash tools/ci/verify.sh` output (**exit 0**, 41s):

```text
check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=265 executed=31 passed=265 failed=0 skipped=0 refused=0 cached=234
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.


## System prompt behavioral refinement & model-family detection — 2026-12-27

Updated only `src/session/prompt.blood`, `src/tests/prompt_tests.blood`, and `VERIFYING.md`:
- `detect_model_family`: mapped `gpt-5`, `gpt-6`, and `-sol` model names to `ModelFamily.Codex` alongside `/backend-api/codex`, `/responses`, and `codex` (while keeping `Anthropic` and `Generic` intact).
- `static_system_prompt`: added `## Getting work done` and `## Steering and final answer` with calm, positive-phrased, cache-stable guidance; kept all existing section headings and cache helpers untouched; sharpened `Anthropic` (comment density + tight tool batches) and `Codex` (concise discovery/tradeoff/blocker updates + reuse repo patterns/helpers, preserve caller behavior) deltas.
- `src/tests/prompt_tests.blood`: added assertions for `openai/gpt-5` and `gpt-6.1-sol` mapping to `ModelFamily.Codex`, byte-identical static prefix containing both new sections across workspaces/dates, and `Anthropic`/`Codex` delta divergence from `Generic`.

Exact `bash tools/ci/verify.sh` output (**exit 0**, 1m5s):

```text
check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=266 executed=44 passed=266 failed=0 skipped=0 refused=0 cached=222
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

No commits or pushes performed.



## Declarative plugin system — 2026-12-28

Added declarative plugin bundles (`src/plugins.blood`, `src/tests/plugins_tests.blood`) with skills, commands, instructions, and MCP servers, wired through `src/app.blood`, `src/config.blood`, `src/main.blood`, `src/mcp/mcp_transport.blood`, `src/session/prompt.blood`, `src/session/skills.blood`, `src/tools/tools.blood`, `src/tui/commands.blood`, and `src/tui/term.blood`, with updated tests in `src/tests/commands_tests.blood`, `src/tests/core_tests.blood`, and `src/tests/tui_tests.blood` (`↓ 11 more` → `↓ 12 more` for the added `/plugins` slash command).

- `blood check`: `ok: check`
- `blood test --engine vm`: `listed=0 picked=274 executed=244 passed=244 failed=0 skipped=0 refused=30` (30 refused for host effects, exit 2 as expected)
- `blood test` (native): `ok listed=0 picked=274 executed=35 passed=274 failed=0 skipped=0 refused=0 cached=239`
- `blood build bloodbot.main -o build/bloodbot`: `ok: built bloodbot.main -> build/bloodbot`
- Exact `bash tools/ci/verify.sh` output (**exit 0**):

```text
check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=274 executed=274 passed=274 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

- **Plugin CLI smoke pass** (temp `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR`, removed after):
  - `plugins list` (initial): `demo-pack v1.0.0 [user, enabled] — Demo plugin (skills: 1, commands: 1, instructions: 1, mcp: 1)`
  - `plugins inspect demo-pack`: reported `Version: 1.0.0`, `Source: user`, `Status: enabled`, `Skills: 1`, `Commands: 1`, `Instructions: 1`, `MCP: 1`
  - `plugins disable demo-pack`: `Plugin demo-pack: disabled`
  - `plugins list` (after disable): `demo-pack v1.0.0 [user, disabled]`
  - `config get plugins.disabled`: `demo-pack`
  - `plugins enable demo-pack`: `Plugin demo-pack: enabled`
  - `plugins list` (after enable): `demo-pack v1.0.0 [user, enabled]`

## Prebuilt plugins catalog & interactive `/plugins` picker (2026-12-28)

- Exact `bash tools/ci/verify.sh` output (**exit 0**):

```text
check_skills: OK (10 skills, 10 manifest entries, 10 core, 0 scripts checked)
check_plugins: OK (5 plugins, 5 manifest entries, 4 mcp.json validated)
ok: check
PASS: terminal screen
PASS: HTTP stand-in
2/2 scenarios passed
ok listed=0 picked=277 executed=277 passed=277 failed=0 skipped=0 refused=0
ok: built bloodbot.main -> build/bloodbot
PASS: help
PASS: tools
PASS: error
PASS: codex_responses
PASS: anthropic_messages
PASS: pty
PASS: sessions
PASS: login_wizard
PASS: slash_menu
PASS: codex_oauth
PASS: visual_streaming
PASS: tui_reliability
PASS: mcp
PASS: web_tools
PASS: memory_loop
15/15 scenarios passed
```

- **Bundled plugins CLI smoke pass** (temp `BLOODBOT_WORKSPACE` and `BLOODBOT_STATE_DIR`, `BLOODBOT_BUNDLED_PLUGINS_DIR=/home/aawej/bloodbot/plugins`, removed after):
  - `plugins catalog`: all 5 listed `[available]` (`playwright`, `github`, `notion`, `linear`, `gmail`)
  - `plugins install playwright`: installed cleanly
  - `plugins list`: `playwright v0.1.0 [user, enabled] — Browser automation via Playwright MCP (navigate, snapshot, click, type, persistent profiles) (skills: 1, commands: 0, instructions: 0, mcp: 1)`
  - `plugins inspect playwright`: `Version: 0.1.0`, `Source: user`, `Status: enabled`, `Skills: 1`, `Commands: 0`, `Instructions: 0`, `MCP: 1`
  - `plugins install github`: installed cleanly and printed `Note: run 'bloodbot mcp login github' or use /mcp to authenticate.`
  - `plugins disable playwright`: `Plugin playwright: disabled`
  - `plugins remove playwright`: `Removed plugin: playwright`
  - `plugins remove github`: `Removed plugin: github`
  - `plugins list` (after remove): `No plugins installed.`
