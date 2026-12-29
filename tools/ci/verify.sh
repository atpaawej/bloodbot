#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/../.."
export PATH="$HOME/.blood/bin:$PATH"
vm_only=false
case "${1:-}" in --vm-only) vm_only=true;; '') ;; *) echo 'Usage: verify.sh [--vm-only]' >&2; exit 1;; esac
failed=0
# ADR-001 & structural guards (including no direct execute_tool_result( in cli_turn_owned and no alt-screen escapes in src/tui/).
python3 tools/ci/test_guards.py --check . || failed=1
python3 tools/ci/test_guards.py || failed=1
python3 tools/check_skills.py || failed=1
python3 tools/check_plugins.py || failed=1
blood check || failed=1
python3 tools/ci/bloodbot_e2e.py --self-test || failed=1
if [ -f tools/ci/tui_devtools_tests.py ]; then
    python3 tools/ci/tui_devtools_tests.py || failed=1
fi
compiler=${BLOOD_CC:-clang}
if ! command -v "$compiler" >/dev/null 2>&1; then
    blood test --engine vm || failed=1
    echo 'BLOCKED: Clang 16+ missing; native suite (including 5 Fs tests), binary build, and CLI/PTY real pass unverified.'
    if ! $vm_only; then exit 2; fi
    exit "$failed"
fi
if $vm_only; then
    blood test --engine vm || failed=1
    exit "$failed"
fi
blood test || exit 1
blood build bloodbot.main -o build/bloodbot || exit 1
python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot || exit 1
if [ -f tools/ci/tui_devtools.py ]; then
    python3 tools/ci/tui_devtools.py --binary build/bloodbot --scenario all || exit 1
fi
if command -v node >/dev/null 2>&1 && command -v npx >/dev/null 2>&1; then
    bash tools/ci/prove.sh --suite all --mode mock || exit 1
else
    echo 'SKIP: tools/ci/prove.sh skipped because node/npx are not available on PATH.'
fi
exit "$failed"
