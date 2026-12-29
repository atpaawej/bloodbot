### What changed

- Summarize the behavioral change and why it was made.

### How you proved it works

- Exact commands run (e.g. `bash tools/ci/verify.sh`, `python3 tools/ci/tui_devtools.py --binary build/bloodbot --scenario all`):
- Verified counts (tests, E2E scenarios, guard self-tests):
- Screenshots / terminal snapshots (for any UI or TUI change):
- Unverified / blocked items (with concrete reason, or `none`):

### ADR-001 & surface checklist

- [ ] Ran `bash tools/ci/verify.sh` on the final diff
- [ ] Verified real-PTY behavior on `build/bloodbot` (safe workspace/state boundary + local HTTP stand-in)
- [ ] No ADR-001 violations (single terminal owner, row-diffed live rendering, no alt-screen escapes, no blocking `execute_tool_result(` in `cli_turn_owned`)
