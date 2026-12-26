# Verification Record

Before shipping any change, run `bash tools/ci/verify.sh` and record exact observed results here. A passing `blood check` or unit test is never **proof** — every affected surface must be exercised with a real pass.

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
- Not verified: live OpenAI browser approval/subscription entitlement, native Codex Responses/Anthropic transports, macOS/arm64 execution.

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
