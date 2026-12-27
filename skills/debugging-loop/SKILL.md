---
name: "debugging-loop"
description: "Systematic debugging workflow: reproduce, isolate, root cause, minimal fix, verify"
---
# Debugging Loop

1. Reproduce the failure reliably with the smallest possible command or input before editing code.
2. Capture the exact error, stack trace, or diverging output and form a testable hypothesis.
3. Isolate the fault boundary using targeted reads, logs, or bisection; eliminate guesses one at a time.
4. Fix the root cause with the smallest coherent change rather than masking symptoms or adding broad catches.
5. Re-run the original reproduction plus nearby checks to prove the bug is gone and nothing regressed.
