---
name: "code-review"
description: "Focused code review checklist covering standards, spec match, edge cases, and security"
---
# Code Review

1. Spec match: verify the diff solves the stated requirement without unrelated churn or missing behavior.
2. Correctness & edge cases: check empty inputs, boundaries, error paths, retries, and resource cleanup.
3. Repo standards: match naming, module boundaries, error handling, and test conventions.
4. Security & safety: scan for secret leaks, injection, unsafe path joins, and unvalidated external input.
5. Report findings by severity with exact file paths, concrete failure modes, and minimal fix suggestions.
