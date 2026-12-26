# Verification Record

Before shipping any change, run `bash tools/ci/verify.sh` and record exact observed results here. A passing `blood check` or unit test is never **proof** — every affected surface must be exercised with a real pass.

## Reproduce

```sh
bash tools/ci/verify.sh
```

`tools/ci/verify.sh` adds `$HOME/.blood/bin` to `PATH`, runs:
1. `blood check`
2. `blood test --engine vm`
3. `python3 tools/ci/bloodbot_e2e.py --self-test`
4. When `clang` (or `BLOOD_CC`) is available: `blood test`, `blood build bloodbot.main -o build/bloodbot`, and `python3 tools/ci/bloodbot_e2e.py --binary build/bloodbot`
5. When `clang` is missing: prints `BLOCKED:` and exits **2** so unproved native changes never silently pass.

## Verified locally (Linux x86_64)

- `blood check`: `ok: check`
- `blood test --engine vm`: `picked=70 executed=65 passed=65 failed=0 skipped=0 refused=5`
- `python3 tools/ci/bloodbot_e2e.py --self-test`: **2/2 scenarios passed** (`PASS: terminal screen`, `PASS: HTTP stand-in`)
- `bash tools/ci/verify.sh`: exited **2** with `BLOCKED: Clang 16+ missing; native suite (including 5 Fs tests), binary build, and CLI/PTY real pass unverified.`

## Blocked / Not verified

- **Native suite (5 `Fs` tests in `core_tests.blood`):** requires Clang 16+ (`host effects require native execution` on VM engine).
- **Real binary CLI & PTY inline-scrollback pass (`tools/ci/bloodbot_e2e.py --binary build/bloodbot`):** requires Clang 16+ to link `build/bloodbot`.
- **Live provider inference & live ChatGPT/Codex OAuth approval:** not exercised (synthetic credentials + local HTTP stand-in only).
