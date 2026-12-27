#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/../.."
export PATH="$HOME/.blood/bin:$PATH"
vm_only=false
case "${1:-}" in --vm-only) vm_only=true;; '') ;; *) echo 'Usage: verify.sh [--vm-only]' >&2; exit 1;; esac
failed=0
# Single-writer guard (ADR-001): C.term_write may only appear in approved terminal-owner files.
bad_writers=$(grep -rlE 'C\.term_write' --include='*.blood' . | sed 's|^\./||' | grep -vxE '(app|stream_loop|term)\.blood' || true)
if [ -n "$bad_writers" ]; then
    echo "FAIL: unauthorized C.term_write call(s) in: $bad_writers" >&2
    failed=1
fi
blood check || failed=1
python3 tools/ci/bloodbot_e2e.py --self-test || failed=1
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
exit "$failed"
