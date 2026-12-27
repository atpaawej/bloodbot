---
name: "security-audit"
description: "Security review for secret hygiene, untrusted input boundaries, auth, and injection"
---
# Security Audit

1. Secret hygiene: ensure keys, tokens, and credentials never enter source, logs, fixtures, or prompts.
2. Input boundaries: validate paths against traversal, shell arguments against injection, and payloads against size limits.
3. Auth & access: verify caller identity and authorization checks run at every privileged boundary with no bypasses.
4. Safe defaults: prefer parameterized queries, explicit allowlists, strict parsing, and minimal permissions.
5. Summarize each risk with impact, exploitability, exact location, and the simplest remediation.
