---
name: "testing-and-verify"
description: "Real-surface verification and edge-case testing with honest, evidence-based reporting"
---
# Testing and Verify

1. Identify every user-facing surface affected by the change (CLI, UI, API, files, migrations).
2. Write tests that assert observable caller behavior, can actually fail, and cover boundary cases.
3. Run real end-to-end verification on isolated temp state so user files and live services stay untouched.
4. Stop only processes you spawned using captured PIDs; clean up temp artifacts when appropriate.
5. Report exact commands, counts, and any blocked or unverified items; never claim unproved checks passed.
